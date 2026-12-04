"""Router cho Tab Tong quan."""

from fastapi import APIRouter
from app.config import get_settings
from app.database import get_supabase_client
from app.schemas import OverviewResponse

router = APIRouter(tags=["Overview"])


@router.get("/overview", response_model=OverviewResponse)
def get_overview() -> OverviewResponse:
    """Tra ve thong tin tong quan du an va manifest da khoa."""
    settings = get_settings()
    client = get_supabase_client()
    manifest_data = None

    if client is not None:
        try:
            resp = (
                client.table("run_manifests")
                .select("config_json")
                .eq("run_version", settings.run_version)
                .limit(1)
                .execute()
            )
            if resp.data:
                manifest_data = resp.data[0].get("config_json")
        except Exception:
            manifest_data = None

    return OverviewResponse(
        run_version=settings.run_version,
        total_tickers=1522,
        exchanges={"HOSE": 405, "HNX": 299, "UPCoM": 818},
        period="2016–2025 (+ 2015 lookback)",
        market_periods=120,
        financial_periods=40,
        manifest=manifest_data,
    )
