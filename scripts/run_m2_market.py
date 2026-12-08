"""M2 Market Clustering runner (extracted from notebooks/M2_market_clustering_2016_2025.ipynb).

Runs T1 per-snapshot standardization, optional 28-config Train benchmark & Test
evaluation, Temporal ARI check, and exports market clustering labels + K-Means (k=3)
representative model.

Usage:
  python scripts/run_m2_market.py
  python scripts/run_m2_market.py --skip-benchmark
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
T1_COLS = [f"{col}_t1" for col in FEATURES_9]
CHOSEN_MODEL = "K-Means"
CHOSEN_K = 3
TRAIN_CUTOFF_YEAR = 2023


def transform_t1_snapshot(snap_df: pd.DataFrame, features: list[str] = FEATURES_9):
    """Apply per-snapshot Winsorize (1%-99%) and Z-score on LIQUID stocks."""
    df_out = snap_df.copy()
    liquid_mask = df_out["liquidity_status"] == "LIQUID"
    for col in features:
        df_out[f"{col}_t1"] = np.nan

    if liquid_mask.sum() < 20:
        return df_out, None

    t1_params = {}
    for col in features:
        vals = df_out.loc[liquid_mask, col].copy()
        if col == "liquidity_21":
            vals = np.log1p(np.maximum(vals, 0))

        clean_vals = vals.dropna()
        if len(clean_vals) < 20:
            return df_out, None
        p1, p99 = np.percentile(clean_vals, [1, 99])
        vals_clipped = np.clip(vals, p1, p99)
        mu = vals_clipped.mean()
        sigma = vals_clipped.std()
        if sigma < 1e-6 or np.isnan(sigma):
            sigma = 1.0
        df_out.loc[liquid_mask, f"{col}_t1"] = (vals_clipped - mu) / sigma
        t1_params[col] = {"p1": p1, "p99": p99, "mu": mu, "sigma": sigma}

    return df_out, t1_params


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


def run_benchmark(df_all: pd.DataFrame, snapshot_dates: list[str], out_mkt_dir: Path) -> None:
    """Run 28-config Train benchmark and Out-of-Sample Test evaluation."""
    train_snapshots = [d for d in snapshot_dates if int(d[:4]) <= TRAIN_CUTOFF_YEAR]
    test_snapshots = [d for d in snapshot_dates if int(d[:4]) > TRAIN_CUTOFF_YEAR]

    preprocessed_train = {}
    for s_date in train_snapshots[::2]:
        snap_raw = df_all[df_all["as_of_date"] == s_date].copy()
        snap_t1, t1_params = transform_t1_snapshot(snap_raw)
        if t1_params is not None:
            l_mask = snap_t1["liquidity_status"] == "LIQUID"
            complete_mask = l_mask & snap_t1[T1_COLS].notnull().all(axis=1)
            if complete_mask.sum() >= 20:
                preprocessed_train[s_date] = (
                    snap_t1.loc[complete_mask, T1_COLS].values,
                    snap_t1.loc[complete_mask, "ticker"].values,
                )

    print(f"[M2 Market] Benchmarking 28 configs on {len(preprocessed_train)} Train snapshots...")
    t0 = time.time()
    lb_records = []
    for algo in ["kmeans", "ward", "gmm", "pca_kmeans"]:
        for k in range(2, 9):
            sil_list, db_list, min_sz_list, ari_list = [], [], [], []
            prev_map = {}
            for _s_date, (X_mat, tickers) in preprocessed_train.items():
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

    df_lb.to_parquet(out_mkt_dir / "m2_market_algorithm_benchmark_leaderboard.parquet", index=False)
    df_lb.to_csv(out_mkt_dir / "m2_market_algorithm_benchmark_leaderboard.csv", index=False)
    print(f"[M2 Market] Benchmark done in {time.time() - t0:.2f}s.")

    # Out-of-sample test evaluation
    if not test_snapshots:
        return

    test_sil, test_db, test_min_sz, test_ari = [], [], [], []
    prev_test_map = {}
    for s_date in test_snapshots:
        snap_raw = df_all[df_all["as_of_date"] == s_date].copy()
        snap_t1, t1_params = transform_t1_snapshot(snap_raw)
        if t1_params is not None:
            l_mask = snap_t1["liquidity_status"] == "LIQUID"
            c_mask = l_mask & snap_t1[T1_COLS].notnull().all(axis=1)
            if c_mask.sum() >= 20:
                X_test = snap_t1.loc[c_mask, T1_COLS].values
                tickers_test = snap_t1.loc[c_mask, "ticker"].values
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
                "Thuật toán": f"{CHOSEN_MODEL} (k={CHOSEN_K})",
                "Số mốc đánh giá": f"{len(train_snapshots)} snapshots",
                "Silhouette (Trung vị)": winner_train["median_silhouette"],
                "Davies-Bouldin (Trung vị)": winner_train["median_davies_bouldin"],
                "Min Cluster Ratio (TB)": f"{winner_train['mean_min_cluster_ratio'] * 100:.1f}%",
                "Temporal ARI (TB)": winner_train["mean_ari"],
                "Trạng thái Khả thi": winner_train["viability_status"],
            },
            {
                "Tập dữ liệu": "Tập Test (Holdout 2024+)",
                "Thuật toán": f"{CHOSEN_MODEL} (k={CHOSEN_K})",
                "Số mốc đánh giá": f"{len(test_snapshots)} snapshots",
                "Silhouette (Trung vị)": round(float(np.median(test_sil)), 4) if test_sil else None,
                "Davies-Bouldin (Trung vị)": round(float(np.median(test_db)), 4) if test_db else None,
                "Min Cluster Ratio (TB)": f"{np.mean(test_min_sz) * 100:.1f}%" if test_min_sz else "N/A",
                "Temporal ARI (TB)": round(float(np.mean(test_ari)), 4) if test_ari else None,
                "Trạng thái Khả thi": "[VIABLE] Khả thi" if test_min_sz and np.mean(test_min_sz) >= 0.05 else "[DEGENERATE]",
            },
        ]
    )
    df_eval.to_parquet(out_mkt_dir / "m2_market_test_evaluation.parquet", index=False)
    df_eval.to_csv(out_mkt_dir / "m2_market_test_evaluation.csv", index=False)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run M2 Market Clustering (K-Means k=3).")
    parser.add_argument("--skip-benchmark", action="store_true", help="Skip 28-config Train benchmark.")
    parser.add_argument(
        "--recompute-all",
        action="store_true",
        help="Recompute all historical snapshots instead of preserving existing labels.",
    )
    args = parser.parse_args()

    out_mkt_dir = ROOT / "data" / "clustering" / "market"
    out_mkt_dir.mkdir(parents=True, exist_ok=True)

    parquet_canonical = out_mkt_dir / "canonical" / "feature_snapshots.parquet"
    jsonl_canonical = out_mkt_dir / "canonical" / "feature_snapshots.jsonl"

    if parquet_canonical.exists():
        df_all = pd.read_parquet(parquet_canonical)
    elif jsonl_canonical.exists():
        df_all = pd.read_json(jsonl_canonical, lines=True)
    else:
        raise FileNotFoundError(f"Missing canonical feature_snapshots in {out_mkt_dir / 'canonical'}")

    df_all["as_of_date"] = df_all["as_of_date"].astype(str)
    df_all["year"] = pd.to_datetime(df_all["as_of_date"]).dt.year
    if "liquidity_status" not in df_all.columns:
        cond_illiquid = df_all["liquidity_21"].isnull() | (df_all["liquidity_21"] < 1e7)
        df_all["liquidity_status"] = np.where(cond_illiquid, "ILLIQUID", "LIQUID")

    snapshot_dates = sorted(df_all["as_of_date"].unique())
    print(f"[M2 Market] Loaded {len(df_all):,} rows across {len(snapshot_dates)} snapshots ({snapshot_dates[0]} -> {snapshot_dates[-1]}).")

    if not args.skip_benchmark:
        run_benchmark(df_all, snapshot_dates, out_mkt_dir)

    labels_parquet = out_mkt_dir / "market_clustering_labels_2016_2025.parquet"
    labels_csv = out_mkt_dir / "market_clustering_labels_2016_2025.csv"
    model_path = out_mkt_dir / "market_kmeans_k3_model.joblib"

    df_existing: pd.DataFrame | None = None
    target_dates = snapshot_dates
    if not args.recompute_all and labels_parquet.exists():
        df_existing = pd.read_parquet(labels_parquet)
        df_existing["as_of_date"] = df_existing["as_of_date"].astype(str)
        existing_dates = set(df_existing["as_of_date"].unique())
        target_dates = [d for d in snapshot_dates if d not in existing_dates]
        if not target_dates:
            print(f"[M2 Market] All {len(snapshot_dates)} snapshots already locked in {labels_parquet}; skipping recompute.")
            return 0
        print(f"[M2 Market] Incremental mode: preserving {len(existing_dates)} existing snapshots, processing {len(target_dates)} new snapshots.")

    name_map = {
        -1: "Không đủ dữ liệu",
        0: "Tụt hậu (Lagging)",
        1: "Bình ổn (Consolidating)",
        2: "Dẫn dắt (Leading)",
    }

    saved_model = joblib.load(model_path) if (df_existing is not None and model_path.exists()) else None
    clustered_list = []
    for s_date in target_dates:
        snap_raw = df_all[df_all["as_of_date"] == s_date].copy()
        snap_t1, t1_params = transform_t1_snapshot(snap_raw)
        if t1_params is None:
            continue
        l_mask = snap_t1["liquidity_status"] == "LIQUID"
        complete_l = l_mask & snap_t1[T1_COLS].notnull().all(axis=1)
        snap_t1["cluster"] = -1
        if complete_l.sum() >= CHOSEN_K:
            X_mat = snap_t1.loc[complete_l, T1_COLS].values
            if saved_model is not None:
                snap_t1.loc[complete_l, "cluster"] = saved_model.predict(X_mat)
            else:
                km = KMeans(n_clusters=CHOSEN_K, random_state=SEED, n_init=10)
                labels = km.fit_predict(X_mat)
                snap_t1.loc[complete_l, "cluster"] = labels
                c_means = snap_t1[snap_t1["cluster"] != -1].groupby("cluster")["mom_21"].mean().sort_values()
                rank_map = {old: new for new, old in enumerate(c_means.index)}
                snap_t1["cluster"] = snap_t1["cluster"].map(lambda x: rank_map.get(x, -1))
        snap_t1["cluster_name"] = snap_t1["cluster"].map(name_map)
        snap_t1["is_leading"] = (snap_t1["cluster"] == 2).astype(int)
        clustered_list.append(snap_t1)

    if not clustered_list:
        print("[M2 Market] No new valid snapshots to append.")
        return 0

    df_new = pd.concat(clustered_list, ignore_index=True)
    df_new["split"] = np.where(df_new["as_of_date"].str[:4].astype(int) <= TRAIN_CUTOFF_YEAR, "TRAIN", "TEST")
    df_clustered = pd.concat([df_existing, df_new], ignore_index=True) if df_existing is not None else df_new

    df_clustered.to_parquet(labels_parquet, index=False)
    df_clustered.to_csv(labels_csv, index=False)

    if df_existing is None:
        train_mask = (df_clustered["split"] == "TRAIN") & (df_clustered["liquidity_status"] == "LIQUID")
        clean_train_data = df_clustered[train_mask][T1_COLS].dropna().values
        km_market = KMeans(n_clusters=CHOSEN_K, random_state=SEED, n_init=10)
        km_market.fit(clean_train_data)
        km_market.feature_names_in_ = np.array(T1_COLS)
        km_market.cluster_names_ = {0: "Tụt hậu (Lagging)", 1: "Bình ổn (Consolidating)", 2: "Dẫn dắt (Leading)"}
        km_market.train_period_ = "2016-2023"
        km_market.test_period_ = f"2024-{snapshot_dates[-1][:4]}"
        km_market.n_train_samples_ = len(clean_train_data)
        joblib.dump(km_market, model_path)

    print(f"[M2 Market] Exported {len(df_clustered):,} rows -> {labels_parquet}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
