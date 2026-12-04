"use client";

import { useCallback, useEffect, useState } from "react";
import { Calendar, Database, Layers } from "lucide-react";
import { api } from "@/services/api";
import type {
  ClusteringDatesResponse,
  FinancialClusteringResponse,
  MarketClusteringResponse,
} from "@/types";
import { formatQuarterLabel, getClusterMeta } from "@/lib/format";
import { ErrorBanner, LoadingCard } from "@/components/ui/StateViews";
import { ClusterScatterChart } from "@/components/clustering/ClusterScatterChart";
import { IndicatorGlossaryTable } from "@/components/clustering/IndicatorGlossaryTable";

export default function ClusteringPage() {
  const [system, setSystem] = useState<"market" | "financial">("market");
  const [dates, setDates] = useState<ClusteringDatesResponse | null>(null);
  const [selectedMarketDate, setSelectedMarketDate] = useState<string>("");
  const [selectedQuarterKey, setSelectedQuarterKey] = useState<string>("");

  const [marketData, setMarketData] = useState<MarketClusteringResponse | null>(
    null
  );
  const [financialData, setFinancialData] =
    useState<FinancialClusteringResponse | null>(null);

  const [loadingDates, setLoadingDates] = useState(true);
  const [loadingSnapshot, setLoadingSnapshot] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadDates = useCallback(async (signal?: AbortSignal) => {
    setLoadingDates(true);
    setError(null);
    try {
      const res = await api.getClusteringDates(signal);
      setDates(res);
      if (res.market_dates.length > 0) {
        setSelectedMarketDate((prev) => prev || res.market_dates[0]);
      }
      if (res.financial_quarters.length > 0) {
        setSelectedQuarterKey(
          (prev) => prev || res.financial_quarters[0].quarter_key
        );
      }
    } catch (err) {
      if ((err as Error).name === "AbortError") return;
      setError(
        err instanceof Error
          ? err.message
          : "Không thể tải danh sách mốc thời gian phân cụm."
      );
    } finally {
      setLoadingDates(false);
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    void loadDates(controller.signal);
    return () => controller.abort();
  }, [loadDates]);

  const loadSnapshot = useCallback(
    async (signal?: AbortSignal) => {
      if (system === "market" && !selectedMarketDate) return;
      if (system === "financial" && !selectedQuarterKey) return;

      setLoadingSnapshot(true);
      setError(null);
      try {
        if (system === "market") {
          const res = await api.getMarketClustering(selectedMarketDate, signal);
          setMarketData(res);
        } else {
          const res = await api.getFinancialClustering(
            selectedQuarterKey,
            signal
          );
          setFinancialData(res);
        }
      } catch (err) {
        if ((err as Error).name === "AbortError") return;
        setError(
          err instanceof Error
            ? err.message
            : "Không thể tải dữ liệu snapshot phân cụm."
        );
      } finally {
        setLoadingSnapshot(false);
      }
    },
    [system, selectedMarketDate, selectedQuarterKey]
  );

  useEffect(() => {
    const controller = new AbortController();
    void loadSnapshot(controller.signal);
    return () => controller.abort();
  }, [loadSnapshot]);

  const activeData = system === "market" ? marketData : financialData;

  return (
    <div className="max-w-6xl space-y-5">
      {/* Top Controls */}
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div className="inline-flex rounded-md border border-slate-200 bg-white p-1">
          <button
            type="button"
            onClick={() => setSystem("market")}
            className={`px-4 py-1.5 text-sm font-medium rounded transition-colors ${
              system === "market"
                ? "bg-blue-900 text-white"
                : "text-slate-700 hover:bg-slate-100"
            }`}
          >
            Thị trường (K-Means k=3)
          </button>
          <button
            type="button"
            onClick={() => setSystem("financial")}
            className={`px-4 py-1.5 text-sm font-medium rounded transition-colors ${
              system === "financial"
                ? "bg-blue-900 text-white"
                : "text-slate-700 hover:bg-slate-100"
            }`}
          >
            Tài chính B-PIT (K-Means k=2)
          </button>
        </div>

        <div className="flex flex-col items-start sm:items-end gap-1">
          <div className="flex items-center gap-2 bg-white border border-slate-200 rounded-md px-3 py-1.5">
            <Calendar className="w-4 h-4 text-slate-500" />
            <span className="text-xs font-medium text-slate-600">
              Snapshot:
            </span>
            {system === "market" ? (
              <select
                value={selectedMarketDate}
                onChange={(e) => setSelectedMarketDate(e.target.value)}
                disabled={loadingDates || !dates?.market_dates.length}
                className="text-sm font-medium text-slate-900 bg-transparent focus:outline-none"
              >
                {(dates?.market_dates ?? []).map((d) => (
                  <option key={d} value={d}>
                    {d}
                  </option>
                ))}
              </select>
            ) : (
              <select
                value={selectedQuarterKey}
                onChange={(e) => setSelectedQuarterKey(e.target.value)}
                disabled={loadingDates || !dates?.financial_quarters.length}
                className="text-sm font-medium text-slate-900 bg-transparent focus:outline-none"
              >
                {(dates?.financial_quarters ?? []).map((q) => (
                  <option key={q.quarter_key} value={q.quarter_key}>
                    {formatQuarterLabel(q.quarter_key)}
                    {q.usable_from_date
                      ? ` (usable: ${q.usable_from_date})`
                      : ""}
                  </option>
                ))}
              </select>
            )}
          </div>
          <span className="text-[11px] italic text-slate-500">
            Khi chuyển sang Tài chính B-PIT, kỳ snapshot đổi sang quý kèm{" "}
            <code>usable_from_date</code>.
          </span>
        </div>
      </div>

      {error && (
        <ErrorBanner
          title="Lỗi tải dữ liệu Phân cụm"
          message={error}
          onRetry={() => {
            if (!dates) {
              void loadDates();
            } else {
              void loadSnapshot();
            }
          }}
        />
      )}

      {loadingDates || loadingSnapshot ? (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          <div className="lg:col-span-2">
            <LoadingCard rows={6} heightClass="h-[420px]" />
          </div>
          <LoadingCard rows={5} heightClass="h-[420px]" />
        </div>
      ) : activeData ? (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          <div className="lg:col-span-2">
            <ClusterScatterChart
              system={system}
              items={activeData.items}
              centroids={activeData.centroids}
              pcaInfo={activeData.pca_info}
            />
          </div>

          <div className="bg-white border border-slate-200 rounded-lg p-5 space-y-4">
            <div className="flex items-center justify-between border-b border-slate-100 pb-2.5">
              <h2 className="text-base font-semibold text-slate-900">
                Tóm tắt snapshot
              </h2>
              {activeData.split && (
                <span className="px-2 py-0.5 rounded text-[11px] font-mono bg-slate-100 text-slate-700 border border-slate-200">
                  {activeData.split}
                </span>
              )}
            </div>

            <div className="flex items-center gap-2.5 text-sm">
              <Database className="w-4 h-4 text-slate-600 shrink-0" />
              <span className="text-slate-700">Tổng mã:</span>
              <span className="font-bold text-emerald-700">
                {activeData.total.toLocaleString("vi-VN")} mã
              </span>
            </div>

            {system === "financial" && financialData?.usable_from_date && (
              <div className="text-xs bg-slate-50 border border-slate-200 rounded px-3 py-2 text-slate-700">
                Ngày khả dụng PIT (<code>usable_from_date</code>):{" "}
                <strong className="font-mono text-slate-900">
                  {financialData.usable_from_date}
                </strong>
              </div>
            )}

            <div className="space-y-2.5 pt-1">
              {activeData.cluster_stats.map((st, idx) => {
                const isUnclustered = st.cluster_id === null;
                const meta = getClusterMeta(st.cluster_label);

                if (isUnclustered) {
                  return (
                    <div
                      key={`unclustered-${idx}`}
                      className="flex items-center justify-between pt-2.5 border-t border-slate-100 text-sm"
                    >
                      <div className="flex items-center gap-2 text-slate-600">
                        <Layers className="w-4 h-4 text-slate-400 shrink-0" />
                        <span>
                          Nhóm{" "}
                          {system === "market" ? "ILLIQUID" : "Thiếu dữ liệu"}{" "}
                          tách riêng
                        </span>
                      </div>
                      <span className="font-semibold text-slate-700">
                        {st.count.toLocaleString("vi-VN")} ({st.pct_of_total}%)
                      </span>
                    </div>
                  );
                }

                return (
                  <div
                    key={st.cluster_id ?? idx}
                    className="flex items-center justify-between text-sm"
                  >
                    <div className="flex items-center gap-2">
                      <span
                        className="w-3 h-3 rounded-full shrink-0"
                        style={{ backgroundColor: meta.color }}
                      />
                      <span className="text-slate-800 font-medium">
                        Cụm {meta.viLabel}
                      </span>
                    </div>
                    <div className="text-right">
                      <span
                        className="font-bold"
                        style={{ color: meta.color }}
                      >
                        {st.pct_of_total}%
                      </span>
                      <span className="text-xs text-slate-500 ml-1.5">
                        ({st.count} mã)
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      ) : null}

      <IndicatorGlossaryTable system={system} />
    </div>
  );
}
