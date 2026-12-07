"""M3 Point-in-Time Multi-Factor Backtest runner (extracted from notebooks/M3_backtest_2016_2025.ipynb).

Performs strict As-Of Join (publication_date < decision_date), ranks COMBINED
candidates by 6 criteria (MC1-MC3, FC1-FC3), applies Top 30% + 50% hysteresis,
runs Train (2016-2023) and Test (2024+) backtests with transaction fees, and
exports canonical M3 artifacts.

Usage:
  python scripts/run_m3_backtest.py
  python scripts/run_m3_backtest.py --save-plots
"""

from __future__ import annotations

import argparse
from bisect import bisect_right
import json
import math
from pathlib import Path
import sys
import time
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "src"))

SEED = 42
np.random.seed(SEED)

CONFIG_M3 = {
    "version": "M3_10Y_CANONICAL_2016_2025",
    "market_model": "K-Means (k=3, C8 V2)",
    "financial_model": "K-Means (k=2, B-PIT)",
    "market_rule": "leading",
    "financial_rule": "leading",
    "top_share": 0.30,
    "hysteresis_hold_share": 0.50,
    "buy_fee": 0.0015,
    "sell_fee": 0.0025,
    "n_min": 10,
    "stale_months": 18,
    "combined_weight_market": 0.50,
    "combined_weight_financial": 0.50,
    "segments": {
        "development": ("2016-01-29", "2023-12-29"),
        "holdout": ("2024-01-31", "2025-12-31"),
        "full_10y": ("2016-01-29", "2025-12-31"),
    },
}


def calc_percentile_rank(series: pd.Series, higher_is_better: bool = True) -> pd.Series:
    """Compute normalized percentile rank in [0, 1]."""
    valid = series.dropna()
    if len(valid) <= 1:
        return pd.Series(0.5, index=series.index)
    ranks = valid.rank(pct=True, ascending=higher_is_better)
    res = pd.Series(0.5, index=series.index)
    res.loc[ranks.index] = ranks
    return res


def load_monthly_prices(
    df_mkt: pd.DataFrame,
    path_monthly_prices: Path,
    path_calendar: Path,
    path_prices_daily: Path,
) -> tuple[pd.DataFrame, list[str]]:
    """Load trading calendar and monthly execution prices (re-extracting if stale)."""
    cal_dates: set[str] = set()
    with open(path_calendar, "r", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r.get("is_open"):
                cal_dates.add(r["trade_date"])
    sorted_cal = sorted(cal_dates)

    dec_dates = sorted(df_mkt["as_of_date"].astype(str).unique())
    latest_dec = dec_dates[-1]

    need_extract = not path_monthly_prices.exists()
    if not need_extract:
        df_prices = pd.read_parquet(path_monthly_prices)
        if df_prices.empty or str(df_prices["trade_date"].max()) < latest_dec:
            need_extract = True
    else:
        df_prices = pd.DataFrame()

    if need_extract:
        if not path_prices_daily.exists():
            if not df_prices.empty:
                print("[M3] Warning: prices_daily.jsonl missing; using existing monthly_prices parquet.")
                return df_prices, sorted_cal
            raise FileNotFoundError(f"Missing both {path_monthly_prices} and {path_prices_daily}")

        print("[M3] Extracting execution-session prices from prices_daily.jsonl...")
        t0 = time.time()
        target_dates = set(dec_dates)
        for d in dec_dates:
            idx = bisect_right(sorted_cal, d)
            if idx < len(sorted_cal):
                target_dates.add(sorted_cal[idx])

        extracted = []
        with open(path_prices_daily, "r", encoding="utf-8") as f:
            for line in f:
                pos = line.find('"trade_date": "')
                if pos != -1:
                    d = line[pos + 15 : pos + 25]
                    if d in target_dates:
                        r = json.loads(line)
                        extracted.append(
                            {
                                "ticker": r["ticker"],
                                "trade_date": d,
                                "adj_close": r.get("adj_close"),
                                "raw_close": r.get("raw_close"),
                                "volume": r.get("volume"),
                            }
                        )
        df_prices = pd.DataFrame(extracted)
        df_prices.to_parquet(path_monthly_prices, index=False)
        print(f"[M3] Extracted {len(df_prices):,} price rows in {time.time() - t0:.2f}s.")

    return df_prices, sorted_cal


def run_backtest_segment(
    df_seg_timeline: pd.DataFrame,
    target_portfolios: dict[str, dict[str, dict[str, float]]],
    price_lookup: dict[tuple[str, str], float],
    volume_lookup: dict[tuple[str, str], float],
    df_vnindex: dict[str, float],
    buy_fee: float = CONFIG_M3["buy_fee"],
    sell_fee: float = CONFIG_M3["sell_fee"],
    segment_name: str = "SEGMENT",
) -> dict[str, list[dict]]:
    """Simulate monthly execution with transaction fees under strict segment isolation."""
    seg_results: dict[str, list[dict]] = {s: [] for s in target_portfolios.keys()}
    seg_results["vnindex"] = []

    df_seg = df_seg_timeline.sort_values("decision_date").reset_index(drop=True)
    n_periods = len(df_seg) - 1
    if n_periods <= 0:
        raise ValueError(f"Segment {segment_name} does not have enough periods to compute returns.")

    prev_drifted: dict[str, dict[str, float]] = {s: {} for s in target_portfolios.keys()}

    for i in range(n_periods):
        curr_row = df_seg.iloc[i]
        next_row = df_seg.iloc[i + 1]
        d_curr = curr_row["decision_date"]
        e_curr = curr_row["execution_date"]
        e_next = next_row["execution_date"]

        for strat_name, strat_targets in target_portfolios.items():
            w_map = strat_targets.get(d_curr, {})

            if not w_map:
                sell_to = sum(prev_drifted[strat_name].values())
                cost = sell_to * sell_fee
                prev_drifted[strat_name] = {}
                seg_results[strat_name].append(
                    {
                        "segment": segment_name,
                        "decision_date": d_curr,
                        "execution_date": e_curr,
                        "next_execution_date": e_next,
                        "period_return": -cost,
                        "buy_turnover": 0.0,
                        "sell_turnover": sell_to,
                        "transaction_cost": cost,
                        "num_holdings": 0,
                        "status": "CASH_HOLDING",
                    }
                )
                continue

            exec_items = []
            for ticker, weight in w_map.items():
                p_buy = price_lookup.get((ticker, e_curr))
                p_sell = price_lookup.get((ticker, e_next))
                vol_buy = volume_lookup.get((ticker, e_curr), 0)
                if p_buy and p_sell and p_buy > 0 and vol_buy > 0:
                    exec_items.append((ticker, weight, (p_sell / p_buy) - 1.0))

            if not exec_items:
                sell_to = sum(prev_drifted[strat_name].values())
                cost = sell_to * sell_fee
                prev_drifted[strat_name] = {}
                seg_results[strat_name].append(
                    {
                        "segment": segment_name,
                        "decision_date": d_curr,
                        "execution_date": e_curr,
                        "next_execution_date": e_next,
                        "period_return": -cost,
                        "buy_turnover": 0.0,
                        "sell_turnover": sell_to,
                        "transaction_cost": cost,
                        "num_holdings": 0,
                        "status": "CASH_HOLDING",
                    }
                )
                continue

            tot_w = sum(w for _, w, _ in exec_items)
            new_weights = {t: w / tot_w for t, w, _ in exec_items}
            gross_ret = sum(new_weights[t] * r for t, _, r in exec_items)

            old_w = prev_drifted[strat_name]
            all_t = set(old_w.keys()) | set(new_weights.keys())
            buy_to = sum(max(0.0, new_weights.get(t, 0.0) - old_w.get(t, 0.0)) for t in all_t)
            sell_to = sum(max(0.0, old_w.get(t, 0.0) - new_weights.get(t, 0.0)) for t in all_t)

            cost = buy_to * buy_fee + sell_to * sell_fee
            net_ret = (1.0 + gross_ret) * (1.0 - cost) - 1.0

            if (1.0 + gross_ret) > 0:
                prev_drifted[strat_name] = {
                    t: new_weights[t] * (1.0 + r) / (1.0 + gross_ret)
                    for t, _, r in exec_items
                }
            else:
                prev_drifted[strat_name] = {}

            seg_results[strat_name].append(
                {
                    "segment": segment_name,
                    "decision_date": d_curr,
                    "execution_date": e_curr,
                    "next_execution_date": e_next,
                    "period_return": net_ret,
                    "buy_turnover": buy_to,
                    "sell_turnover": sell_to,
                    "transaction_cost": cost,
                    "num_holdings": len(exec_items),
                    "status": "INVESTED",
                }
            )

        v0 = df_vnindex.get(e_curr)
        v1 = df_vnindex.get(e_next)
        vn_ret = (v1 / v0 - 1.0) if (v0 and v1 and v0 > 0) else 0.0
        seg_results["vnindex"].append(
            {
                "segment": segment_name,
                "decision_date": d_curr,
                "execution_date": e_curr,
                "next_execution_date": e_next,
                "period_return": vn_ret,
                "buy_turnover": 0.0,
                "sell_turnover": 0.0,
                "transaction_cost": 0.0,
                "num_holdings": 1,
                "status": "BENCHMARK",
            }
        )

    return seg_results


def build_nav_and_metrics(
    seg_results: dict[str, list[dict]],
    seg_label: str,
    all_strategies: list[str],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build NAV series (starting at 1.0) and summary metrics (without Sharpe Ratio)."""
    df_nav = pd.DataFrame()
    df_nav["trade_date"] = [r["execution_date"] for r in seg_results["combined"]]
    df_nav["decision_date"] = [r["decision_date"] for r in seg_results["combined"]]
    df_nav["year"] = pd.to_datetime(df_nav["trade_date"]).dt.year
    df_nav["segment"] = seg_label

    records = []
    n_periods = len(df_nav)
    n_years = n_periods / 12.0

    for s in all_strategies:
        df_s = pd.DataFrame(seg_results[s])
        rets = df_s["period_return"].values
        nav = np.cumprod(1.0 + rets)
        df_nav[s] = nav

        tot_ret = nav[-1] - 1.0
        cagr = (1.0 + tot_ret) ** (1.0 / n_years) - 1.0 if n_years > 0 else 0.0
        ann_vol = np.std(rets) * np.sqrt(12.0)

        peaks = np.maximum.accumulate(nav)
        drawdowns = (nav - peaks) / peaks
        max_dd = np.min(drawdowns)
        calmar = abs(cagr / max_dd) if max_dd != 0 else 0.0
        win_rate = (rets > 0).mean()
        avg_holdings = df_s["num_holdings"].mean()

        records.append(
            {
                "Phân kỳ": seg_label,
                "Chiến lược": s.upper(),
                "Số kỳ": n_periods,
                "Tổng LN (%)": round(float(tot_ret * 100), 2),
                "CAGR (%)": round(float(cagr * 100), 2),
                "Độ biến động (%)": round(float(ann_vol * 100), 2),
                "Max Drawdown (%)": round(float(max_dd * 100), 2),
                "Calmar Ratio": round(float(calmar), 2),
                "Tỷ lệ tháng dương (%)": round(float(win_rate * 100), 1),
                "Số CP TB": round(float(avg_holdings), 1),
            }
        )

    return df_nav, pd.DataFrame(records)


def save_visualizations(
    out_m3_dir: Path,
    df_nav_train: pd.DataFrame,
    df_nav_test: pd.DataFrame,
    all_strategies: list[str],
    test_label: str,
) -> None:
    """Save Train vs Test NAV & Drawdown charts headlessly."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))

    palette = {
        "combined": "#d62728",
        "momentum_only": "#ff7f0e",
        "equal_weight": "#9467bd",
        "vnindex": "#7f7f7f",
    }
    labels_map = {
        "combined": "Combined (Market ∩ Financial)",
        "momentum_only": "Momentum-only",
        "equal_weight": "Equal-weight",
        "vnindex": "VNINDEX Benchmark",
    }

    d_train = pd.to_datetime(df_nav_train["trade_date"])
    for s in all_strategies:
        axes[0, 0].plot(
            d_train,
            df_nav_train[s],
            label=labels_map[s],
            color=palette[s],
            linewidth=2.6 if s == "combined" else (2.0 if s == "vnindex" else 1.3),
            linestyle="-" if s != "vnindex" else "--",
        )
    axes[0, 0].set_yscale("log")
    axes[0, 0].set_title("TẬP TRAIN (2016–2023): TĂNG TRƯỞNG NAV ĐỘC LẬP (GỐC = 1.0)", fontsize=12, fontweight="bold")
    axes[0, 0].set_ylabel("NAV (Log Scale)")
    axes[0, 0].legend(loc="upper left", fontsize=8.5)
    axes[0, 0].grid(True, which="both", linestyle=":", alpha=0.6)

    d_test = pd.to_datetime(df_nav_test["trade_date"])
    for s in all_strategies:
        axes[0, 1].plot(
            d_test,
            df_nav_test[s],
            label=labels_map[s],
            color=palette[s],
            linewidth=2.6 if s == "combined" else (2.0 if s == "vnindex" else 1.3),
            linestyle="-" if s != "vnindex" else "--",
        )
    axes[0, 1].set_title(f"{test_label.upper()}: TĂNG TRƯỞNG NAV ĐỘC LẬP (RESET GỐC = 1.0)", fontsize=12, fontweight="bold")
    axes[0, 1].set_ylabel("NAV")
    axes[0, 1].legend(loc="upper left", fontsize=8.5)
    axes[0, 1].grid(True, linestyle=":", alpha=0.6)

    for ax, d_idx, df_n, title in [
        (axes[1, 0], d_train, df_nav_train, "TẬP TRAIN: ĐỘ SỤT GIẢM TÀI SẢN TỪ ĐỈNH (%)"),
        (axes[1, 1], d_test, df_nav_test, f"{test_label.upper()}: ĐỘ SỤT GIẢM TÀI SẢN TỪ ĐỈNH (%)"),
    ]:
        for s in ["combined", "equal_weight", "vnindex"]:
            nav = df_n[s].values
            dd = (nav - np.maximum.accumulate(nav)) / np.maximum.accumulate(nav) * 100.0
            ax.plot(
                d_idx,
                dd,
                label=f"{labels_map[s]} (MDD: {dd.min():.1f}%)",
                color=palette[s],
                linewidth=2.2 if s == "combined" else 1.4,
                linestyle="-" if s != "vnindex" else "--",
            )
        ax.set_title(title, fontsize=12, fontweight="bold")
        ax.set_ylabel("Drawdown (%)")
        ax.legend(loc="lower left", fontsize=9)
        ax.grid(True, linestyle=":", alpha=0.6)

    plt.tight_layout()
    fig_path = out_m3_dir / "m3_backtest_train_test_visualizations.png"
    plt.savefig(fig_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"[M3] Saved visualization -> {fig_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run M3 Backtest & export canonical artifacts.")
    parser.add_argument("--save-plots", action="store_true", help="Also generate PNG visualization chart.")
    args = parser.parse_args()

    out_m3_dir = ROOT_DIR / "data" / "experiments" / "m3" / "canonical_run_2016_2025"
    out_m3_dir.mkdir(parents=True, exist_ok=True)

    path_mkt_labels = ROOT_DIR / "data" / "clustering" / "market" / "market_clustering_labels_2016_2025.parquet"
    path_fin_labels = ROOT_DIR / "data" / "clustering" / "financial" / "financial_clustering_labels_2016_2025.parquet"
    path_monthly_prices = ROOT_DIR / "data" / "clustering" / "market" / "canonical" / "monthly_prices_2016_2025.parquet"
    path_prices_daily = ROOT_DIR / "data" / "clustering" / "market" / "canonical" / "prices_daily.jsonl"
    path_calendar = ROOT_DIR / "data" / "clustering" / "market" / "canonical" / "trading_calendar.jsonl"
    path_benchmark = ROOT_DIR / "data" / "clustering" / "market" / "canonical" / "benchmark_daily.jsonl"

    df_mkt = pd.read_parquet(path_mkt_labels)
    df_mkt["as_of_date"] = df_mkt["as_of_date"].astype(str)
    df_fin = pd.read_parquet(path_fin_labels)
    df_prices, trading_calendar = load_monthly_prices(df_mkt, path_monthly_prices, path_calendar, path_prices_daily)

    vnindex_records = []
    with open(path_benchmark, "r", encoding="utf-8") as f:
        for line in f:
            vnindex_records.append(json.loads(line))
    df_vnindex = (
        pd.DataFrame(vnindex_records)
        .drop_duplicates(subset=["trade_date"])
        .set_index("trade_date")["close"]
        .to_dict()
    )

    decision_dates = sorted(df_mkt["as_of_date"].unique())
    rebalance_timeline = []
    for d in decision_dates:
        idx = bisect_right(trading_calendar, d)
        if idx < len(trading_calendar):
            rebalance_timeline.append(
                {
                    "decision_date": d,
                    "execution_date": trading_calendar[idx],
                    "year": int(d[:4]),
                    "month": int(d[5:7]),
                }
            )
    df_timeline = pd.DataFrame(rebalance_timeline)
    df_timeline["split"] = np.where(df_timeline["year"] <= 2023, "TRAIN", "TEST")

    max_test_year = int(df_timeline["year"].max())
    max_dec_date = df_timeline["decision_date"].max()
    CONFIG_M3["segments"]["holdout"] = ("2024-01-31", max_dec_date)
    CONFIG_M3["segments"]["full_10y"] = ("2016-01-29", max_dec_date)

    df_fin_pit = df_fin.copy()
    df_fin_pit["pub_date_str"] = df_fin_pit["publication_date"].astype(str)
    df_fin_pit = df_fin_pit.drop(columns=["ticker"], errors="ignore")

    clean_prices = df_prices[df_prices["adj_close"] > 0].drop_duplicates(subset=["ticker", "trade_date"])
    price_lookup = clean_prices.set_index(["ticker", "trade_date"])["adj_close"].to_dict()
    volume_lookup = clean_prices.set_index(["ticker", "trade_date"])["volume"].to_dict()

    prev_held_comb: set[str] = set()
    prev_split_comb: str | None = None
    target_portfolios: dict[str, dict[str, dict[str, float]]] = {
        "combined": {},
        "momentum_only": {},
        "equal_weight": {},
    }

    for _, row in df_timeline.iterrows():
        d_date = row["decision_date"]
        d_year = row["year"]

        m_snap = df_mkt[df_mkt["as_of_date"] == d_date]
        m_liquid = m_snap[m_snap["liquidity_status"] == "LIQUID"].copy()
        m_leading = m_liquid[m_liquid["is_leading"] == 1].copy()

        f_pub = df_fin_pit[df_fin_pit["pub_date_str"] < d_date]
        if len(f_pub) > 0:
            f_latest = f_pub.sort_values(by=["year", "quarter"]).groupby("symbol").last().reset_index()
            f_fresh = f_latest[f_latest["year"] >= d_year - 2].copy()
            f_leading = f_fresh[f_fresh["is_leading"] == 1].copy()
        else:
            f_leading = pd.DataFrame(columns=df_fin_pit.columns)

        comb_candidates = pd.merge(m_leading, f_leading, left_on="ticker", right_on="symbol", suffixes=("_mkt", "_fin"))
        if len(comb_candidates) >= CONFIG_M3["n_min"]:
            p_mc1 = calc_percentile_rank(comb_candidates["mom_126"], higher_is_better=True)
            p_mc2 = calc_percentile_rank(comb_candidates["downside_vol_63"], higher_is_better=False)
            p_mc3 = calc_percentile_rank(comb_candidates["liquidity_21"], higher_is_better=True)
            s_mkt = (p_mc1 + p_mc2 + p_mc3) / 3.0

            p_fc1 = calc_percentile_rank(comb_candidates["roe_ttm"], higher_is_better=True)
            p_fc2 = calc_percentile_rank(comb_candidates["f_score"], higher_is_better=True)
            p_fc3 = calc_percentile_rank(comb_candidates["z_score_dp"], higher_is_better=True)
            s_fin = (p_fc1 + p_fc2 + p_fc3) / 3.0

            comb_candidates["final_score"] = 0.5 * s_mkt + 0.5 * s_fin
            if prev_split_comb != row["split"]:
                prev_held_comb = set()
                prev_split_comb = row["split"]
            ranked_comb = comb_candidates.sort_values(
                by=["final_score", "liquidity_21", "ticker"], ascending=[False, False, True]
            ).reset_index(drop=True)
            k_sel = max(1, math.ceil(CONFIG_M3["top_share"] * len(ranked_comb)))
            k_hold = max(k_sel, math.ceil(CONFIG_M3["hysteresis_hold_share"] * len(ranked_comb)))
            top_hold_set = set(ranked_comb.head(k_hold)["ticker"])
            kept_tickers = [t for t in ranked_comb["ticker"] if t in prev_held_comb and t in top_hold_set]
            if len(kept_tickers) >= k_sel:
                sel_tickers = kept_tickers[:k_sel]
            else:
                needed = k_sel - len(kept_tickers)
                new_adds = [t for t in ranked_comb["ticker"] if t not in kept_tickers][:needed]
                sel_tickers = kept_tickers + new_adds
            prev_held_comb = set(sel_tickers)
            target_portfolios["combined"][d_date] = {t: 1.0 / len(sel_tickers) for t in sel_tickers}
        else:
            prev_held_comb = set()
            target_portfolios["combined"][d_date] = {}

        if len(m_liquid) >= CONFIG_M3["n_min"]:
            k_sel = max(1, math.ceil(CONFIG_M3["top_share"] * len(m_liquid)))
            selected = m_liquid.sort_values(by=["mom_126", "liquidity_21"], ascending=[False, False]).head(k_sel)
            target_portfolios["momentum_only"][d_date] = {t: 1.0 / k_sel for t in selected["ticker"]}
        else:
            target_portfolios["momentum_only"][d_date] = {}

        if len(m_liquid) >= CONFIG_M3["n_min"]:
            k_sel = len(m_liquid)
            target_portfolios["equal_weight"][d_date] = {t: 1.0 / k_sel for t in m_liquid["ticker"]}
        else:
            target_portfolios["equal_weight"][d_date] = {}

    df_timeline_train = df_timeline[df_timeline["split"] == "TRAIN"].reset_index(drop=True)
    df_timeline_test = df_timeline[df_timeline["split"] == "TEST"].reset_index(drop=True)

    test_seg_label = f"Test (2024–{max_test_year})"
    backtest_train = run_backtest_segment(
        df_timeline_train, target_portfolios, price_lookup, volume_lookup, df_vnindex, segment_name="TRAIN (2016–2023)"
    )
    backtest_test = run_backtest_segment(
        df_timeline_test, target_portfolios, price_lookup, volume_lookup, df_vnindex, segment_name=f"TEST (2024–{max_test_year})"
    )

    all_strategies = list(target_portfolios.keys()) + ["vnindex"]
    df_nav_train, df_metrics_train = build_nav_and_metrics(backtest_train, "Train (2016–2023)", all_strategies)
    df_nav_test, df_metrics_test = build_nav_and_metrics(backtest_test, test_seg_label, all_strategies)
    df_metrics = pd.concat([df_metrics_train, df_metrics_test], ignore_index=True)

    df_metrics.to_csv(out_m3_dir / "m3_performance_metrics_train_test.csv", index=False, encoding="utf-8-sig")
    df_metrics.to_parquet(out_m3_dir / "m3_performance_metrics_train_test.parquet", index=False)

    df_nav_train.to_csv(out_m3_dir / "nav_train_2016_2023.csv", index=False, encoding="utf-8-sig")
    df_nav_train.to_parquet(out_m3_dir / "nav_train_2016_2023.parquet", index=False)

    df_nav_test.to_csv(out_m3_dir / "nav_test_2024_2025.csv", index=False, encoding="utf-8-sig")
    df_nav_test.to_parquet(out_m3_dir / "nav_test_2024_2025.parquet", index=False)

    with open(out_m3_dir / "target_portfolios_m3.json", "w", encoding="utf-8") as f:
        json.dump(target_portfolios, f, indent=2, ensure_ascii=False)

    manifest = {
        "project": "DELTA",
        "milestone": "M3",
        "status": "COMPLETED",
        "segment_isolation": f"STRICT (Independent Train 2016-2023 & Test 2024-{max_test_year})",
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "config": CONFIG_M3,
        "train_periods": len(df_nav_train),
        "test_periods": len(df_nav_test),
        "summary_train": df_metrics_train.to_dict(orient="records"),
        "summary_test": df_metrics_test.to_dict(orient="records"),
    }
    with open(out_m3_dir / "manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    if args.save_plots:
        save_visualizations(out_m3_dir, df_nav_train, df_nav_test, all_strategies, test_seg_label)

    print(f"[M3] Completed Train ({len(df_nav_train)} periods) & Test ({len(df_nav_test)} periods) -> {out_m3_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
