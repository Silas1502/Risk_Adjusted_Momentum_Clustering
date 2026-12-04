"""Router cho Tab Tim kiem ma co phieu."""

from fastapi import APIRouter, HTTPException, Query
from app.database import get_supabase_client

router = APIRouter(prefix="/stocks", tags=["Stocks"])


@router.get("/search")
def search_stocks(q: str = Query(..., min_length=1, max_length=10)) -> dict:
    """Goi y ma co phieu theo tu khoa."""
    client = get_supabase_client()
    if client is None:
        return {"items": []}

    keyword = q.strip().upper()
    resp = (
        client.table("market_snapshots")
        .select("ticker, exchange")
        .ilike("ticker", f"{keyword}%")
        .limit(50)
        .execute()
    )
    seen = {}
    for r in resp.data or []:
        t = r["ticker"]
        if t not in seen:
            seen[t] = {"ticker": t, "exchange": r.get("exchange")}
    return {"items": list(seen.values())[:15]}


@router.get("/{ticker}")
def get_stock_detail(ticker: str) -> dict:
    """Tra ve thong tin tach biet 2 nhanh Thi truong (thang) & Tai chinh (quy B-PIT)."""
    client = get_supabase_client()
    if client is None:
        raise HTTPException(status_code=503, detail="Supabase chua duoc cau hinh.")

    symbol = ticker.strip().upper()
    mkt_resp = (
        client.table("market_snapshots")
        .select("*")
        .eq("ticker", symbol)
        .order("as_of_date", desc=True)
        .execute()
    )
    fin_resp = (
        client.table("financial_snapshots")
        .select("*")
        .eq("ticker", symbol)
        .order("quarter_key", desc=True)
        .execute()
    )
    return {
        "ticker": symbol,
        "market_history": mkt_resp.data or [],
        "financial_history": fin_resp.data or [],
    }
