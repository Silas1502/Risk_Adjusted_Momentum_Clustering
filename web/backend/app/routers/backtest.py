"""Router cho Tab Backtest & Chien luoc (M3)."""

from fastapi import APIRouter, HTTPException, Query
from app.database import get_supabase_client

router = APIRouter(prefix="/backtest", tags=["Backtest"])


@router.get("/summary")
def get_backtest_summary() -> dict:
    """Tra ve bang hieu nang (khong Sharpe Ratio) va chuoi NAV Train/Test."""
    client = get_supabase_client()
    if client is None:
        return {"metrics": [], "nav_series": []}

    metrics_resp = client.table("m3_performance_metrics").select("*").execute()
    nav_resp = (
        client.table("m3_nav_series")
        .select("*")
        .order("date", desc=False)
        .execute()
    )
    return {
        "metrics": metrics_resp.data or [],
        "nav_series": nav_resp.data or [],
    }


@router.get("/targets")
def get_backtest_targets(
    decision_date: str | None = Query(default=None, description="YYYY-MM-DD"),
) -> dict:
    """Tra ve danh sach decision_date va Top 30% kem 6 chi so, ranking."""
    client = get_supabase_client()
    if client is None:
        raise HTTPException(status_code=503, detail="Supabase chua duoc cau hinh.")

    dates_resp = (
        client.table("m3_target_portfolios")
        .select("decision_date")
        .order("decision_date", desc=True)
        .execute()
    )
    available_dates = sorted(
        {r["decision_date"] for r in (dates_resp.data or [])}, reverse=True
    )
    target_date = decision_date or (available_dates[0] if available_dates else None)
    items = []
    if target_date:
        items_resp = (
            client.table("m3_target_portfolios")
            .select("*")
            .eq("decision_date", target_date)
            .order("rank", desc=False)
            .execute()
        )
        items = items_resp.data or []

    return {
        "available_dates": available_dates,
        "decision_date": target_date,
        "items": items,
    }
