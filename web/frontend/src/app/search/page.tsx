"use client";

import { Suspense, useCallback, useEffect, useRef, useState } from "react";
import { useSearchParams } from "next/navigation";
import { Search as SearchIcon } from "lucide-react";
import { api } from "@/services/api";
import type { StockDetailResponse, StockSearchItem } from "@/types";
import { ErrorBanner, LoadingCard } from "@/components/ui/StateViews";
import { MarketColumn } from "@/components/search/MarketColumn";
import { FinancialColumn } from "@/components/search/FinancialColumn";

function SearchContent() {
  const searchParams = useSearchParams();
  const initialTicker = (searchParams.get("ticker") || "FPT").toUpperCase();

  const [query, setQuery] = useState(initialTicker);
  const [activeTicker, setActiveTicker] = useState(initialTicker);
  const [suggestions, setSuggestions] = useState<StockSearchItem[]>([]);
  const [showDropdown, setShowDropdown] = useState(false);

  const [detail, setDetail] = useState<StockDetailResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const containerRef = useRef<HTMLDivElement>(null);

  const loadDetail = useCallback(
    async (ticker: string, signal?: AbortSignal) => {
      const clean = ticker.trim().toUpperCase();
      if (!clean) return;
      setLoading(true);
      setError(null);
      try {
        const res = await api.getStockDetail(clean, signal);
        setDetail(res);
      } catch (err) {
        if ((err as Error).name === "AbortError") return;
        setDetail(null);
        setError(
          err instanceof Error
            ? err.message
            : `Không thể tải thông tin cho mã ${clean}.`
        );
      } finally {
        setLoading(false);
      }
    },
    []
  );

  useEffect(() => {
    const controller = new AbortController();
    void loadDetail(activeTicker, controller.signal);
    return () => controller.abort();
  }, [activeTicker, loadDetail]);

  // Debounced autocomplete
  useEffect(() => {
    const trimmed = query.trim().toUpperCase();
    if (!trimmed || trimmed === activeTicker) {
      setSuggestions([]);
      return;
    }
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      try {
        const res = await api.searchStocks(trimmed, controller.signal);
        setSuggestions(res.items);
      } catch {
        // ignore autocomplete errors silently
      }
    }, 250);

    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [query, activeTicker]);

  // Close dropdown on outside click
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (
        containerRef.current &&
        !containerRef.current.contains(e.target as Node)
      ) {
        setShowDropdown(false);
      }
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const handleSelect = (ticker: string) => {
    const upper = ticker.trim().toUpperCase();
    if (!upper) return;
    setQuery(upper);
    setActiveTicker(upper);
    setShowDropdown(false);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    handleSelect(query);
  };

  const hasMarket = (detail?.market_periods ?? 0) > 0;
  const hasFinancial = (detail?.financial_periods ?? 0) > 0;
  const statusText =
    hasMarket && hasFinancial
      ? "Đủ dữ liệu Thị trường & Tài chính B-PIT"
      : hasMarket
      ? "Chỉ có dữ liệu Thị trường"
      : hasFinancial
      ? "Chỉ có dữ liệu Tài chính B-PIT"
      : "Chưa có dữ liệu";

  return (
    <div className="max-w-[1440px] w-full space-y-5">
      <div ref={containerRef} className="relative">
        <form
          onSubmit={handleSubmit}
          className="flex gap-2 bg-white border border-slate-200 rounded-lg p-3"
        >
          <div className="relative flex-1">
            <SearchIcon className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={query}
              onFocus={() => setShowDropdown(true)}
              onChange={(e) => {
                setQuery(e.target.value.toUpperCase());
                setShowDropdown(true);
              }}
              placeholder="Nhập mã cổ phiếu (VD: FPT, VCB, HPG)..."
              className="w-full pl-9 pr-3 py-2 text-sm border border-slate-200 rounded focus:outline-none focus:border-blue-900 font-mono uppercase"
            />
          </div>
          <button
            type="submit"
            className="px-5 py-2 text-sm font-medium bg-blue-900 text-white rounded hover:bg-blue-800 shrink-0"
          >
            Tìm kiếm
          </button>
        </form>

        {showDropdown && suggestions.length > 0 && (
          <ul className="absolute z-20 left-0 right-0 mt-1 bg-white border border-slate-200 rounded-md shadow-md max-h-60 overflow-y-auto divide-y divide-slate-100">
            {suggestions.map((s) => (
              <li key={s.ticker}>
                <button
                  type="button"
                  onClick={() => handleSelect(s.ticker)}
                  className="w-full text-left px-4 py-2 text-sm hover:bg-slate-50 flex items-center justify-between"
                >
                  <span className="font-mono font-semibold text-slate-900">
                    {s.ticker}
                  </span>
                  <span className="text-xs text-slate-500">
                    {s.exchange || "N/A"}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>

      {error && (
        <ErrorBanner
          title={`Không thể tải dữ liệu mã ${activeTicker}`}
          message={error}
          onRetry={() => void loadDetail(activeTicker)}
        />
      )}

      {loading ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <LoadingCard rows={8} heightClass="h-[520px]" />
          <LoadingCard rows={10} heightClass="h-[520px]" />
        </div>
      ) : detail ? (
        <>
          <div className="bg-white border border-slate-200 rounded-lg px-5 py-3 flex flex-wrap items-center gap-x-3 gap-y-1 text-sm">
            <span className="text-base font-bold text-slate-900 font-mono">
              {detail.ticker}
            </span>
            <span className="text-slate-300">—</span>
            <span className="text-slate-700">
              Sàn:{" "}
              <strong className="text-slate-900">
                {detail.exchange || "N/A"}
              </strong>
            </span>
            <span className="text-slate-300">|</span>
            <span className="text-slate-700">
              Trạng thái:{" "}
              <strong
                className={
                  hasMarket && hasFinancial
                    ? "text-emerald-700"
                    : "text-amber-700"
                }
              >
                {statusText}
              </strong>
            </span>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 items-start">
            <MarketColumn history={detail.market_history} />
            <FinancialColumn history={detail.financial_history} />
          </div>
        </>
      ) : null}
    </div>
  );
}

export default function SearchPage() {
  return (
    <Suspense
      fallback={
        <div className="max-w-[1440px] w-full space-y-5">
          <LoadingCard rows={2} heightClass="h-16" />
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
            <LoadingCard rows={8} heightClass="h-[520px]" />
            <LoadingCard rows={10} heightClass="h-[520px]" />
          </div>
        </div>
      }
    >
      <SearchContent />
    </Suspense>
  );
}
