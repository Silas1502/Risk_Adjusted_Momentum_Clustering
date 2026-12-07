"""Router cho Tab Backtest & Chien luoc (M3)."""

from concurrent.futures import ThreadPoolExecutor
from datetime import date
import threading
from fastapi import APIRouter, HTTPException, Query

from app.database import (
    cache_get,
    cache_set,
    fetch_all_rows,
    fetch_distinct_desc,
    require_supabase_client,
)
from app.schemas import (
    BacktestSummaryResponse,
    BacktestTargetsResponse,
    NavSeriesItem,
    PerformanceMetricItem,
    TargetPortfolioItem,
)

router = APIRouter(prefix="/backtest", tags=["Backtest"])
_SUMMARY_LOCK = threading.Lock()
_DATES_LOCK = threading.Lock()


def _get_available_target_dates(client) -> list[str]:
    """Lay danh sach decision_date giam dan (uu tien 1 query qua rank=1, fallback keyset)."""
    cached = cache_get("backtest:target_dates")
    if cached is not None:
        return cached

    with _DATES_LOCK:
        cached = cache_get("backtest:target_dates")
        if cached is not None:
            return cached

        resp = (
            client.table("m3_target_portfolios")
            .select("decision_date")
            .eq("rank", 1)
            .order("decision_date", desc=True)
            .limit(500)
            .execute()
        )
        rows = resp.data or []
        if not rows:
            rows = fetch_distinct_desc(client, "m3_target_portfolios", "decision_date")

        dates = list(dict.fromkeys(str(r["decision_date"]) for r in rows if r.get("decision_date")))
        if dates:
            cache_set("backtest:target_dates", dates)
        return dates


@router.get("/summary", response_model=BacktestSummaryResponse)
def get_backtest_summary() -> BacktestSummaryResponse:
    """Tra ve bang hieu nang (khong Sharpe Ratio) va chuoi NAV/Drawdown Train/Test."""
    cached = cache_get("backtest:summary")
    if cached is not None:
        return cached

    with _SUMMARY_LOCK:
        cached = cache_get("backtest:summary")
        if cached is not None:
            return cached

        client = require_supabase_client()
        try:
            with ThreadPoolExecutor(max_workers=2) as pool:
                fut_metrics = pool.submit(
                    fetch_all_rows,
                    client,
                    "m3_performance_metrics",
                    select=(
                        "segment, strategy, n_periods, total_return_pct, cagr_pct, "
                        "volatility_pct, max_drawdown_pct, calmar_ratio, positive_month_pct, avg_num_stocks"
                    ),
                    order_by=("id", False),
                )
                fut_nav = pool.submit(
                    fetch_all_rows,
                    client,
                    "m3_nav_series",
                    select="segment, date, strategy, nav, drawdown_pct",
                    order_by=("date", False),
                )
                metrics_rows = fut_metrics.result()
                nav_rows = fut_nav.result()
        except HTTPException:
            raise
        except Exception as exc:
            raise HTTPException(status_code=502, detail=f"Loi truy van du lieu backtest: {exc}") from exc

        result = BacktestSummaryResponse(
            metrics=[PerformanceMetricItem(**r) for r in metrics_rows],
            nav_series=[NavSeriesItem(**r) for r in nav_rows],
        )
        return cache_set("backtest:summary", result)


@router.get("/targets", response_model=BacktestTargetsResponse)
def get_backtest_targets(
    decision_date: str | None = Query(default=None, description="Ngay quyet dinh YYYY-MM-DD"),
    top_only: bool = Query(default=True, description="Chi tra Top 30% (mac dinh) hoac toan bo ung vien"),
) -> BacktestTargetsResponse:
    """Tra ve danh sach decision_date va Top 30% kem 6 chi so, ranking, target_weight."""
    if decision_date is not None:
        try:
            date.fromisoformat(decision_date)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail="decision_date phai co dinh dang YYYY-MM-DD.") from exc

    client = require_supabase_client()

    try:
        available_dates = _get_available_target_dates(client)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Loi truy van danh sach decision_date: {exc}") from exc

    target_date = decision_date or (available_dates[0] if available_dates else None)
    if target_date is None:
        return BacktestTargetsResponse(
            available_dates=[],
            decision_date=None,
            segment=None,
            total_candidates=0,
            selected_count=0,
            items=[],
        )

    cache_key = f"backtest:targets:{target_date}:{top_only}"
    cached_resp = cache_get(cache_key)
    if cached_resp is not None:
        return cached_resp

    try:
        all_rows = fetch_all_rows(
            client,
            "m3_target_portfolios",
            select=(
                "decision_date, segment, ticker, rank, is_top_30, combined_score, "
                "mc1_mom_126, mc2_downside_vol_63, mc3_liquidity_21, "
                "fc1_roe, fc2_f_score, fc3_z_score, target_weight, status_flag"
            ),
            filters=[("eq", "decision_date", target_date)],
            order_by=("rank", False),
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Loi truy van m3_target_portfolios: {exc}") from exc

    if not all_rows and decision_date is not None:
        raise HTTPException(
            status_code=404,
            detail=f"Khong tim thay danh muc muc tieu cho ngay {target_date}.",
        )

    selected_rows = [r for r in all_rows if r.get("is_top_30")]
    display_rows = selected_rows if top_only else all_rows

    result = BacktestTargetsResponse(
        available_dates=available_dates,
        decision_date=target_date,
        segment=all_rows[0].get("segment") if all_rows else None,
        total_candidates=len(all_rows),
        selected_count=len(selected_rows),
        items=[TargetPortfolioItem(**r) for r in display_rows],
    )
    return cache_set(cache_key, result)
