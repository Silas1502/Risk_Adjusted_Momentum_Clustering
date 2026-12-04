"""Router cho Tab Phan cum (Thi truong & Tai chinh B-PIT)."""

from collections import defaultdict
from datetime import date
import re
from typing import Any

from fastapi import APIRouter, HTTPException, Query

from app.config import get_settings
from app.database import (
    cache_get,
    cache_set,
    fetch_all_rows,
    fetch_distinct_desc,
    get_run_manifest,
    require_supabase_client,
)
from app.schemas import (
    ClusterCentroid,
    ClusteringDatesResponse,
    ClusterStat,
    FinancialClusterPoint,
    FinancialClusteringResponse,
    FinancialQuarterItem,
    IlliquidStockItem,
    MarketClusterPoint,
    MarketClusteringResponse,
    PCAInfo,
    UnclusteredFinancialItem,
)

router = APIRouter(prefix="/clustering", tags=["Clustering"])

_QUARTER_KEY_RE = re.compile(r"^\d{4}_Q[1-4]$")


def _extract_pca_info(client: Any, branch: str) -> PCAInfo | None:
    """Doc thong tin PCA (axis_labels, loadings, variance) tu run_manifests."""
    settings = get_settings()
    try:
        manifest = get_run_manifest(client, settings.run_version)
    except Exception:
        return None
    if not isinstance(manifest, dict):
        return None
    pca_meta = (manifest.get("pca_metadata") or {}).get(branch)
    if not isinstance(pca_meta, dict):
        return None
    return PCAInfo(
        axis_labels=pca_meta.get("axis_labels") or {},
        explained_variance_ratio=pca_meta.get("explained_variance_ratio") or [],
        loadings=pca_meta.get("loadings") or {},
        fit_scope=pca_meta.get("fit_scope"),
        total_explained_variance=pca_meta.get("total_explained_variance"),
    )


def _compute_centroids_and_stats(
    clustered_rows: list[dict[str, Any]],
    total_rows: int,
    unclustered_count: int,
    unclustered_label: str,
) -> tuple[list[ClusterCentroid], list[ClusterStat]]:
    """Tinh tam cum 2D (trung binh PC1, PC2) va ty trong tung cum."""
    groups: dict[int, list[dict[str, Any]]] = defaultdict(list)
    labels: dict[int, str] = {}

    for r in clustered_rows:
        cid = int(r["cluster_id"])
        groups[cid].append(r)
        if cid not in labels:
            labels[cid] = str(r.get("cluster_label") or f"Cluster {cid}")

    n_clustered = len(clustered_rows)
    centroids: list[ClusterCentroid] = []
    stats: list[ClusterStat] = []

    for cid in sorted(groups.keys()):
        pts = groups[cid]
        cnt = len(pts)
        mean_x = sum(float(p["pca_x"]) for p in pts) / cnt
        mean_y = sum(float(p["pca_y"]) for p in pts) / cnt
        label = labels[cid]
        centroids.append(
            ClusterCentroid(
                cluster_id=cid,
                cluster_label=label,
                pca_x=round(mean_x, 6),
                pca_y=round(mean_y, 6),
                count=cnt,
            )
        )
        stats.append(
            ClusterStat(
                cluster_id=cid,
                cluster_label=label,
                count=cnt,
                pct_of_total=round(cnt * 100.0 / total_rows, 2) if total_rows else 0.0,
                pct_of_clustered=round(cnt * 100.0 / n_clustered, 2) if n_clustered else 0.0,
            )
        )

    if unclustered_count > 0:
        stats.append(
            ClusterStat(
                cluster_id=None,
                cluster_label=unclustered_label,
                count=unclustered_count,
                pct_of_total=round(unclustered_count * 100.0 / total_rows, 2) if total_rows else 0.0,
                pct_of_clustered=None,
            )
        )

    return centroids, stats


@router.get("/dates", response_model=ClusteringDatesResponse)
def get_clustering_dates() -> ClusteringDatesResponse:
    """Tra ve danh sach moc thoi gian snapshot cho Thi truong (120 thang) va Tai chinh (40 quy)."""
    cached = cache_get("clustering:dates")
    if cached is not None:
        return cached

    client = require_supabase_client()
    try:
        mkt_rows = fetch_distinct_desc(client, "market_snapshots", "as_of_date")
        fin_rows = fetch_distinct_desc(
            client,
            "financial_snapshots",
            "quarter_key",
            extra_select=["usable_from_date"],
            prefer_non_null_col="usable_from_date",
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Loi truy van moc thoi gian: {exc}") from exc

    market_dates = [str(r["as_of_date"]) for r in mkt_rows if r.get("as_of_date")]
    financial_quarters = [
        FinancialQuarterItem(
            quarter_key=str(r["quarter_key"]),
            usable_from_date=r.get("usable_from_date"),
        )
        for r in fin_rows
        if r.get("quarter_key")
    ]

    result = ClusteringDatesResponse(
        market_dates=market_dates,
        financial_quarters=financial_quarters,
    )
    if market_dates or financial_quarters:
        cache_set("clustering:dates", result)
    return result


@router.get("/market", response_model=MarketClusteringResponse)
def get_market_clustering(
    as_of_date: str = Query(..., description="Ngay snapshot dinh dang YYYY-MM-DD"),
) -> MarketClusteringResponse:
    """Tra ve du lieu phan cum Thi truong (PC1, PC2, tam cum, nhan giai thich, ILLIQUID)."""
    try:
        date.fromisoformat(as_of_date)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="as_of_date phai co dinh dang YYYY-MM-DD.") from exc

    client = require_supabase_client()
    try:
        rows = fetch_all_rows(
            client,
            "market_snapshots",
            select="*",
            filters=[("eq", "as_of_date", as_of_date)],
            order_by=("ticker", False),
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Loi truy van market_snapshots: {exc}") from exc

    if not rows:
        raise HTTPException(status_code=404, detail=f"Khong tim thay du lieu thi truong ngay {as_of_date}.")

    liquid_rows: list[dict[str, Any]] = []
    illiquid_items: list[IlliquidStockItem] = []

    for r in rows:
        is_liq = bool(r.get("is_liquid"))
        if (
            is_liq
            and r.get("cluster_id") is not None
            and r.get("pca_x") is not None
            and r.get("pca_y") is not None
        ):
            liquid_rows.append(r)
        else:
            illiquid_items.append(
                IlliquidStockItem(
                    ticker=r["ticker"],
                    exchange=r.get("exchange"),
                    as_of_date=str(r["as_of_date"]),
                    split=r["split"],
                    cluster_id=r.get("cluster_id"),
                    cluster_label=r.get("cluster_label"),
                    is_liquid=is_liq,
                    liquidity_21=r.get("liquidity_21"),
                )
            )

    centroids, cluster_stats = _compute_centroids_and_stats(
        clustered_rows=liquid_rows,
        total_rows=len(rows),
        unclustered_count=len(illiquid_items),
        unclustered_label="ILLIQUID",
    )

    items = [MarketClusterPoint(**r) for r in liquid_rows]
    return MarketClusteringResponse(
        as_of_date=as_of_date,
        split=rows[0].get("split"),
        total=len(rows),
        liquid_count=len(items),
        illiquid_count=len(illiquid_items),
        pca_info=_extract_pca_info(client, "market"),
        centroids=centroids,
        cluster_stats=cluster_stats,
        items=items,
        illiquid_items=illiquid_items,
    )


@router.get("/financial", response_model=FinancialClusteringResponse)
def get_financial_clustering(
    quarter_key: str = Query(..., description="Ma ky quy, vi du: 2025_Q4"),
) -> FinancialClusteringResponse:
    """Tra ve du lieu phan cum Tai chinh B-PIT (PC1, PC2, tam cum, usable_from_date)."""
    qk = quarter_key.strip().upper()
    if not _QUARTER_KEY_RE.match(qk):
        raise HTTPException(status_code=400, detail="quarter_key phai co dinh dang YYYY_Q1..YYYY_Q4 (VD: 2025_Q4).")

    client = require_supabase_client()
    try:
        rows = fetch_all_rows(
            client,
            "financial_snapshots",
            select=(
                "ticker, exchange, quarter_key, year, quarter, usable_from_date, split, "
                "cluster_id, cluster_label, pca_x, pca_y, roe_ttm, roa_ttm, gross_margin, "
                "net_margin, revenue_growth, profit_growth, debt_to_equity, current_ratio, "
                "asset_turnover, pe_ttm, pb, f_score, z_score_dp"
            ),
            filters=[("eq", "quarter_key", qk)],
            order_by=("ticker", False),
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Loi truy van financial_snapshots: {exc}") from exc

    if not rows:
        raise HTTPException(status_code=404, detail=f"Khong tim thay du lieu tai chinh ky {qk}.")

    clustered_rows: list[dict[str, Any]] = []
    unclustered_items: list[UnclusteredFinancialItem] = []

    for r in rows:
        cid = r.get("cluster_id")
        if cid is not None and cid != -1 and r.get("pca_x") is not None and r.get("pca_y") is not None:
            clustered_rows.append(r)
        else:
            unclustered_items.append(
                UnclusteredFinancialItem(
                    ticker=r["ticker"],
                    exchange=r.get("exchange"),
                    quarter_key=r["quarter_key"],
                    usable_from_date=r.get("usable_from_date"),
                    split=r["split"],
                    cluster_id=cid,
                    cluster_label=r.get("cluster_label"),
                )
            )

    centroids, cluster_stats = _compute_centroids_and_stats(
        clustered_rows=clustered_rows,
        total_rows=len(rows),
        unclustered_count=len(unclustered_items),
        unclustered_label="MISSING_DATA",
    )

    pub_dates = [str(r["usable_from_date"]) for r in rows if r.get("usable_from_date")]
    rep_usable_date = max(pub_dates) if pub_dates else None

    items = [FinancialClusterPoint(**r) for r in clustered_rows]
    return FinancialClusteringResponse(
        quarter_key=qk,
        usable_from_date=rep_usable_date,
        split=rows[0].get("split"),
        total=len(rows),
        clustered_count=len(items),
        unclustered_count=len(unclustered_items),
        pca_info=_extract_pca_info(client, "financial"),
        centroids=centroids,
        cluster_stats=cluster_stats,
        items=items,
        unclustered_items=unclustered_items,
    )
