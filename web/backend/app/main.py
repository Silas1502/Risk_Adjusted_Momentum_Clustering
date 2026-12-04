"""DStock M3-B FastAPI Read-Only Backend."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import get_supabase_client
from app.routers import backtest, clustering, overview, stocks
from app.schemas import HealthResponse

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Read-only serving API cho he thong DStock M1-M2-M3 (2016-2025).",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_origin_regex=settings.cors_origin_regex or None,
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["Health"])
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
