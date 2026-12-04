"""Router cho Tab Phan cum (Thi truong & Tai chinh B-PIT)."""

from fastapi import APIRouter, HTTPException, Query
from app.database import get_supabase_client

router = APIRouter(prefix="/clustering", tags=["Clustering"])


@router.get("/dates")
def get_clustering_dates() -> dict:
    """Tra ve danh sach moc thoi gian snapshot cho Thi truong va Tai chinh."""
    client = get_supabase_client()
    if client is None:
        return {"market_dates": [], "financial_quarters": []}

    mkt_resp = (
        client.table("market_snapshots")
        .select("as_of_date")
        .order("as_of_date", desc=True)
        .limit(500)
        .execute()
    )
    fin_resp = (
        client.table("financial_snapshots")
        .select("quarter_key, usable_from_date")
        .order("quarter_key", desc=True)
        .limit(500)
        .execute()
    )
    market_dates = sorted({r["as_of_date"] for r in (mkt_resp.data or [])}, reverse=True)
    quarters_map = {}
    for r in fin_resp.data or []:
        qk = r["quarter_key"]
        if qk not in quarters_map:
            quarters_map[qk] = r.get("usable_from_date")

    financial_quarters = [
        {"quarter_key": k, "usable_from_date": quarters_map[k]}
        for k in sorted(quarters_map.keys(), reverse=True)
    ]
    return {
        "market_dates": market_dates,
        "financial_quarters": financial_quarters,
    }


@router.get("/market")
def get_market_clustering(as_of_date: str = Query(..., description="YYYY-MM-DD")) -> dict:
    """Tra ve du lieu phan cum Thi truong (PC1, PC2, nhan cum) tai snapshot."""
    client = get_supabase_client()
    if client is None:
        raise HTTPException(status_code=503, detail="Supabase chua duoc cau hinh.")

    resp = (
        client.table("market_snapshots")
        .select("*")
        .eq("as_of_date", as_of_date)
        .execute()
    )
    rows = resp.data or []
    return {
        "system": "market",
        "as_of_date": as_of_date,
        "total": len(rows),
        "items": rows,
    }


@router.get("/financial")
def get_financial_clustering(quarter_key: str = Query(..., description="VD: 2025_Q4")) -> dict:
    """Tra ve du lieu phan cum Tai chinh B-PIT (PC1, PC2, nhan cum) tai ky quy."""
    client = get_supabase_client()
    if client is None:
        raise HTTPException(status_code=503, detail="Supabase chua duoc cau hinh.")

    resp = (
        client.table("financial_snapshots")
        .select("*")
        .eq("quarter_key", quarter_key)
        .execute()
    )
    rows = resp.data or []
    return {
        "system": "financial",
        "quarter_key": quarter_key,
        "total": len(rows),
        "items": rows,
    }
