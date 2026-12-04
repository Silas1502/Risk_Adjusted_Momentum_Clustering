-- DStock M1-M2-M3 (2016-2025) - Supabase PostgreSQL Schema
-- Quy tac: Giu nguyen NULL cho du lieu thieu (khong dung DEFAULT 0).

-- 1. Luu cau hinh & phien ban run da khoa (manifest.json)
CREATE TABLE IF NOT EXISTS run_manifests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_version TEXT NOT NULL UNIQUE,
    config_json JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. Du lieu phan cum & 9 dac trung Thi truong theo thang (C8 V2)
CREATE TABLE IF NOT EXISTS market_snapshots (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ticker TEXT NOT NULL,
    exchange TEXT,
    as_of_date DATE NOT NULL,
    split TEXT NOT NULL CHECK (split IN ('TRAIN', 'TEST')),
    cluster_id INT,
    cluster_label TEXT,
    is_liquid BOOLEAN NOT NULL DEFAULT TRUE,
    pca_x DOUBLE PRECISION,
    pca_y DOUBLE PRECISION,
    mom_21 DOUBLE PRECISION,
    mom_63 DOUBLE PRECISION,
    mom_126 DOUBLE PRECISION,
    mom_252 DOUBLE PRECISION,
    vol_63 DOUBLE PRECISION,
    downside_vol_63 DOUBLE PRECISION,
    mdd_126 DOUBLE PRECISION,
    beta_126 DOUBLE PRECISION,
    liquidity_21 DOUBLE PRECISION,
    UNIQUE (ticker, as_of_date)
);

CREATE INDEX IF NOT EXISTS idx_market_snapshots_date
    ON market_snapshots (as_of_date);
CREATE INDEX IF NOT EXISTS idx_market_snapshots_ticker_date
    ON market_snapshots (ticker, as_of_date DESC);

-- 3. Du lieu phan cum B-PIT & day du 19 chi so Tai chinh theo quy
CREATE TABLE IF NOT EXISTS financial_snapshots (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ticker TEXT NOT NULL,
    exchange TEXT,
    quarter_key TEXT NOT NULL,
    year INT NOT NULL,
    quarter INT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    usable_from_date DATE,
    split TEXT NOT NULL CHECK (split IN ('TRAIN', 'TEST')),
    cluster_id INT,
    cluster_label TEXT,
    pca_x DOUBLE PRECISION,
    pca_y DOUBLE PRECISION,
    -- 19 chi so tai chinh quy chuan B-PIT (cho phep NULL)
    shares DOUBLE PRECISION,
    bvps DOUBLE PRECISION,
    market_cap DOUBLE PRECISION,
    eps_ttm DOUBLE PRECISION,
    pe_ttm DOUBLE PRECISION,
    pb DOUBLE PRECISION,
    roe_ttm DOUBLE PRECISION,
    roa_ttm DOUBLE PRECISION,
    gross_margin DOUBLE PRECISION,
    net_margin DOUBLE PRECISION,
    revenue_growth DOUBLE PRECISION,
    profit_growth DOUBLE PRECISION,
    debt_to_equity DOUBLE PRECISION,
    current_ratio DOUBLE PRECISION,
    asset_turnover DOUBLE PRECISION,
    cfo_to_ni DOUBLE PRECISION,
    f_score DOUBLE PRECISION,
    m_score DOUBLE PRECISION,
    z_score_dp DOUBLE PRECISION,
    UNIQUE (ticker, quarter_key)
);

CREATE INDEX IF NOT EXISTS idx_financial_snapshots_quarter
    ON financial_snapshots (quarter_key);
CREATE INDEX IF NOT EXISTS idx_financial_snapshots_ticker_usable
    ON financial_snapshots (ticker, usable_from_date DESC);

-- 4. Bang tong hop hieu nang Backtest M3 (Train & Test, khong Sharpe Ratio)
CREATE TABLE IF NOT EXISTS m3_performance_metrics (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    segment TEXT NOT NULL,
    strategy TEXT NOT NULL,
    n_periods INT NOT NULL,
    total_return_pct DOUBLE PRECISION,
    cagr_pct DOUBLE PRECISION,
    volatility_pct DOUBLE PRECISION,
    max_drawdown_pct DOUBLE PRECISION,
    calmar_ratio DOUBLE PRECISION,
    positive_month_pct DOUBLE PRECISION,
    avg_num_stocks DOUBLE PRECISION,
    UNIQUE (segment, strategy)
);

-- 5. Chuoi thoi gian NAV & Drawdown cua 4 chien luoc
CREATE TABLE IF NOT EXISTS m3_nav_series (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    segment TEXT NOT NULL,
    date DATE NOT NULL,
    strategy TEXT NOT NULL,
    nav DOUBLE PRECISION NOT NULL,
    drawdown_pct DOUBLE PRECISION,
    UNIQUE (segment, date, strategy)
);

CREATE INDEX IF NOT EXISTS idx_m3_nav_segment_date
    ON m3_nav_series (segment, date);

-- 6. Danh muc muc tieu M3, 6 chi so & Ranking theo decision_date
CREATE TABLE IF NOT EXISTS m3_target_portfolios (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    decision_date DATE NOT NULL,
    segment TEXT NOT NULL,
    ticker TEXT NOT NULL,
    rank INT NOT NULL,
    is_top_30 BOOLEAN NOT NULL,
    combined_score DOUBLE PRECISION,
    mc1_mom_126 DOUBLE PRECISION,
    mc2_downside_vol_63 DOUBLE PRECISION,
    mc3_liquidity_21 DOUBLE PRECISION,
    fc1_roe DOUBLE PRECISION,
    fc2_f_score DOUBLE PRECISION,
    fc3_z_score DOUBLE PRECISION,
    target_weight DOUBLE PRECISION,
    status_flag TEXT,
    UNIQUE (decision_date, ticker)
);

CREATE INDEX IF NOT EXISTS idx_m3_targets_date_rank
    ON m3_target_portfolios (decision_date, rank);
