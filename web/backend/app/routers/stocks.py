"""Router cho Tab Tim kiem ma co phieu."""

from concurrent.futures import ThreadPoolExecutor

from fastapi import APIRouter, HTTPException, Query

from app.database import (
    cache_get,
    cache_set,
    fetch_all_rows,
    require_supabase_client,
)
from app.schemas import (
    FinancialHistoryItem,
    MarketHistoryItem,
    StockDetailResponse,
    StockSearchItem,
    StockSearchResponse,
)

router = APIRouter(prefix="/stocks", tags=["Stocks"])


def _get_latest_market_date(client) -> str | None:
    """Lay ngay snapshot thi truong moi nhat (co cache) de autocomplete chi quet 1 snapshot."""
    cached_dates = cache_get("clustering:dates")
    if cached_dates is not None and cached_dates.market_dates:
        return cached_dates.market_dates[0]

    latest = cache_get("stocks:latest_market_date")
    if latest is not None:
        return latest

    resp = (
        client.table("market_snapshots")
        .select("as_of_date")
        .order("as_of_date", desc=True)
        .limit(1)
        .execute()
    )
    if resp.data:
        val = str(resp.data[0]["as_of_date"])
        return cache_set("stocks:latest_market_date", val)
    return None


@router.get("/search", response_model=StockSearchResponse)
def search_stocks(
    q: str = Query(..., min_length=1, max_length=10, description="Tu khoa ma co phieu, VD: FPT"),
) -> StockSearchResponse:
    """Goi y ma co phieu theo tu khoa."""
    keyword = q.strip().upper()
    if not keyword:
        raise HTTPException(status_code=400, detail="Tu khoa tim kiem khong duoc rong.")

    cache_key = f"stocks:search:{keyword}"
    cached = cache_get(cache_key)
    if cached is not None:
        return cached

    client = require_supabase_client()
    try:
        latest_date = _get_latest_market_date(client)
        query = client.table("market_snapshots").select("ticker, exchange")
        if latest_date:
            query = query.eq("as_of_date", latest_date)
        resp = (
            query.ilike("ticker", f"{keyword}%")
            .order("ticker", desc=False)
            .limit(50 if not latest_date else 15)
            .execute()
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Loi tim kiem ma co phieu: {exc}") from exc

    seen: dict[str, StockSearchItem] = {}
    for r in resp.data or []:
        t = r["ticker"]
        if t not in seen:
            seen[t] = StockSearchItem(ticker=t, exchange=r.get("exchange"))
        if len(seen) >= 15:
            break

    return cache_set(cache_key, StockSearchResponse(items=list(seen.values())))


@router.get("/{ticker}", response_model=StockDetailResponse)
def get_stock_detail(ticker: str) -> StockDetailResponse:
    """Tra ve lich su tach biet 2 nhanh Thi truong (thang) & Tai chinh B-PIT (quy, du 19 chi so)."""
    symbol = ticker.strip().upper()
    if not symbol or len(symbol) > 15:
        raise HTTPException(status_code=400, detail="Ma co phieu khong hop le.")

    cache_key = f"stocks:detail:{symbol}"
    cached = cache_get(cache_key)
    if cached is not None:
        return cached

    client = require_supabase_client()
    try:
        with ThreadPoolExecutor(max_workers=2) as pool:
            fut_mkt = pool.submit(
                fetch_all_rows,
                client,
                "market_snapshots",
                select=(
                    "ticker, exchange, as_of_date, split, cluster_id, cluster_label, "
                    "is_liquid, pca_x, pca_y, mom_21, mom_63, mom_126, mom_252, "
                    "vol_63, downside_vol_63, mdd_126, beta_126, liquidity_21"
                ),
                filters=[("eq", "ticker", symbol)],
                order_by=("as_of_date", True),
            )
            fut_fin = pool.submit(
                fetch_all_rows,
                client,
                "financial_snapshots",
                select=(
                    "ticker, exchange, quarter_key, year, quarter, usable_from_date, split, "
                    "cluster_id, cluster_label, pca_x, pca_y, shares, bvps, market_cap, "
                    "eps_ttm, pe_ttm, pb, roe_ttm, roa_ttm, gross_margin, net_margin, "
                    "revenue_growth, profit_growth, debt_to_equity, current_ratio, "
                    "asset_turnover, cfo_to_ni, f_score, m_score, z_score_dp"
                ),
                filters=[("eq", "ticker", symbol)],
                order_by=("quarter_key", True),
            )
            mkt_rows = fut_mkt.result()
            fin_rows = fut_fin.result()
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Loi truy van chi tiet ma {symbol}: {exc}") from exc

    if not mkt_rows and not fin_rows:
        raise HTTPException(status_code=404, detail=f"Khong tim thay du lieu cho ma {symbol}.")

    exchange = None
    for r in mkt_rows:
        if r.get("exchange"):
            exchange = r["exchange"]
            break
    if exchange is None:
        for r in fin_rows:
            if r.get("exchange"):
                exchange = r["exchange"]
                break

    result = StockDetailResponse(
        ticker=symbol,
        exchange=exchange,
        market_periods=len(mkt_rows),
        financial_periods=len(fin_rows),
        market_history=[MarketHistoryItem(**r) for r in mkt_rows],
        financial_history=[FinancialHistoryItem(**r) for r in fin_rows],
    )
    return cache_set(cache_key, result)
