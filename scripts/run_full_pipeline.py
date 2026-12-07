"""End-to-end M1 -> M2 -> M3 -> Supabase pipeline orchestrator for DELTA.

Modes:
  - full:        M1 Market + M1 Financial + M2 Market + M2 Financial + M3 Backtest + Gate + Seed
  - monthly:     M1 Market + M2 Market (--skip-benchmark) + M3 Backtest + Gate + Seed
  - financial:   M1 Financial + M2 Financial (--skip-benchmark) + M3 Backtest + Gate + Seed
  - m2-m3-only:  M2 Market + M2 Financial + M3 Backtest + Gate + Seed (no network crawl)

Usage:
  python scripts/run_full_pipeline.py --mode m2-m3-only --dry-run
  python scripts/run_full_pipeline.py --mode monthly
  python scripts/run_full_pipeline.py --mode full
"""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import subprocess
import sys
import time

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent


def run_step(label: str, cmd: list[str]) -> None:
    """Execute a subprocess step and fail-closed on non-zero exit code."""
    print(f"\n{'=' * 72}")
    print(f"[PIPELINE] {label}")
    print(f"[CMD] {' '.join(cmd)}")
    print(f"{'=' * 72}")
    t0 = time.time()
    subprocess.run(cmd, cwd=str(ROOT), check=True)
    print(f"[PIPELINE] {label} -> DONE ({time.time() - t0:.2f}s)")


def verify_data_gate() -> None:
    """Fail-closed quality gate before seeding Supabase."""
    print(f"\n{'=' * 72}")
    print("[PIPELINE] Data Quality Gate")
    print(f"{'=' * 72}")

    mkt_path = ROOT / "data" / "clustering" / "market" / "market_clustering_labels_2016_2025.parquet"
    fin_path = ROOT / "data" / "clustering" / "financial" / "financial_clustering_labels_2016_2025.parquet"
    m3_dir = ROOT / "data" / "experiments" / "m3" / "canonical_run_2016_2025"
    metrics_path = m3_dir / "m3_performance_metrics_train_test.csv"
    manifest_path = m3_dir / "manifest.json"

    for p in (mkt_path, fin_path, metrics_path, manifest_path):
        if not p.exists():
            raise FileNotFoundError(f"Gate failed: missing required artifact {p}")

    df_mkt = pd.read_parquet(mkt_path, columns=["ticker", "as_of_date"])
    df_fin = pd.read_parquet(fin_path, columns=["ticker", "quarter_id"])
    df_metrics = pd.read_csv(metrics_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    if df_mkt.empty or df_fin.empty or df_metrics.empty:
        raise ValueError("Gate failed: one or more output tables are empty.")
    if manifest.get("status") != "COMPLETED":
        raise ValueError(f"Gate failed: unexpected M3 manifest status {manifest.get('status')}")

    print(
        f"[GATE PASS] Market: {len(df_mkt):,} rows ({df_mkt['as_of_date'].nunique()} months) | "
        f"Financial: {len(df_fin):,} rows ({df_fin['quarter_id'].nunique()} quarters) | "
        f"M3 metrics: {len(df_metrics)} rows"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Orchestrate M1 -> M2 -> M3 -> Supabase pipeline.")
    parser.add_argument(
        "--mode",
        choices=("full", "monthly", "financial", "m2-m3-only"),
        default="monthly",
        help="Execution mode (default: monthly).",
    )
    parser.add_argument(
        "--to-year",
        type=int,
        default=date.today().year,
        help="Target upper year for M1 financial collection (default: current year).",
    )
    parser.add_argument(
        "--run-benchmark",
        action="store_true",
        help="Run full 28-config M2 benchmark instead of fast label generation.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run seed_data.py in --dry-run mode without writing to Supabase.",
    )
    parser.add_argument(
        "--skip-seed",
        action="store_true",
        help="Skip seeding Supabase at the end.",
    )
    args = parser.parse_args()

    py = sys.executable
    t_all = time.time()
    m2_flags = [] if args.run_benchmark else ["--skip-benchmark"]

    if args.mode in ("full", "monthly"):
        run_step("M1 Market: Collect DStock prices", [py, "scripts/collect_dstock_market_prices.py"])
        run_step("M1 Market: Build C8 V2 canonical & features", [py, "scripts/build_dstock_c8_v2.py"])

    if args.mode in ("full", "financial"):
        run_step(
            "M1 Financial: Collect DStock financials",
            [py, "scripts/collect_dstock_financials.py", "--to-year", str(args.to_year)],
        )
        run_step(
            "M1 Financial: Collect exchange disclosure dates",
            [py, "scripts/collect_exchange_disclosure_dates.py", "--live-crawl", "--to-year", str(args.to_year)],
        )
        run_step("M1 Financial: Build quarterly indicators", [py, "scripts/build_quarterly_indicators.py"])
        run_step("M1 Financial: Merge gold B-PIT indicators", [py, "scripts/merge_and_build_gold_indicators.py"])

    if args.mode in ("full", "monthly", "m2-m3-only"):
        run_step("M2 Market Clustering", [py, "scripts/run_m2_market.py", *m2_flags])

    if args.mode in ("full", "financial", "m2-m3-only"):
        run_step("M2 Financial Clustering (B-PIT)", [py, "scripts/run_m2_financial.py", *m2_flags])

    run_step("M3 Backtest & Target Portfolios", [py, "scripts/run_m3_backtest.py"])

    verify_data_gate()

    if not args.skip_seed:
        seed_cmd = [py, "web/database/seed_data.py"]
        if args.dry_run:
            seed_cmd.append("--dry-run")
        run_step("Seed Supabase Serving Database", seed_cmd)

    print(f"\n[PIPELINE COMPLETE] Mode={args.mode} finished in {time.time() - t_all:.2f}s.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
