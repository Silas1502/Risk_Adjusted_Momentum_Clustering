-- Bat Row Level Security (RLS) va chi cap quyen doc (SELECT)
ALTER TABLE run_manifests ENABLE ROW LEVEL SECURITY;
ALTER TABLE market_snapshots ENABLE ROW LEVEL SECURITY;
ALTER TABLE financial_snapshots ENABLE ROW LEVEL SECURITY;
ALTER TABLE m3_performance_metrics ENABLE ROW LEVEL SECURITY;
ALTER TABLE m3_nav_series ENABLE ROW LEVEL SECURITY;
ALTER TABLE m3_target_portfolios ENABLE ROW LEVEL SECURITY;

CREATE POLICY "read_only_run_manifests"
    ON run_manifests FOR SELECT USING (true);

CREATE POLICY "read_only_market_snapshots"
    ON market_snapshots FOR SELECT USING (true);

CREATE POLICY "read_only_financial_snapshots"
    ON financial_snapshots FOR SELECT USING (true);

CREATE POLICY "read_only_m3_performance_metrics"
    ON m3_performance_metrics FOR SELECT USING (true);

CREATE POLICY "read_only_m3_nav_series"
    ON m3_nav_series FOR SELECT USING (true);

CREATE POLICY "read_only_m3_target_portfolios"
    ON m3_target_portfolios FOR SELECT USING (true);
