"""Recompute canonical feature snapshots with 2015 lookback included (2016-2025, 120 snapshots)."""
from __future__ import annotations

import csv
import json
import math
import sys
import time
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from statistics import covariance, mean, stdev, variance

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from delta_t1.features.market import (
    drawdown, full_window, market_metadata_available,
    momentum, returns, subtract_years
)

CANONICAL_DIR = ROOT / "data" / "clustering" / "market" / "canonical"
TARGET_START = "2016-01-04"
LOOKBACK_START = "2015-01-05"
REQUIRED_FEATURES = (
    "mom_21", "mom_63", "mom_126", "mom_252",
    "vol_63", "downside_vol_63", "mdd_126", "beta_126", "liquidity_21"
)

def build_full_trading_calendar():
    print("1. Building full 2015-2025 trading calendar...")
    vnindex_file = ROOT / "data" / "crawl" / "market" / "VNINDEX.parquet"
    df_vn = pd.read_parquet(vnindex_file).sort_values("trade_date").reset_index(drop=True)
    
    # 2015 sessions
    df_2015 = df_vn[(df_vn["trade_date"] >= "2015-01-01") & (df_vn["trade_date"] <= "2015-12-31")].copy()
    df_2015["month"] = df_2015["trade_date"].str.slice(0, 7)
    month_ends_2015 = set(df_2015.groupby("month")["trade_date"].max())
    
    rows_2015 = []
    for d in df_2015["trade_date"].tolist():
        for ex in ["HNX", "HOSE", "UPCOM"]:
            rows_2015.append({
                "available_at": f"{d}T17:00:00+07:00",
                "close_at": f"{d}T15:00:00+07:00",
                "data_version": "expanded-trading-calendar-2015-2025-v1",
                "decision_at": f"{d}T17:00:00+07:00",
                "exchange": ex,
                "fetched_at": "2026-10-21T00:00:00+00:00",
                "is_month_end": bool(d in month_ends_2015),
                "is_open": True,
                "open_at": None,
                "source": "vnindex_observed_session_union",
                "trade_date": d
            })
            
    # 2016-2025 legacy sessions
    cal_legacy = ROOT / "data" / "market_2016_2025" / "canonical" / "trading_calendar.jsonl"
    rows_2016_2025 = []
    with open(cal_legacy, "r", encoding="utf-8") as f:
        for line in f:
            rows_2016_2025.append(json.loads(line))
            
    all_cal = rows_2015 + rows_2016_2025
    all_cal.sort(key=lambda r: (r["trade_date"], r["exchange"]))
    
    cal_dst = CANONICAL_DIR / "trading_calendar.jsonl"
    with open(cal_dst, "w", encoding="utf-8") as f:
        for r in all_cal:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
    print(f"   Saved {len(all_cal):,} trading calendar entries (2015-2025).")
    
    # Return calendar map by exchange
    calendars = defaultdict(list)
    for r in all_cal:
        if r.get("is_open"):
            calendars[r["exchange"]].append(r)
    for rows in calendars.values():
        rows.sort(key=lambda x: x["trade_date"])
    return calendars, df_vn

def main():
    t0 = time.time()
    calendars, df_vn = build_full_trading_calendar()
    
    # Benchmark VNINDEX mapping
    print("2. Mapping VNINDEX benchmark sessions...")
    benchmark = {}
    for _, r in df_vn.iterrows():
        d = str(r["trade_date"])
        cl = float(r["close"] or 0)
        benchmark[d] = {
            "close": cl / 1000.0 if cl > 10000 else cl,
            "available_at": f"{d}T15:30:00+07:00"
        }
        
    # Securities
    print("3. Loading securities metadata...")
    sec_dst = CANONICAL_DIR / "securities.jsonl"
    securities = []
    with open(sec_dst, "r", encoding="utf-8") as f:
        for line in f:
            securities.append(json.loads(line))
    print(f"   Loaded {len(securities):,} securities.")
    
    # Feature calculation configuration
    config = {
        "required_features": list(REQUIRED_FEATURES),
        "accepted_adjustments": ["vendor_adjusted"],
        "readiness_policy": "MARKET_FEATURE_READINESS_V2",
        "minimum_history_years": 3,
        "market_observation_routing": "OBSERVED_PROVIDER_INTERVAL",
        "data_mode": "real",
        "maximum_missing_sessions": 253,
    }
    
    raw_dir = ROOT / "data" / "crawl" / "market"
    feat_dst = CANONICAL_DIR / "feature_snapshots.jsonl"
    total_written = 0
    t_feat_start = time.time()
    
    print("4. Calculating streaming feature snapshots across 120 monthly snapshots...")
    with open(feat_dst, "w", encoding="utf-8") as feat_out:
        for idx, meta in enumerate(securities):
            ticker = meta["ticker"]
            sid = meta["security_id"]
            exchange = meta["exchange"]
            
            p_file = raw_dir / f"{ticker}.parquet"
            if not p_file.exists():
                continue
                
            df_sym = pd.read_parquet(p_file)
            price_map = {}
            for _, r in df_sym.iterrows():
                d = str(r["trade_date"])
                price_map[d] = {
                    "adj_close": float(r["adj_close"]) if pd.notnull(r["adj_close"]) else None,
                    "close": float(r["close"]) if pd.notnull(r["close"]) else None,
                    "traded_value": float(r["traded_value"] or 0),
                    "volume": float(r["volume"] or 0),
                    "available_at": f"{d}T15:30:00+07:00",
                    "adjustment_basis": "vendor_adjusted"
                }
                
            exchange_sessions = calendars.get(exchange, [])
            series, benchmark_series, liquidity, session_days = [], [], [], []
            previous_basis = None
            
            for session in exchange_sessions:
                day = session["trade_date"]
                row = price_map.get(day)
                cutoff = datetime.fromisoformat(session["decision_at"])
                metadata_usable = market_metadata_available(meta, cutoff, config, True)
                usable = bool(row and datetime.fromisoformat(row["available_at"]) <= cutoff and metadata_usable)
                
                if usable and previous_basis is not None and previous_basis != row["adjustment_basis"]:
                    series, benchmark_series, liquidity, session_days = [], [], [], []
                if usable:
                    previous_basis = row["adjustment_basis"]
                    
                series.append(row["adj_close"] if usable else None)
                session_days.append(day)
                bench = benchmark.get(day)
                benchmark_series.append(bench["close"] if bench and datetime.fromisoformat(bench["available_at"]) <= cutoff else None)
                liquidity.append(row["traded_value"] if usable else None)
                
                # Monthly snapshot evaluation starting from TARGET_START (2016-01-04)
                if not session["is_month_end"] or day < TARGET_START:
                    continue
                    
                observed_days = [obs for obs, val in zip(session_days, series) if val is not None]
                history_start = observed_days[0] if observed_days else None
                history_days = (date.fromisoformat(day) - date.fromisoformat(history_start)).days if history_start else None
                has_minimum_history = bool(
                    history_start and date.fromisoformat(history_start) <= subtract_years(date.fromisoformat(day), 3)
                )
                
                feat = {
                    "security_id": sid,
                    "ticker": ticker,
                    "as_of_date": day,
                    "available_at": session["decision_at"],
                    "feature_version": "2.0.0",
                    "data_version": "DSTOCK_C8_COMPLETE_ONLY_V2",
                    "data_mode": "real",
                    "lookback_observations": sum(v is not None for v in series[-253:]),
                    "missing_count": sum(v is None for v in series[-253:]),
                    "history_start_date": history_start,
                    "history_calendar_days": history_days,
                    "history_observations": len(observed_days),
                    "adjustment_basis": previous_basis,
                }
                
                # 1. Price Momentum (4 features)
                for w in (21, 63, 126, 252):
                    feat[f"mom_{w}"] = momentum(series, w)
                    
                # 2. Risk & Volatility (4 features)
                daily_returns = returns(series[-253:])
                tail_63 = full_window(daily_returns, 63)
                dev_63 = stdev(tail_63) if tail_63 else None
                feat["vol_63"] = dev_63 * math.sqrt(252) if dev_63 is not None else None
                
                downside_tail = full_window(daily_returns, 63)
                feat["downside_vol_63"] = (
                    math.sqrt(mean(min(v, 0) ** 2 for v in downside_tail) * 252)
                    if downside_tail else None
                )
                feat["mdd_126"] = drawdown(series, 126)
                
                stock_tail = full_window(daily_returns, 126)
                market_tail = full_window(returns(benchmark_series[-127:]), 126)
                feat["beta_126"] = (
                    covariance(stock_tail, market_tail) / variance(market_tail)
                    if stock_tail and market_tail and variance(market_tail) > 1e-16 else None
                )
                
                # 3. Liquidity (1 feature)
                liquidity_tail = full_window(liquidity, 21)
                feat["liquidity_21"] = mean(liquidity_tail) if liquidity_tail else None
                
                # Eligibility & reasons
                reasons = {name: "insufficient_window_or_gap" for name, val in feat.items() if val is None}
                if not has_minimum_history:
                    reasons["history"] = "minimum_3_calendar_years_of_observed_data"
                if feat["missing_count"] > 253:
                    reasons["metadata"] = "missing_session_threshold"
                    
                feat["na_reason"] = reasons
                feature_complete = not any(feat[n] is None for n in REQUIRED_FEATURES)
                market_feature_ready = feature_complete and has_minimum_history and "metadata" not in reasons
                
                feat["feature_complete"] = feature_complete
                feat["market_feature_ready_v2"] = market_feature_ready
                feat["eligibility"] = market_feature_ready
                
                if not has_minimum_history and "metadata" not in reasons:
                    feat["universe_segment"] = "REFERENCE_ONLY"
                elif feat["eligibility"]:
                    feat["universe_segment"] = "ELIGIBLE_FOR_CLUSTERING"
                else:
                    feat["universe_segment"] = "EXCLUDED"
                    
                feat_out.write(json.dumps(feat, ensure_ascii=False, sort_keys=True) + "\n")
                total_written += 1
                
            if (idx + 1) % 200 == 0 or idx == len(securities) - 1:
                print(f"   Processed {idx + 1}/{len(securities)} tickers ({total_written:,} snapshots written)...")
                
    print(f"5. Exporting feature_snapshots.parquet...")
    feat_records = []
    with open(feat_dst, "r", encoding="utf-8") as f:
        for line in f:
            feat_records.append(json.loads(line))
    df_feat = pd.DataFrame(feat_records)
    if "na_reason" in df_feat.columns:
        df_feat["na_reason"] = df_feat["na_reason"].apply(lambda x: json.dumps(x, ensure_ascii=False) if isinstance(x, dict) else str(x))
    df_feat.to_parquet(CANONICAL_DIR / "feature_snapshots.parquet", index=False, compression="snappy")
    print(f"   Exported {len(df_feat):,} rows to feature_snapshots.parquet in {time.time() - t0:.1f}s.")

if __name__ == "__main__":
    main()
