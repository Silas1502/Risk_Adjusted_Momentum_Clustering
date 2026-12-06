"""Seed DStock M1-M2-M3 (2016-2025) canonical artifacts into Supabase PostgreSQL.

Reads locked artifacts from ``data/`` and upserts into the 6 serving tables:
  1. run_manifests
  2. market_snapshots
  3. financial_snapshots
  4. m3_performance_metrics
  5. m3_nav_series
  6. m3_target_portfolios

Usage:
  python web/database/seed_data.py --dry-run
  python web/database/seed_data.py
  python web/database/seed_data.py --tables run_manifests m3_performance_metrics
"""

from __future__ import annotations

import argparse
from bisect import bisect_right
import json
import math
import os
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from dotenv import load_dotenv
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis


ROOT_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT_DIR / "data"

MARKET_LABELS_PATH = DATA_DIR / "clustering" / "market" / "market_clustering_labels_2016_2025.parquet"
MARKET_MANIFEST_PATH = DATA_DIR / "clustering" / "market" / "manifest.json"
CANDIDATE_UNIVERSE_PATH = DATA_DIR / "clustering" / "market" / "candidate_universe.parquet"
SECURITIES_PATH = DATA_DIR / "clustering" / "market" / "canonical" / "securities.jsonl"
CALENDAR_PATH = DATA_DIR / "clustering" / "market" / "canonical" / "trading_calendar.jsonl"

FINANCIAL_LABELS_PATH = DATA_DIR / "clustering" / "financial" / "financial_clustering_labels_2016_2025.parquet"

M3_DIR = DATA_DIR / "experiments" / "m3" / "canonical_run_2016_2025"
M3_MANIFEST_PATH = M3_DIR / "manifest.json"
M3_METRICS_CSV_PATH = M3_DIR / "m3_performance_metrics_train_test.csv"
M3_NAV_TRAIN_PATH = M3_DIR / "nav_train_2016_2023.parquet"
M3_NAV_TEST_PATH = M3_DIR / "nav_test_2024_2025.parquet"
M3_TARGETS_JSON_PATH = M3_DIR / "target_portfolios_m3.json"

MARKET_RAW_COLS = [
    "mom_21",
    "mom_63",
    "mom_126",
    "mom_252",
    "vol_63",
    "downside_vol_63",
    "mdd_126",
    "beta_126",
    "liquidity_21",
]
MARKET_T1_COLS = [f"{col}_t1" for col in MARKET_RAW_COLS]

FINANCIAL_19_COLS = [
    "shares",
    "bvps",
    "market_cap",
    "eps_ttm",
    "pe_ttm",
    "pb",
    "roe_ttm",
    "roa_ttm",
    "gross_margin",
    "net_margin",
    "revenue_growth",
    "profit_growth",
    "debt_to_equity",
    "current_ratio",
    "asset_turnover",
    "cfo_to_ni",
    "f_score",
    "m_score",
    "z_score_dp",
]
FINANCIAL_T1_COLS = [
    "roe_ttm_t1",
    "roa_ttm_t1",
    "gross_margin_t1",
    "net_margin_t1",
    "revenue_growth_t1",
    "profit_growth_t1",
    "debt_to_equity_t1",
    "current_ratio_t1",
    "asset_turnover_t1",
]


def _clean_float(val: Any) -> float | None:
    """Convert numeric value to finite float, returning None for missing/NaN/Inf."""
    if val is None:
        return None
    try:
        if pd.isna(val):
            return None
        f = float(val)
        return f if math.isfinite(f) else None
    except (TypeError, ValueError):
        return None


def _clean_int(val: Any) -> int | None:
    """Convert value to int, returning None if missing."""
    if val is None:
        return None
    try:
        if pd.isna(val):
            return None
        return int(val)
    except (TypeError, ValueError):
        return None


def _clean_str(val: Any) -> str | None:
    """Convert value to stripped string, returning None if empty or NaN-like."""
    if val is None:
        return None
    try:
        if pd.isna(val):
            return None
    except (TypeError, ValueError):
        pass
    s = str(val).strip()
    if not s or s.lower() in {"nan", "none", "nat"}:
        return None
    return s


def _parse_quarter(val: Any) -> int:
    """Parse 'Q1'..'Q4' or 1..4 into integer quarter 1..4."""
    s = _clean_str(val)
    if s is None:
        raise ValueError(f"Missing quarter value: {val!r}")
    s_upper = s.upper()
    if s_upper.startswith("Q"):
        s_upper = s_upper[1:]
    q = int(s_upper)
    if q < 1 or q > 4:
        raise ValueError(f"Invalid quarter value: {val!r}")
    return q


def _extract_exchange_from_security_id(security_id: Any) -> str | None:
    """Extract exchange from 'KBS:EXCHANGE:TICKER' format."""
    s = _clean_str(security_id)
    if s and ":" in s:
        parts = s.split(":")
        if len(parts) >= 2 and parts[1]:
            return parts[1]
    return None


def build_exchange_lookup() -> tuple[dict[str, str], dict[str, Any]]:
    """Build ticker -> exchange lookup and universe summary counts."""
    exchange_map: dict[str, str] = {}
    if SECURITIES_PATH.exists():
        with open(SECURITIES_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                rec = json.loads(line)
                t = _clean_str(rec.get("ticker"))
                ex = _clean_str(rec.get("exchange"))
                if t and ex:
                    exchange_map[t] = ex

    universe_counts: dict[str, int] = {}
    if CANDIDATE_UNIVERSE_PATH.exists():
        df_cu = pd.read_parquet(CANDIDATE_UNIVERSE_PATH)
        for _, row in df_cu.iterrows():
            t = _clean_str(row.get("ticker"))
            ex = _clean_str(row.get("exchange"))
            if t and ex:
                exchange_map.setdefault(t, ex)
        vc = df_cu["exchange"].value_counts().to_dict()
        universe_counts = {str(k): int(v) for k, v in vc.items()}
        universe_counts["total"] = int(len(df_cu))

    return exchange_map, universe_counts


def compute_pca_2d(
    df: pd.DataFrame,
    t1_cols: list[str],
    valid_mask: pd.Series,
    train_mask: pd.Series,
) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    """Fit PCA(n_components=2, random_state=42) on valid TRAIN rows and transform all valid rows."""
    fit_mask = valid_mask & train_mask
    n_fit = int(fit_mask.sum())
    n_valid = int(valid_mask.sum())
    if n_fit < 2:
        raise ValueError(f"Insufficient valid TRAIN rows for PCA: {n_fit}")

    pca = PCA(n_components=2, random_state=42)
    pca.fit(df.loc[fit_mask, t1_cols].to_numpy(dtype=float))
    coords = pca.transform(df.loc[valid_mask, t1_cols].to_numpy(dtype=float))

    pca_x = np.full(len(df), np.nan, dtype=float)
    pca_y = np.full(len(df), np.nan, dtype=float)
    valid_idx = np.flatnonzero(valid_mask.to_numpy(dtype=bool))
    pca_x[valid_idx] = coords[:, 0]
    pca_y[valid_idx] = coords[:, 1]

    base_names = [c.removesuffix("_t1") for c in t1_cols]
    loadings = {
        "PC1": {name: round(float(w), 6) for name, w in zip(base_names, pca.components_[0])},
        "PC2": {name: round(float(w), 6) for name, w in zip(base_names, pca.components_[1])},
    }
    var_ratio = [round(float(v), 6) for v in pca.explained_variance_ratio_]

    def _axis_label(pc_name: str, pc_idx: int) -> str:
        pairs = sorted(
            zip(base_names, pca.components_[pc_idx]),
            key=lambda x: abs(x[1]),
            reverse=True,
        )[:3]
        top_str = ", ".join(f"{name} ({w:+.2f})" for name, w in pairs)
        pct = pca.explained_variance_ratio_[pc_idx] * 100.0
        return f"{pc_name} ({pct:.1f}%): {top_str}"

    metadata = {
        "projection_method": "PCA_2D",
        "fit_scope": "TRAIN_VALID_POOLED",
        "n_fit_rows": n_fit,
        "n_projected_rows": n_valid,
        "features": base_names,
        "explained_variance_ratio": var_ratio,
        "total_explained_variance": round(float(sum(pca.explained_variance_ratio_)), 6),
        "loadings": loadings,
        "axis_labels": {
            "PC1": _axis_label("PC1", 0),
            "PC2": _axis_label("PC2", 1),
        },
    }
    return pca_x, pca_y, metadata


def compute_lda_2d(
    df: pd.DataFrame,
    t1_cols: list[str],
    label_col: str,
    valid_mask: pd.Series,
    train_mask: pd.Series,
) -> tuple[np.ndarray, np.ndarray, dict[str, Any]]:
    """Fit LDA(n_components=2) on valid TRAIN rows and transform all valid rows."""
    fit_mask = valid_mask & train_mask
    n_fit = int(fit_mask.sum())
    n_valid = int(valid_mask.sum())
    if n_fit < 3:
        raise ValueError(f"Insufficient valid TRAIN rows for LDA: {n_fit}")

    X_fit = df.loc[fit_mask, t1_cols].to_numpy(dtype=float)
    y_fit = df.loc[fit_mask, label_col].to_numpy(dtype=int)

    lda = LinearDiscriminantAnalysis(n_components=2)
    lda.fit(X_fit, y_fit)
    coords = lda.transform(df.loc[valid_mask, t1_cols].to_numpy(dtype=float))
    scalings = lda.scalings_[:, :2].copy()

    # Keep Leading cluster in upper-right quadrant (+LD1, +LD2) for intuitive reading
    if "cluster_name" in df.columns:
        valid_names = df.loc[valid_mask, "cluster_name"].astype(str)
        lead_in_valid = valid_names.str.contains("Leading", case=False, na=False).to_numpy()
        if lead_in_valid.any():
            for ax in (0, 1):
                if float(coords[lead_in_valid, ax].mean()) < 0:
                    coords[:, ax] *= -1.0
                    scalings[:, ax] *= -1.0

    lda_x = np.full(len(df), np.nan, dtype=float)
    lda_y = np.full(len(df), np.nan, dtype=float)
    valid_idx = np.flatnonzero(valid_mask.to_numpy(dtype=bool))
    lda_x[valid_idx] = coords[:, 0]
    lda_y[valid_idx] = coords[:, 1]

    base_names = [c.removesuffix("_t1") for c in t1_cols]
    loadings = {
        "PC1": {name: round(float(w), 6) for name, w in zip(base_names, scalings[:, 0])},
        "PC2": {name: round(float(w), 6) for name, w in zip(base_names, scalings[:, 1])},
    }
    var_ratio = [round(float(v), 6) for v in lda.explained_variance_ratio_]

    def _axis_label(ld_name: str, ax_idx: int) -> str:
        pairs = sorted(
            zip(base_names, scalings[:, ax_idx]),
            key=lambda x: abs(x[1]),
            reverse=True,
        )[:3]
        top_str = ", ".join(f"{name} ({w:+.2f})" for name, w in pairs)
        pct = lda.explained_variance_ratio_[ax_idx] * 100.0
        return f"{ld_name} ({pct:.1f}%): {top_str}"

    metadata = {
        "projection_method": "LDA_2D",
        "fit_scope": "TRAIN_VALID_POOLED",
        "n_fit_rows": n_fit,
        "n_projected_rows": n_valid,
        "features": base_names,
        "explained_variance_ratio": var_ratio,
        "total_explained_variance": round(float(sum(lda.explained_variance_ratio_)), 6),
        "loadings": loadings,
        "axis_labels": {
            "PC1": _axis_label("LD1", 0),
            "PC2": _axis_label("LD2", 1),
        },
    }
    return lda_x, lda_y, metadata


def prepare_market_rows(
    df_mkt: pd.DataFrame,
    exchange_map: dict[str, str],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Prepare market_snapshots rows and LDA 2D projection metadata."""
    valid_mask = (df_mkt["liquidity_status"] == "LIQUID") & df_mkt[MARKET_T1_COLS].notna().all(axis=1)
    train_mask = df_mkt["split"] == "TRAIN"
    pca_x, pca_y, lda_meta = compute_lda_2d(df_mkt, MARKET_T1_COLS, "cluster", valid_mask, train_mask)

    rows: list[dict[str, Any]] = []
    tickers = df_mkt["ticker"].tolist()
    sec_ids = df_mkt["security_id"].tolist()
    as_of_dates = df_mkt["as_of_date"].tolist()
    splits = df_mkt["split"].tolist()
    clusters = df_mkt["cluster"].tolist()
    cluster_names = df_mkt["cluster_name"].tolist()
    liq_statuses = df_mkt["liquidity_status"].tolist()
    raw_arrays = {col: df_mkt[col].tolist() for col in MARKET_RAW_COLS}

    for i in range(len(df_mkt)):
        ticker = str(tickers[i]).strip()
        is_liquid = liq_statuses[i] == "LIQUID"
        ex = _extract_exchange_from_security_id(sec_ids[i]) or exchange_map.get(ticker)
        row: dict[str, Any] = {
            "ticker": ticker,
            "exchange": ex,
            "as_of_date": str(as_of_dates[i]),
            "split": str(splits[i]),
            "cluster_id": _clean_int(clusters[i]),
            "cluster_label": _clean_str(cluster_names[i]),
            "is_liquid": bool(is_liquid),
            "pca_x": _clean_float(pca_x[i]) if is_liquid else None,
            "pca_y": _clean_float(pca_y[i]) if is_liquid else None,
        }
        for col in MARKET_RAW_COLS:
            row[col] = _clean_float(raw_arrays[col][i])
        rows.append(row)

    return rows, lda_meta


def prepare_financial_rows(
    df_fin: pd.DataFrame,
    exchange_map: dict[str, str],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Prepare financial_snapshots rows (all 19 indicators) and PCA metadata."""
    valid_mask = (df_fin["cluster"] != -1) & df_fin[FINANCIAL_T1_COLS].notna().all(axis=1)
    train_mask = df_fin["split"] == "TRAIN"
    pca_x, pca_y, pca_meta = compute_pca_2d(df_fin, FINANCIAL_T1_COLS, valid_mask, train_mask)

    rows: list[dict[str, Any]] = []
    tickers = df_fin["ticker"].tolist()
    quarter_ids = df_fin["quarter_id"].tolist()
    years = df_fin["year"].tolist()
    quarters = df_fin["quarter"].tolist()
    pub_dates = df_fin["publication_date"].tolist()
    splits = df_fin["split"].tolist()
    clusters = df_fin["cluster"].tolist()
    cluster_names = df_fin["cluster_name"].tolist()
    ind_arrays = {col: df_fin[col].tolist() for col in FINANCIAL_19_COLS}

    for i in range(len(df_fin)):
        ticker = str(tickers[i]).strip()
        cid = _clean_int(clusters[i])
        has_cluster = cid is not None and cid != -1
        row: dict[str, Any] = {
            "ticker": ticker,
            "exchange": exchange_map.get(ticker),
            "quarter_key": str(quarter_ids[i]).strip(),
            "year": int(years[i]),
            "quarter": _parse_quarter(quarters[i]),
            "usable_from_date": _clean_str(pub_dates[i]),
            "split": str(splits[i]),
            "cluster_id": cid,
            "cluster_label": _clean_str(cluster_names[i]),
            "pca_x": _clean_float(pca_x[i]) if has_cluster else None,
            "pca_y": _clean_float(pca_y[i]) if has_cluster else None,
        }
        for col in FINANCIAL_19_COLS:
            row[col] = _clean_float(ind_arrays[col][i])
        rows.append(row)

    return rows, pca_meta


def prepare_metrics_rows() -> list[dict[str, Any]]:
    """Prepare m3_performance_metrics rows (strictly without Sharpe Ratio)."""
    df = pd.read_csv(M3_METRICS_CSV_PATH)
    rows: list[dict[str, Any]] = []
    for _, r in df.iterrows():
        rows.append(
            {
                "segment": str(r["Phân kỳ"]).strip(),
                "strategy": str(r["Chiến lược"]).strip(),
                "n_periods": int(r["Số kỳ"]),
                "total_return_pct": _clean_float(r["Tổng LN (%)"]),
                "cagr_pct": _clean_float(r["CAGR (%)"]),
                "volatility_pct": _clean_float(r["Độ biến động (%)"]),
                "max_drawdown_pct": _clean_float(r["Max Drawdown (%)"]),
                "calmar_ratio": _clean_float(r["Calmar Ratio"]),
                "positive_month_pct": _clean_float(r["Tỷ lệ tháng dương (%)"]),
                "avg_num_stocks": _clean_float(r["Số CP TB"]),
            }
        )
    return rows


def prepare_nav_rows() -> list[dict[str, Any]]:
    """Unpivot nav_train and nav_test into long format and compute drawdown_pct."""
    strategies = ["combined", "momentum_only", "equal_weight", "vnindex"]
    rows: list[dict[str, Any]] = []

    for path in (M3_NAV_TRAIN_PATH, M3_NAV_TEST_PATH):
        df = pd.read_parquet(path).sort_values("trade_date").reset_index(drop=True)
        for strat in strategies:
            nav_vals = df[strat].to_numpy(dtype=float)
            peaks = np.maximum.accumulate(nav_vals)
            drawdowns_pct = (nav_vals / peaks - 1.0) * 100.0
            strat_upper = strat.upper()
            for idx, r in df.iterrows():
                rows.append(
                    {
                        "segment": str(r["segment"]).strip(),
                        "date": str(r["trade_date"]).strip(),
                        "strategy": strat_upper,
                        "nav": float(nav_vals[idx]),
                        "drawdown_pct": round(float(drawdowns_pct[idx]), 6),
                    }
                )
    return rows


def _calc_percentile_rank(series: pd.Series, higher_is_better: bool = True) -> pd.Series:
    """Replicate Step 5 percentile rank in [0, 1] from M3_backtest_2016_2025.ipynb."""
    valid = series.dropna()
    if len(valid) <= 1:
        return pd.Series(0.5, index=series.index)
    ranks = valid.rank(pct=True, ascending=higher_is_better)
    res = pd.Series(0.5, index=series.index)
    res.loc[ranks.index] = ranks
    return res


def prepare_target_portfolio_rows(
    df_mkt: pd.DataFrame,
    df_fin: pd.DataFrame,
    m3_config: dict[str, Any],
) -> list[dict[str, Any]]:
    """Replicate M3 Step 5 candidate ranking & verify 100% match with target_portfolios_m3.json."""
    with open(CALENDAR_PATH, "r", encoding="utf-8") as f:
        trading_calendar = sorted(
            rec["trade_date"]
            for line in f
            if line.strip()
            for rec in [json.loads(line)]
            if rec.get("is_open")
        )

    with open(M3_TARGETS_JSON_PATH, "r", encoding="utf-8") as f:
        expected_targets = json.load(f)["combined"]

    decision_dates = sorted(df_mkt["as_of_date"].unique())
    timeline: list[dict[str, Any]] = []
    for d in decision_dates:
        idx = bisect_right(trading_calendar, d)
        if idx < len(trading_calendar):
            year = int(d[:4])
            timeline.append(
                {
                    "decision_date": d,
                    "year": year,
                    "split": "TRAIN" if year <= 2023 else "TEST",
                }
            )

    df_fin_pit = df_fin.copy()
    df_fin_pit["pub_date_str"] = df_fin_pit["publication_date"].astype(str)
    df_fin_pit = df_fin_pit.drop(columns=["ticker"], errors="ignore")

    n_min = int(m3_config.get("n_min", 10))
    top_share = float(m3_config.get("top_share", 0.3))
    hold_share = float(m3_config.get("hysteresis_hold_share", 0.5))

    prev_held_comb: set[str] = set()
    prev_split: str | None = None
    rows: list[dict[str, Any]] = []

    for item in timeline:
        d_date = item["decision_date"]
        d_year = item["year"]
        split = item["split"]

        m_snap = df_mkt[df_mkt["as_of_date"] == d_date]
        m_liquid = m_snap[m_snap["liquidity_status"] == "LIQUID"]
        m_leading = m_liquid[m_liquid["is_leading"] == 1]

        f_pub = df_fin_pit[df_fin_pit["pub_date_str"] < d_date]
        if len(f_pub) > 0:
            f_latest = f_pub.sort_values(by=["year", "quarter"]).groupby("symbol").last().reset_index()
            f_fresh = f_latest[f_latest["year"] >= d_year - 2]
            f_leading = f_fresh[f_fresh["is_leading"] == 1]
        else:
            f_leading = pd.DataFrame(columns=df_fin_pit.columns)

        comb = pd.merge(m_leading, f_leading, left_on="ticker", right_on="symbol", suffixes=("_mkt", "_fin"))
        if len(comb) >= n_min:
            p_mc1 = _calc_percentile_rank(comb["mom_126"], higher_is_better=True)
            p_mc2 = _calc_percentile_rank(comb["downside_vol_63"], higher_is_better=False)
            p_mc3 = _calc_percentile_rank(comb["liquidity_21"], higher_is_better=True)
            s_mkt = (p_mc1 + p_mc2 + p_mc3) / 3.0

            p_fc1 = _calc_percentile_rank(comb["roe_ttm"], higher_is_better=True)
            p_fc2 = _calc_percentile_rank(comb["f_score"], higher_is_better=True)
            p_fc3 = _calc_percentile_rank(comb["z_score_dp"], higher_is_better=True)
            s_fin = (p_fc1 + p_fc2 + p_fc3) / 3.0

            comb = comb.copy()
            comb["final_score"] = 0.5 * s_mkt + 0.5 * s_fin

            if prev_split != split:
                prev_held_comb = set()
                prev_split = split

            ranked = comb.sort_values(
                by=["final_score", "liquidity_21", "ticker"],
                ascending=[False, False, True],
            ).reset_index(drop=True)

            k_sel = max(1, math.ceil(top_share * len(ranked)))
            k_hold = max(k_sel, math.ceil(hold_share * len(ranked)))
            top_hold_set = set(ranked.head(k_hold)["ticker"])
            kept_tickers = [t for t in ranked["ticker"] if t in prev_held_comb and t in top_hold_set]
            if len(kept_tickers) >= k_sel:
                sel_tickers = kept_tickers[:k_sel]
            else:
                needed = k_sel - len(kept_tickers)
                new_adds = [t for t in ranked["ticker"] if t not in kept_tickers][:needed]
                sel_tickers = kept_tickers + new_adds

            sel_set = set(sel_tickers)
            kept_set = set(kept_tickers) & sel_set
            recomputed_weights = {t: 1.0 / len(sel_tickers) for t in sel_tickers}

            # Verify 100% exact match with locked target_portfolios_m3.json["combined"]
            expected_day = expected_targets.get(d_date, {})
            assert set(recomputed_weights.keys()) == set(expected_day.keys()), (
                f"Ticker mismatch on {d_date}: "
                f"recomputed={sorted(recomputed_weights.keys())} vs expected={sorted(expected_day.keys())}"
            )
            for t, w in recomputed_weights.items():
                assert math.isclose(w, expected_day[t], rel_tol=1e-9, abs_tol=1e-12), (
                    f"Weight mismatch on {d_date} for {t}: {w} vs {expected_day[t]}"
                )

            prev_held_comb = sel_set

            for rank_idx, r in ranked.iterrows():
                t = str(r["ticker"]).strip()
                in_target = t in sel_set
                if in_target:
                    status = "KEPT" if t in kept_set else "NEW_BUY"
                else:
                    status = "NOT_SELECTED"
                rows.append(
                    {
                        "decision_date": d_date,
                        "segment": split,
                        "ticker": t,
                        "rank": int(rank_idx + 1),
                        "is_top_30": bool(in_target),
                        "combined_score": _clean_float(r["final_score"]),
                        "mc1_mom_126": _clean_float(r["mom_126"]),
                        "mc2_downside_vol_63": _clean_float(r["downside_vol_63"]),
                        "mc3_liquidity_21": _clean_float(r["liquidity_21"]),
                        "fc1_roe": _clean_float(r["roe_ttm"]),
                        "fc2_f_score": _clean_float(r["f_score"]),
                        "fc3_z_score": _clean_float(r["z_score_dp"]),
                        "target_weight": float(recomputed_weights[t]) if in_target else 0.0,
                        "status_flag": status,
                    }
                )
        else:
            prev_held_comb = set()
            expected_day = expected_targets.get(d_date, {})
            assert expected_day == {}, f"Expected empty cash portfolio on {d_date}, got {expected_day}"

    return rows


def prepare_run_manifest_row(
    m3_manifest: dict[str, Any],
    market_manifest: dict[str, Any],
    universe_counts: dict[str, int],
    pca_market_meta: dict[str, Any],
    pca_financial_meta: dict[str, Any],
) -> list[dict[str, Any]]:
    """Build run_manifests row combining M3, Market M2, Universe, and PCA metadata."""
    run_version = str(m3_manifest["config"]["version"])
    combined_config = {
        "m3_manifest": m3_manifest,
        "market_manifest": {
            "artifact_id": market_manifest.get("artifact_id"),
            "data_version": market_manifest.get("data_version"),
            "execution_version": market_manifest.get("execution_version"),
            "comparison_snapshot": market_manifest.get("comparison_snapshot"),
            "combined_candidate_count": market_manifest.get("combined_candidate_count"),
        },
        "universe_summary": universe_counts,
        "pca_metadata": {
            "market": pca_market_meta,
            "financial": pca_financial_meta,
        },
    }
    return [
        {
            "run_version": run_version,
            "config_json": combined_config,
        }
    ]


def upsert_in_batches(
    supabase_client: Any,
    table_name: str,
    rows: list[dict[str, Any]],
    on_conflict: str,
    batch_size: int,
) -> None:
    """Upsert rows into Supabase in chunks to stay within payload limits."""
    total = len(rows)
    if total == 0:
        print(f"  [{table_name}] 0 rows — skipped.")
        return
    for start in range(0, total, batch_size):
        chunk = rows[start : start + batch_size]
        supabase_client.table(table_name).upsert(chunk, on_conflict=on_conflict).execute()
        done = min(start + batch_size, total)
        if done == total or (start // batch_size) % 20 == 0:
            print(f"  [{table_name}] upserted {done:,}/{total:,} rows")


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed DStock canonical data into Supabase.")
    parser.add_argument("--dry-run", action="store_true", help="Validate & prepare data without writing to Supabase.")
    parser.add_argument("--batch-size", type=int, default=1000, help="Upsert batch size (default: 1000).")
    parser.add_argument(
        "--tables",
        nargs="+",
        default=[
            "run_manifests",
            "market_snapshots",
            "financial_snapshots",
            "m3_performance_metrics",
            "m3_nav_series",
            "m3_target_portfolios",
        ],
        help="Subset of tables to seed.",
    )
    args = parser.parse_args()
    selected_tables = set(args.tables)

    print("1. Loading locked artifacts...")
    with open(M3_MANIFEST_PATH, "r", encoding="utf-8") as f:
        m3_manifest = json.load(f)
    with open(MARKET_MANIFEST_PATH, "r", encoding="utf-8") as f:
        market_manifest = json.load(f)

    exchange_map, universe_counts = build_exchange_lookup()
    df_mkt = pd.read_parquet(MARKET_LABELS_PATH)
    df_fin = pd.read_parquet(FINANCIAL_LABELS_PATH)

    print("2. Preparing rows & computing pooled TRAIN PCA 2D...")
    market_rows, pca_market_meta = prepare_market_rows(df_mkt, exchange_map)
    financial_rows, pca_financial_meta = prepare_financial_rows(df_fin, exchange_map)
    metrics_rows = prepare_metrics_rows()
    nav_rows = prepare_nav_rows()
    target_rows = prepare_target_portfolio_rows(df_mkt, df_fin, m3_manifest["config"])
    manifest_rows = prepare_run_manifest_row(
        m3_manifest,
        market_manifest,
        universe_counts,
        pca_market_meta,
        pca_financial_meta,
    )

    print(f"  - run_manifests:          {len(manifest_rows):,} rows")
    print(f"  - market_snapshots:       {len(market_rows):,} rows (PCA var={pca_market_meta['total_explained_variance']:.2%})")
    print(f"  - financial_snapshots:    {len(financial_rows):,} rows (PCA var={pca_financial_meta['total_explained_variance']:.2%})")
    print(f"  - m3_performance_metrics: {len(metrics_rows):,} rows")
    print(f"  - m3_nav_series:          {len(nav_rows):,} rows")
    print(f"  - m3_target_portfolios:   {len(target_rows):,} rows (100% matched target_portfolios_m3.json)")

    if args.dry_run:
        print("\n[DRY-RUN] Validation succeeded. No data was written to Supabase.")
        return

    load_dotenv(ROOT_DIR / ".env")
    raw_url = os.environ.get("SUPABASE_URL", "").strip()
    service_key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
    if not raw_url or not service_key:
        raise RuntimeError("Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY in environment/.env")

    parsed_url = urlparse(raw_url)
    supabase_url = f"{parsed_url.scheme}://{parsed_url.netloc}"

    from supabase import create_client

    client = create_client(supabase_url, service_key)

    table_plan: list[tuple[str, list[dict[str, Any]], str]] = [
        ("run_manifests", manifest_rows, "run_version"),
        ("market_snapshots", market_rows, "ticker,as_of_date"),
        ("financial_snapshots", financial_rows, "ticker,quarter_key"),
        ("m3_performance_metrics", metrics_rows, "segment,strategy"),
        ("m3_nav_series", nav_rows, "segment,date,strategy"),
        ("m3_target_portfolios", target_rows, "decision_date,ticker"),
    ]

    print("\n3. Upserting into Supabase...")
    for table_name, rows, conflict_cols in table_plan:
        if table_name in selected_tables:
            upsert_in_batches(client, table_name, rows, conflict_cols, args.batch_size)

    print("\n[DONE] Seeding completed successfully.")


if __name__ == "__main__":
    main()
