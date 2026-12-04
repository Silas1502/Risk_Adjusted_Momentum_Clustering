"""Pydantic schemas cho DStock M1-M2-M3 Read-Only API."""

from typing import Any, Literal
from pydantic import BaseModel


# ---------------------------------------------------------------------------
# Health & Overview
# ---------------------------------------------------------------------------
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


# ---------------------------------------------------------------------------
# Clustering Dates
# ---------------------------------------------------------------------------
class FinancialQuarterItem(BaseModel):
    quarter_key: str
    usable_from_date: str | None = None


class ClusteringDatesResponse(BaseModel):
    market_dates: list[str]
    financial_quarters: list[FinancialQuarterItem]


# ---------------------------------------------------------------------------
# Clustering Shared Metadata (PCA, Centroids, Stats)
# ---------------------------------------------------------------------------
class PCAInfo(BaseModel):
    axis_labels: dict[str, str]
    explained_variance_ratio: list[float]
    loadings: dict[str, dict[str, float]]
    fit_scope: str | None = None
    total_explained_variance: float | None = None


class ClusterCentroid(BaseModel):
    cluster_id: int
    cluster_label: str
    pca_x: float
    pca_y: float
    count: int


class ClusterStat(BaseModel):
    cluster_id: int | None = None
    cluster_label: str
    count: int
    pct_of_total: float
    pct_of_clustered: float | None = None


# ---------------------------------------------------------------------------
# Market Clustering (GET /clustering/market)
# ---------------------------------------------------------------------------
class MarketClusterPoint(BaseModel):
    ticker: str
    exchange: str | None = None
    as_of_date: str
    split: str
    cluster_id: int | None = None
    cluster_label: str | None = None
    is_liquid: bool
    pca_x: float
    pca_y: float
    mom_21: float | None = None
    mom_63: float | None = None
    mom_126: float | None = None
    mom_252: float | None = None
    vol_63: float | None = None
    downside_vol_63: float | None = None
    mdd_126: float | None = None
    beta_126: float | None = None
    liquidity_21: float | None = None


class IlliquidStockItem(BaseModel):
    ticker: str
    exchange: str | None = None
    as_of_date: str
    split: str
    cluster_id: int | None = None
    cluster_label: str | None = None
    is_liquid: bool = False
    liquidity_21: float | None = None


class MarketClusteringResponse(BaseModel):
    system: Literal["market"] = "market"
    as_of_date: str
    split: str | None = None
    total: int
    liquid_count: int
    illiquid_count: int
    pca_info: PCAInfo | None = None
    centroids: list[ClusterCentroid]
    cluster_stats: list[ClusterStat]
    items: list[MarketClusterPoint]
    illiquid_items: list[IlliquidStockItem]


# ---------------------------------------------------------------------------
# Financial Clustering B-PIT (GET /clustering/financial)
# ---------------------------------------------------------------------------
class FinancialClusterPoint(BaseModel):
    ticker: str
    exchange: str | None = None
    quarter_key: str
    year: int
    quarter: int
    usable_from_date: str | None = None
    split: str
    cluster_id: int
    cluster_label: str | None = None
    pca_x: float
    pca_y: float
    roe_ttm: float | None = None
    roa_ttm: float | None = None
    gross_margin: float | None = None
    net_margin: float | None = None
    revenue_growth: float | None = None
    profit_growth: float | None = None
    debt_to_equity: float | None = None
    current_ratio: float | None = None
    asset_turnover: float | None = None
    pe_ttm: float | None = None
    pb: float | None = None
    f_score: float | None = None
    z_score_dp: float | None = None


class UnclusteredFinancialItem(BaseModel):
    ticker: str
    exchange: str | None = None
    quarter_key: str
    usable_from_date: str | None = None
    split: str
    cluster_id: int | None = None
    cluster_label: str | None = None


class FinancialClusteringResponse(BaseModel):
    system: Literal["financial"] = "financial"
    quarter_key: str
    usable_from_date: str | None = None
    split: str | None = None
    total: int
    clustered_count: int
    unclustered_count: int
    pca_info: PCAInfo | None = None
    centroids: list[ClusterCentroid]
    cluster_stats: list[ClusterStat]
    items: list[FinancialClusterPoint]
    unclustered_items: list[UnclusteredFinancialItem]


# ---------------------------------------------------------------------------
# Backtest M3 (GET /backtest/summary & /backtest/targets)
# ---------------------------------------------------------------------------
class PerformanceMetricItem(BaseModel):
    segment: str
    strategy: str
    n_periods: int
    total_return_pct: float | None = None
    cagr_pct: float | None = None
    volatility_pct: float | None = None
    max_drawdown_pct: float | None = None
    calmar_ratio: float | None = None
    positive_month_pct: float | None = None
    avg_num_stocks: float | None = None


class NavSeriesItem(BaseModel):
    segment: str
    date: str
    strategy: str
    nav: float
    drawdown_pct: float | None = None


class BacktestSummaryResponse(BaseModel):
    metrics: list[PerformanceMetricItem]
    nav_series: list[NavSeriesItem]


class TargetPortfolioItem(BaseModel):
    decision_date: str
    segment: str
    ticker: str
    rank: int
    is_top_30: bool
    combined_score: float | None = None
    mc1_mom_126: float | None = None
    mc2_downside_vol_63: float | None = None
    mc3_liquidity_21: float | None = None
    fc1_roe: float | None = None
    fc2_f_score: float | None = None
    fc3_z_score: float | None = None
    target_weight: float | None = None
    status_flag: str | None = None


class BacktestTargetsResponse(BaseModel):
    available_dates: list[str]
    decision_date: str | None = None
    segment: str | None = None
    total_candidates: int
    selected_count: int
    items: list[TargetPortfolioItem]


# ---------------------------------------------------------------------------
# Stock Search & Detail (GET /stocks/search & /stocks/{ticker})
# ---------------------------------------------------------------------------
class StockSearchItem(BaseModel):
    ticker: str
    exchange: str | None = None


class StockSearchResponse(BaseModel):
    items: list[StockSearchItem]


class MarketHistoryItem(BaseModel):
    as_of_date: str
    split: str
    cluster_id: int | None = None
    cluster_label: str | None = None
    is_liquid: bool
    pca_x: float | None = None
    pca_y: float | None = None
    mom_21: float | None = None
    mom_63: float | None = None
    mom_126: float | None = None
    mom_252: float | None = None
    vol_63: float | None = None
    downside_vol_63: float | None = None
    mdd_126: float | None = None
    beta_126: float | None = None
    liquidity_21: float | None = None


class FinancialHistoryItem(BaseModel):
    quarter_key: str
    year: int
    quarter: int
    usable_from_date: str | None = None
    split: str
    cluster_id: int | None = None
    cluster_label: str | None = None
    pca_x: float | None = None
    pca_y: float | None = None
    shares: float | None = None
    bvps: float | None = None
    market_cap: float | None = None
    eps_ttm: float | None = None
    pe_ttm: float | None = None
    pb: float | None = None
    roe_ttm: float | None = None
    roa_ttm: float | None = None
    gross_margin: float | None = None
    net_margin: float | None = None
    revenue_growth: float | None = None
    profit_growth: float | None = None
    debt_to_equity: float | None = None
    current_ratio: float | None = None
    asset_turnover: float | None = None
    cfo_to_ni: float | None = None
    f_score: float | None = None
    m_score: float | None = None
    z_score_dp: float | None = None


class StockDetailResponse(BaseModel):
    ticker: str
    exchange: str | None = None
    market_periods: int
    financial_periods: int
    market_history: list[MarketHistoryItem]
    financial_history: list[FinancialHistoryItem]
