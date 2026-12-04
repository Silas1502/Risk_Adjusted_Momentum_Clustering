"""Router cho Tab Tong quan."""

from fastapi import APIRouter
from app.config import get_settings
from app.database import get_run_manifest, get_supabase_client
from app.schemas import OverviewResponse

router = APIRouter(tags=["Overview"])

_DEFAULT_EXCHANGES = {"HOSE": 405, "HNX": 299, "UPCoM": 818}
_DEFAULT_TOTAL_TICKERS = 1522


@router.get("/overview", response_model=OverviewResponse)
def get_overview() -> OverviewResponse:
    """Tra ve thong tin tong quan du an va manifest da khoa."""
    settings = get_settings()
    client = get_supabase_client()
    manifest_data = None

    try:
        manifest_data = get_run_manifest(client, settings.run_version)
    except Exception:
        manifest_data = None

    total_tickers = _DEFAULT_TOTAL_TICKERS
    exchanges = dict(_DEFAULT_EXCHANGES)
    if isinstance(manifest_data, dict):
        univ = manifest_data.get("universe_summary")
        if isinstance(univ, dict):
            if isinstance(univ.get("total"), int):
                total_tickers = univ["total"]
            extracted = {
                ex: int(univ[ex])
                for ex in ("HOSE", "HNX", "UPCoM")
                if isinstance(univ.get(ex), int)
            }
            if len(extracted) == 3:
                exchanges = extracted

    return OverviewResponse(
        run_version=settings.run_version,
        total_tickers=total_tickers,
        exchanges=exchanges,
        period="2016–2025 (+ 2015 lookback)",
        market_periods=120,
        financial_periods=40,
        manifest=manifest_data,
    )
