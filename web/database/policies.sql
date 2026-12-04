-- Bat Row Level Security (RLS) va chi cap quyen doc (SELECT)
ALTER TABLE run_manifests ENABLE ROW LEVEL SECURITY;
ALTER TABLE market_snapshots ENABLE ROW LEVEL SECURITY;
ALTER TABLE financial_snapshots ENABLE ROW LEVEL SECURITY;
ALTER TABLE m3_performance_metrics ENABLE ROW LEVEL SECURITY;
ALTER TABLE m3_nav_series ENABLE ROW LEVEL SECURITY;
ALTER TABLE m3_target_portfolios ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "read_only_run_manifests" ON run_manifests;
CREATE POLICY "read_only_run_manifests"
    ON run_manifests FOR SELECT USING (true);

DROP POLICY IF EXISTS "read_only_market_snapshots" ON market_snapshots;
CREATE POLICY "read_only_market_snapshots"
    ON market_snapshots FOR SELECT USING (true);

DROP POLICY IF EXISTS "read_only_financial_snapshots" ON financial_snapshots;
CREATE POLICY "read_only_financial_snapshots"
    ON financial_snapshots FOR SELECT USING (true);

DROP POLICY IF EXISTS "read_only_m3_performance_metrics" ON m3_performance_metrics;
CREATE POLICY "read_only_m3_performance_metrics"
    ON m3_performance_metrics FOR SELECT USING (true);

DROP POLICY IF EXISTS "read_only_m3_nav_series" ON m3_nav_series;
CREATE POLICY "read_only_m3_nav_series"
    ON m3_nav_series FOR SELECT USING (true);

DROP POLICY IF EXISTS "read_only_m3_target_portfolios" ON m3_target_portfolios;
CREATE POLICY "read_only_m3_target_portfolios"
    ON m3_target_portfolios FOR SELECT USING (true);

-- Cap quyen toi thieu cho anon/authenticated (chi doc) va service_role (seed)
GRANT USAGE ON SCHEMA public TO anon, authenticated, service_role;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO anon, authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO service_role;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO service_role;
