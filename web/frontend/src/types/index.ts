export interface HealthResponse {
  status: string;
  run_version: string;
  supabase_configured: boolean;
  supabase_connected: boolean;
}

export interface OverviewResponse {
  run_version: string;
  total_tickers: number;
  exchanges: Record<string, number>;
  period: string;
  market_periods: number;
  financial_periods: number;
  manifest: Record<string, unknown> | null;
}

export interface FinancialQuarterItem {
  quarter_key: string;
  usable_from_date: string | null;
}

export interface ClusteringDatesResponse {
  market_dates: string[];
  financial_quarters: FinancialQuarterItem[];
}

export interface PCAInfo {
  axis_labels: Record<string, string>;
  explained_variance_ratio: number[];
  loadings: Record<string, Record<string, number>>;
  fit_scope: string | null;
  total_explained_variance: number | null;
}

export interface ClusterCentroid {
  cluster_id: number;
  cluster_label: string;
  pca_x: number;
  pca_y: number;
  count: number;
}

export interface ClusterStat {
  cluster_id: number | null;
  cluster_label: string;
  count: number;
  pct_of_total: number;
  pct_of_clustered: number | null;
}

export interface MarketClusterPoint {
  ticker: string;
  exchange: string | null;
  as_of_date: string;
  split: string;
  cluster_id: number | null;
  cluster_label: string | null;
  is_liquid: boolean;
  pca_x: number;
  pca_y: number;
  mom_21: number | null;
  mom_63: number | null;
  mom_126: number | null;
  mom_252: number | null;
  vol_63: number | null;
  downside_vol_63: number | null;
  mdd_126: number | null;
  beta_126: number | null;
  liquidity_21: number | null;
}

export interface IlliquidStockItem {
  ticker: string;
  exchange: string | null;
  as_of_date: string;
  split: string;
  cluster_id: number | null;
  cluster_label: string | null;
  is_liquid: boolean;
  liquidity_21: number | null;
}

export interface MarketClusteringResponse {
  system: "market";
  as_of_date: string;
  split: string | null;
  total: number;
  liquid_count: number;
  illiquid_count: number;
  pca_info: PCAInfo | null;
  centroids: ClusterCentroid[];
  cluster_stats: ClusterStat[];
  items: MarketClusterPoint[];
  illiquid_items: IlliquidStockItem[];
}

export interface FinancialClusterPoint {
  ticker: string;
  exchange: string | null;
  quarter_key: string;
  year: number;
  quarter: number;
  usable_from_date: string | null;
  split: string;
  cluster_id: number;
  cluster_label: string | null;
  pca_x: number;
  pca_y: number;
  roe_ttm: number | null;
  roa_ttm: number | null;
  gross_margin: number | null;
  net_margin: number | null;
  revenue_growth: number | null;
  profit_growth: number | null;
  debt_to_equity: number | null;
  current_ratio: number | null;
  asset_turnover: number | null;
  pe_ttm: number | null;
  pb: number | null;
  f_score: number | null;
  z_score_dp: number | null;
}

export interface UnclusteredFinancialItem {
  ticker: string;
  exchange: string | null;
  quarter_key: string;
  usable_from_date: string | null;
  split: string;
  cluster_id: number | null;
  cluster_label: string | null;
}

export interface FinancialClusteringResponse {
  system: "financial";
  quarter_key: string;
  usable_from_date: string | null;
  split: string | null;
  total: number;
  clustered_count: number;
  unclustered_count: number;
  pca_info: PCAInfo | null;
  centroids: ClusterCentroid[];
  cluster_stats: ClusterStat[];
  items: FinancialClusterPoint[];
  unclustered_items: UnclusteredFinancialItem[];
}

export interface PerformanceMetricItem {
  segment: string;
  strategy: string;
  n_periods: number;
  total_return_pct: number | null;
  cagr_pct: number | null;
  volatility_pct: number | null;
  max_drawdown_pct: number | null;
  calmar_ratio: number | null;
  positive_month_pct: number | null;
  avg_num_stocks: number | null;
}

export interface NavSeriesItem {
  segment: string;
  date: string;
  strategy: string;
  nav: number;
  drawdown_pct: number | null;
}

export interface BacktestSummaryResponse {
  metrics: PerformanceMetricItem[];
  nav_series: NavSeriesItem[];
}

export interface TargetPortfolioItem {
  decision_date: string;
  segment: string;
  ticker: string;
  rank: number;
  is_top_30: boolean;
  combined_score: number | null;
  mc1_mom_126: number | null;
  mc2_downside_vol_63: number | null;
  mc3_liquidity_21: number | null;
  fc1_roe: number | null;
  fc2_f_score: number | null;
  fc3_z_score: number | null;
  target_weight: number | null;
  status_flag: string | null;
}

export interface BacktestTargetsResponse {
  available_dates: string[];
  decision_date: string | null;
  segment: string | null;
  total_candidates: number;
  selected_count: number;
  items: TargetPortfolioItem[];
}

export interface StockSearchItem {
  ticker: string;
  exchange: string | null;
}

export interface StockSearchResponse {
  items: StockSearchItem[];
}

export interface MarketHistoryItem {
  as_of_date: string;
  split: string;
  cluster_id: number | null;
  cluster_label: string | null;
  is_liquid: boolean;
  pca_x: number | null;
  pca_y: number | null;
  mom_21: number | null;
  mom_63: number | null;
  mom_126: number | null;
  mom_252: number | null;
  vol_63: number | null;
  downside_vol_63: number | null;
  mdd_126: number | null;
  beta_126: number | null;
  liquidity_21: number | null;
}

export interface FinancialHistoryItem {
  quarter_key: string;
  year: number;
  quarter: number;
  usable_from_date: string | null;
  split: string;
  cluster_id: number | null;
  cluster_label: string | null;
  pca_x: number | null;
  pca_y: number | null;
  shares: number | null;
  bvps: number | null;
  market_cap: number | null;
  eps_ttm: number | null;
  pe_ttm: number | null;
  pb: number | null;
  roe_ttm: number | null;
  roa_ttm: number | null;
  gross_margin: number | null;
  net_margin: number | null;
  revenue_growth: number | null;
  profit_growth: number | null;
  debt_to_equity: number | null;
  current_ratio: number | null;
  asset_turnover: number | null;
  cfo_to_ni: number | null;
  f_score: number | null;
  m_score: number | null;
  z_score_dp: number | null;
}

export interface StockDetailResponse {
  ticker: string;
  exchange: string | null;
  market_periods: number;
  financial_periods: number;
  market_history: MarketHistoryItem[];
  financial_history: FinancialHistoryItem[];
}
