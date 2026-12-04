"""Pydantic schemas cho DStock Read-Only API."""

from typing import Any
from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    run_version: str
    supabase_configured: bool
    supabase_connected: bool


class OverviewResponse(BaseModel):
    run_version: str
    total_tickers: int
    exchanges: dict[str, int]
    period: str
    market_periods: int
    financial_periods: int
    manifest: dict[str, Any] | None = None
