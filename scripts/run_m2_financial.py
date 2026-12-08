"""M2 Financial Clustering (B-PIT) runner (extracted from notebooks/M2_financial_clustering_2016_2025.ipynb).

Runs per-quarter T1 Winsorize + Z-score, optional 28-config Train benchmark & Test
evaluation, and exports financial clustering labels + K-Means (k=2) representative model.

Usage:
  python scripts/run_m2_financial.py
  python scripts/run_m2_financial.py --skip-benchmark
"""

from __future__ import annotations

import argparse
import time
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, davies_bouldin_score, silhouette_score
from sklearn.mixture import GaussianMixture

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent.parent
SEED = 42
FEATURES_9 = [
    "roe_ttm",
    "roa_ttm",
    "gross_margin",
    "net_margin",
    "revenue_growth",
    "profit_growth",
    "debt_to_equity",
    "current_ratio",
    "asset_turnover",
]
T1_COLS = [f"{col}_t1" for col in FEATURES_9]
CHOSEN_MODEL = "K-Means"
CHOSEN_K = 2
TRAIN_CUTOFF_YEAR = 2023


def fit_apply_t1_quarter(df_quarter: pd.DataFrame, features: list[str] = FEATURES_9) -> pd.DataFrame:
    """Apply per-quarter Winsorize (1%-99%) and Z-score."""
    df_out = df_quarter.copy()
    for c in features:
        df_out[f"{c}_t1"] = np.nan

    for col in features:
        vals = df_out[col].copy()
        clean_vals = vals.dropna()
        if len(clean_vals) < 20:
            continue
        p1, p99 = np.percentile(clean_vals, [1, 99])
        vals_clipped = np.clip(vals, p1, p99)
        mu = vals_clipped.mean()
        sigma = vals_clipped.std()
        if sigma < 1e-6 or np.isnan(sigma):
            sigma = 1.0
        df_out[f"{col}_t1"] = (vals_clipped - mu) / sigma

    return df_out


def fit_bench_model(algo_name: str, k_val: int, X_mat: np.ndarray, seed: int = SEED) -> np.ndarray:
    """Fit and predict one clustering configuration for M2 benchmarking."""
    if algo_name == "kmeans":
        return KMeans(n_clusters=k_val, n_init=10, random_state=seed).fit_predict(X_mat)
    if algo_name == "ward":
        return AgglomerativeClustering(n_clusters=k_val, metric="euclidean", linkage="ward").fit_predict(X_mat)
    if algo_name == "gmm":
        return GaussianMixture(n_components=k_val, covariance_type="full", n_init=3, random_state=seed).fit_predict(X_mat)
    if algo_name == "pca_kmeans":
        n_comp = min(X_mat.shape[1], max(2, int(X_mat.shape[1] * 0.6)))
        X_pca = PCA(n_components=n_comp, random_state=seed).fit_transform(X_mat)
        return KMeans(n_clusters=k_val, n_init=10, random_state=seed).fit_predict(X_pca)
    raise ValueError(f"Unsupported algorithm: {algo_name}")


def run_benchmark(df_fin: pd.DataFrame, quarter_ids: list[str], out_fin_dir: Path) -> None:
    """Run 28-config Train benchmark and Out-of-Sample Test evaluation."""
    train_quarters = [q for q in quarter_ids if int(q[:4]) <= TRAIN_CUTOFF_YEAR]
    test_quarters = [q for q in quarter_ids if int(q[:4]) > TRAIN_CUTOFF_YEAR]

    preprocessed_train_fin = {}
    for q_id in train_quarters:
        df_q = df_fin[df_fin["quarter_id"] == q_id].copy()
        df_t1 = fit_apply_t1_quarter(df_q)
        complete_mask = df_t1[T1_COLS].notnull().all(axis=1)
        if complete_mask.sum() >= 20:
            preprocessed_train_fin[q_id] = (
                df_t1.loc[complete_mask, T1_COLS].values,
                df_t1.loc[complete_mask, "ticker"].values,
            )

    print(f"[M2 Financial] Benchmarking 28 configs on {len(preprocessed_train_fin)} Train quarters...")
    t0 = time.time()
    lb_records = []
    for algo in ["kmeans", "ward", "gmm", "pca_kmeans"]:
        for k in range(2, 9):
            sil_list, db_list, min_sz_list, ari_list = [], [], [], []
            prev_map = {}
            for _q_id, (X_mat, tickers) in preprocessed_train_fin.items():
                try:
                    lbls = fit_bench_model(algo, k, X_mat)
                    if len(set(lbls)) == k:
                        sil_list.append(silhouette_score(X_mat, lbls))
                        db_list.append(davies_bouldin_score(X_mat, lbls))
                        min_sz_list.append(np.bincount(lbls, minlength=k).min() / len(lbls))
                        cur_map = dict(zip(tickers, lbls))
                        if prev_map:
                            common = [t for t in tickers if t in prev_map]
                            if len(common) >= 30:
                                ari_list.append(
                                    adjusted_rand_score([prev_map[t] for t in common], [cur_map[t] for t in common])
                                )
                        prev_map = cur_map
                except Exception:
                    continue

            lb_records.append(
                {
                    "algorithm": algo,
                    "k": k,
                    "median_silhouette": round(float(np.median(sil_list)) if sil_list else -1.0, 4),
                    "median_davies_bouldin": round(float(np.median(db_list)) if db_list else 999.0, 4),
                    "mean_ari": round(float(np.mean(ari_list)) if ari_list else 0.0, 4),
                    "mean_min_cluster_ratio": round(float(np.mean(min_sz_list)) if min_sz_list else 0.0, 4),
                }
            )

    df_lb = pd.DataFrame(lb_records)
    sil_min, sil_max = df_lb["median_silhouette"].min(), df_lb["median_silhouette"].max()
    db_min, db_max = df_lb["median_davies_bouldin"].min(), df_lb["median_davies_bouldin"].max()
    df_lb["score_sil"] = ((df_lb["median_silhouette"] - sil_min) / (sil_max - sil_min + 1e-9) * 100).round(2)
    df_lb["score_db"] = ((db_max - df_lb["median_davies_bouldin"]) / (db_max - db_min + 1e-9) * 100).round(2)
    df_lb["cqs_score"] = (0.5 * df_lb["score_sil"] + 0.5 * df_lb["score_db"]).round(2)
    df_lb["is_viable"] = df_lb["mean_min_cluster_ratio"] >= 0.05
    df_lb["viability_status"] = df_lb["is_viable"].apply(lambda x: "[VIABLE]" if x else "[DEGENERATE]")
    df_lb = df_lb.sort_values(
        by=["is_viable", "cqs_score", "mean_min_cluster_ratio"], ascending=[False, False, False]
    ).reset_index(drop=True)
    df_lb["rank"] = range(1, len(df_lb) + 1)

    df_lb.to_parquet(out_fin_dir / "m2_financial_algorithm_benchmark_leaderboard.parquet", index=False)
    df_lb.to_csv(out_fin_dir / "m2_financial_algorithm_benchmark_leaderboard.csv", index=False)
    print(f"[M2 Financial] Benchmark done in {time.time() - t0:.2f}s.")

    if not test_quarters:
        return

    test_sil, test_db, test_min_sz, test_ari = [], [], [], []
    prev_test_map = {}
    for q_id in test_quarters:
        df_q = df_fin[df_fin["quarter_id"] == q_id].copy()
        df_t1 = fit_apply_t1_quarter(df_q)
        complete_mask = df_t1[T1_COLS].notnull().all(axis=1)
        if complete_mask.sum() >= 20:
            X_test = df_t1.loc[complete_mask, T1_COLS].values
            tickers_test = df_t1.loc[complete_mask, "ticker"].values
            lbls_test = fit_bench_model("kmeans", CHOSEN_K, X_test)
            if len(set(lbls_test)) == CHOSEN_K:
                test_sil.append(silhouette_score(X_test, lbls_test))
                test_db.append(davies_bouldin_score(X_test, lbls_test))
                test_min_sz.append(np.bincount(lbls_test, minlength=CHOSEN_K).min() / len(lbls_test))
                cur_map = dict(zip(tickers_test, lbls_test))
                if prev_test_map:
                    common = [t for t in tickers_test if t in prev_test_map]
                    if len(common) >= 30:
                        test_ari.append(
                            adjusted_rand_score([prev_test_map[t] for t in common], [cur_map[t] for t in common])
                        )
                prev_test_map = cur_map

    winner_train = df_lb[(df_lb["algorithm"] == "kmeans") & (df_lb["k"] == CHOSEN_K)].iloc[0]
    df_eval = pd.DataFrame(
        [
            {
                "Tập dữ liệu": "Tập Train (In-Sample 2016–2023)",
                "Thuật toán": f"KMEANS (k={CHOSEN_K})",
                "Số mốc đánh giá": f"{len(train_quarters)} kỳ quý",
                "Silhouette (Trung vị)": winner_train["median_silhouette"],
                "Davies-Bouldin (Trung vị)": winner_train["median_davies_bouldin"],
                "Min Cluster Ratio (TB)": f"{winner_train['mean_min_cluster_ratio'] * 100:.1f}%",
                "Temporal ARI (TB)": winner_train["mean_ari"],
                "Trạng thái Khả thi": winner_train["viability_status"],
            },
            {
                "Tập dữ liệu": "Tập Test (Holdout 2024+)",
                "Thuật toán": f"KMEANS (k={CHOSEN_K})",
                "Số mốc đánh giá": f"{len(test_quarters)} kỳ quý",
                "Silhouette (Trung vị)": round(float(np.median(test_sil)), 4) if test_sil else None,
                "Davies-Bouldin (Trung vị)": round(float(np.median(test_db)), 4) if test_db else None,
                "Min Cluster Ratio (TB)": f"{np.mean(test_min_sz) * 100:.1f}%" if test_min_sz else "N/A",
                "Temporal ARI (TB)": round(float(np.mean(test_ari)), 4) if test_ari else None,
                "Trạng thái Khả thi": "[VIABLE] Khả thi" if test_min_sz and np.mean(test_min_sz) >= 0.05 else "[DEGENERATE]",
            },
        ]
    )
    df_eval.to_parquet(out_fin_dir / "m2_financial_test_evaluation.parquet", index=False)
    df_eval.to_csv(out_fin_dir / "m2_financial_test_evaluation.csv", index=False)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run M2 Financial Clustering B-PIT (K-Means k=2).")
    parser.add_argument("--skip-benchmark", action="store_true", help="Skip 28-config Train benchmark.")
    parser.add_argument(
        "--recompute-all",
        action="store_true",
        help="Recompute all historical quarters instead of preserving existing labels.",
    )
    args = parser.parse_args()

    out_fin_dir = ROOT / "data" / "clustering" / "financial"
    out_fin_dir.mkdir(parents=True, exist_ok=True)
    fin_indicators_path = out_fin_dir / "quarterly_indicators_2016_2025.parquet"
    if not fin_indicators_path.exists():
        raise FileNotFoundError(f"Missing {fin_indicators_path}")

    df_fin = pd.read_parquet(fin_indicators_path)
    if "ticker" not in df_fin.columns and "symbol" in df_fin.columns:
        df_fin["ticker"] = df_fin["symbol"]
    if "quarter_id" not in df_fin.columns and "quarter" in df_fin.columns and "year" in df_fin.columns:
        q_str = df_fin["quarter"].astype(str)
        df_fin["quarter_id"] = np.where(
            q_str.str.startswith("Q"),
            df_fin["year"].astype(str) + "_" + q_str,
            df_fin["year"].astype(str) + "_Q" + q_str,
        )

    quarter_ids = sorted(q for q in df_fin["quarter_id"].astype(str).unique() if int(q[:4]) >= 2016)
    print(f"[M2 Financial] Loaded {len(df_fin):,} rows across {len(quarter_ids)} quarters ({quarter_ids[0]} -> {quarter_ids[-1]}).")

    if not args.skip_benchmark:
        run_benchmark(df_fin, quarter_ids, out_fin_dir)

    fin_labels_parquet = out_fin_dir / "financial_clustering_labels_2016_2025.parquet"
    fin_labels_csv = out_fin_dir / "financial_clustering_labels_2016_2025.csv"
    fin_model_path = out_fin_dir / "financial_kmeans_k2_model.joblib"

    df_existing: pd.DataFrame | None = None
    target_quarters = quarter_ids
    if not args.recompute_all and fin_labels_parquet.exists():
        df_existing = pd.read_parquet(fin_labels_parquet)
        existing_quarters = set(df_existing["quarter_id"].astype(str).unique())
        target_quarters = [q for q in quarter_ids if q not in existing_quarters]
        if not target_quarters:
            print(f"[M2 Financial] All {len(quarter_ids)} quarters already locked in {fin_labels_parquet}; skipping recompute.")
            return 0
        print(f"[M2 Financial] Incremental mode: preserving {len(existing_quarters)} existing quarters, processing {len(target_quarters)} new quarters.")

    name_map = {
        -1: "Không đủ dữ liệu",
        0: "Kém hiệu quả (Underperforming)",
        1: "Lành mạnh (Healthy)",
    }

    saved_model = joblib.load(fin_model_path) if (df_existing is not None and fin_model_path.exists()) else None
    fin_clustered_list = []
    for q_id in target_quarters:
        q_raw = df_fin[df_fin["quarter_id"] == q_id].copy()
        q_t1 = fit_apply_t1_quarter(q_raw)
        c_mask = q_t1[T1_COLS].notnull().all(axis=1)
        q_t1["cluster"] = -1
        if c_mask.sum() >= CHOSEN_K:
            X_mat = q_t1.loc[c_mask, T1_COLS].values
            if saved_model is not None:
                q_t1.loc[c_mask, "cluster"] = saved_model.predict(X_mat)
            else:
                km = KMeans(n_clusters=CHOSEN_K, random_state=SEED, n_init=10)
                lbls = km.fit_predict(X_mat)
                q_t1.loc[c_mask, "cluster"] = lbls
                c_means = q_t1[q_t1["cluster"] != -1].groupby("cluster")["roe_ttm"].mean().sort_values()
                rank_map = {old: new for new, old in enumerate(c_means.index)}
                q_t1["cluster"] = q_t1["cluster"].map(lambda x: rank_map.get(x, -1))
        q_t1["cluster_name"] = q_t1["cluster"].map(name_map)
        q_t1["is_leading"] = (q_t1["cluster"] == 1).astype(int)
        fin_clustered_list.append(q_t1)

    if not fin_clustered_list:
        print("[M2 Financial] No new valid quarters to append.")
        return 0

    df_new = pd.concat(fin_clustered_list, ignore_index=True)
    if "year" in df_new.columns:
        fin_years = df_new["year"].astype(int)
    else:
        fin_years = df_new["quarter_id"].astype(str).str[:4].astype(int)
    df_new["split"] = np.where(fin_years <= TRAIN_CUTOFF_YEAR, "TRAIN", "TEST")

    df_fin_clustered = pd.concat([df_existing, df_new], ignore_index=True) if df_existing is not None else df_new

    df_fin_clustered.to_parquet(fin_labels_parquet, index=False)
    df_fin_clustered.to_csv(fin_labels_csv, index=False)

    if df_existing is None:
        train_mask = (df_fin_clustered["split"] == "TRAIN") & (df_fin_clustered["cluster"] != -1)
        clean_train_data = df_fin_clustered[train_mask][T1_COLS].dropna().values
        km_fin = KMeans(n_clusters=CHOSEN_K, random_state=SEED, n_init=10)
        km_fin.fit(clean_train_data)
        km_fin.feature_names_in_ = np.array(T1_COLS)
        km_fin.cluster_names_ = {0: "Kém hiệu quả (Underperforming)", 1: "Lành mạnh (Healthy)"}
        km_fin.train_period_ = "2016-2023"
        km_fin.test_period_ = f"2024-{quarter_ids[-1][:4]}"
        km_fin.n_train_samples_ = len(clean_train_data)
        joblib.dump(km_fin, fin_model_path)

    print(f"[M2 Financial] Exported {len(df_fin_clustered):,} rows -> {fin_labels_parquet}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
