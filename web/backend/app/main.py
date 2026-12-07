"""DStock M3-B FastAPI Read-Only Backend."""

from contextlib import asynccontextmanager
import threading

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.config import get_settings
from app.database import get_run_manifest, get_supabase_client
from app.routers import backtest, clustering, overview, stocks
from app.schemas import HealthResponse

settings = get_settings()


def _warm_cache_background() -> None:
    """Nap truoc cache cho /clustering/dates va snapshot moi nhat sau khi server khoi dong."""
    try:
        client = get_supabase_client()
        if client is None:
            return
        get_run_manifest(client, settings.run_version)
        dates = clustering.get_clustering_dates()
        if dates.market_dates:
            clustering.get_market_clustering(dates.market_dates[0])
        if dates.financial_quarters:
            clustering.get_financial_clustering(dates.financial_quarters[0].quarter_key)
        backtest.get_backtest_summary()
        backtest.get_backtest_targets(decision_date=None, top_only=True)
    except Exception:
        pass


@asynccontextmanager
async def lifespan(_app: FastAPI):
    threading.Thread(target=_warm_cache_background, daemon=True).start()
    yield


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Read-only serving API cho he thong DStock M1-M2-M3 (2016-2025).",
    lifespan=lifespan,
)

app.add_middleware(GZipMiddleware, minimum_size=1000)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=settings.cors_origin_regex or None,
    allow_credentials=True,
    allow_methods=["GET", "HEAD"],
    allow_headers=["*"],
)


@app.api_route("/health", methods=["GET", "HEAD"], response_model=HealthResponse, tags=["Health"])
def health_check() -> HealthResponse:
    """Kiem tra trang thai API va ket noi Supabase."""
    client = get_supabase_client()
    configured = client is not None
    connected = False

    if client is not None:
        try:
            client.table("run_manifests").select("run_version").limit(1).execute()
            connected = True
        except Exception:
            connected = False

    return HealthResponse(
        status="ok",
        run_version=settings.run_version,
        supabase_configured=configured,
        supabase_connected=connected,
    )


app.include_router(overview.router)
app.include_router(clustering.router)
app.include_router(backtest.router)
app.include_router(stocks.router)
