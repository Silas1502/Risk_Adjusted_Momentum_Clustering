"use client";

import { useCallback, useEffect, useState } from "react";
import { api } from "@/services/api";
import type { BacktestSummaryResponse, BacktestTargetsResponse } from "@/types";
import { ErrorBanner, LoadingCard } from "@/components/ui/StateViews";
import {
  NavDrawdownChart,
  type PeriodFilter,
} from "@/components/backtest/NavDrawdownChart";
import { MetricsComparisonTable } from "@/components/backtest/MetricsComparisonTable";
import { TargetPortfolioTable } from "@/components/backtest/TargetPortfolioTable";

export default function BacktestPage() {
  const [periodFilter, setPeriodFilter] = useState<PeriodFilter>("ALL");
  const [summary, setSummary] = useState<BacktestSummaryResponse | null>(null);
  const [targets, setTargets] = useState<BacktestTargetsResponse | null>(null);
  const [selectedDate, setSelectedDate] = useState<string>("");

  const [loadingSummary, setLoadingSummary] = useState(true);
  const [loadingTargets, setLoadingTargets] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadSummary = useCallback(async (signal?: AbortSignal) => {
    setLoadingSummary(true);
    setError(null);
    try {
      const res = await api.getBacktestSummary(signal);
      setSummary(res);
    } catch (err) {
      if ((err as Error).name === "AbortError") return;
      setError(
        err instanceof Error
          ? err.message
          : "Không thể tải dữ liệu /backtest/summary."
      );
    } finally {
      setLoadingSummary(false);
    }
  }, []);

  const loadTargets = useCallback(
    async (decisionDate?: string, signal?: AbortSignal) => {
      setLoadingTargets(true);
      try {
        const res = await api.getBacktestTargets(decisionDate, true, signal);
        setTargets(res);
        if (!decisionDate && res.decision_date) {
          setSelectedDate(res.decision_date);
        }
      } catch (err) {
        if ((err as Error).name === "AbortError") return;
        setError(
          err instanceof Error
            ? err.message
            : "Không thể tải dữ liệu /backtest/targets."
        );
      } finally {
        setLoadingTargets(false);
      }
    },
    []
  );

  useEffect(() => {
    const controller = new AbortController();
    void loadSummary(controller.signal);
    void loadTargets(undefined, controller.signal);
    return () => controller.abort();
  }, [loadSummary, loadTargets]);

  const handleDateChange = (nextDate: string) => {
    setSelectedDate(nextDate);
    void loadTargets(nextDate);
  };

  return (
    <div className="max-w-[1440px] w-full space-y-6">
      <header>
        <h1 className="text-xl font-bold text-slate-900">
          Backtest &amp; Chiến lược DStock M1–M2–M3 (2016–2025)
        </h1>
        <p className="text-sm text-slate-600 mt-1">
          Đánh giá hiệu quả các chiến lược (COMBINED, MOMENTUM_ONLY,
          EQUAL_WEIGHT) so với VNINDEX trên hai phân kỳ Train (2016–2023) và
          Test (2024–2025).
        </p>
      </header>

      {error && (
        <ErrorBanner
          title="Lỗi tải dữ liệu Backtest"
          message={error}
          onRetry={() => {
            void loadSummary();
            void loadTargets(selectedDate || undefined);
          }}
        />
      )}

      {loadingSummary ? (
        <LoadingCard rows={8} heightClass="h-[440px]" />
      ) : summary ? (
        <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
            <h2 className="text-base font-semibold text-slate-900">
              Kết quả Backtest 10 năm (2016–2025)
            </h2>
            <div className="inline-flex rounded-md border border-slate-200 bg-white p-1">
              {(
                [
                  { id: "ALL", label: "Tất cả" },
                  { id: "TRAIN", label: "Train (2016–2023)" },
                  { id: "TEST", label: "Test (2024–2025)" },
                ] as const
              ).map((tab) => (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setPeriodFilter(tab.id)}
                  className={`px-3 py-1 text-xs font-medium rounded transition-colors ${
                    periodFilter === tab.id
                      ? "bg-blue-900 text-white"
                      : "text-slate-700 hover:bg-slate-100"
                  }`}
                >
                  {tab.label}
                </button>
              ))}
            </div>
          </div>

          <NavDrawdownChart
            navSeries={summary.nav_series}
            periodFilter={periodFilter}
          />

          <MetricsComparisonTable
            metrics={summary.metrics}
            periodFilter={periodFilter}
          />
        </section>
      ) : null}

      <TargetPortfolioTable
        targets={targets}
        selectedDate={selectedDate}
        onDateChange={handleDateChange}
        loading={loadingTargets}
      />
    </div>
  );
}
