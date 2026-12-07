import type {
  BacktestSummaryResponse,
  BacktestTargetsResponse,
  ClusteringDatesResponse,
  FinancialClusteringResponse,
  MarketClusteringResponse,
  OverviewResponse,
  StockDetailResponse,
  StockSearchResponse,
} from "@/types";

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") ||
  "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  path: string;

  constructor(status: number, path: string, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.path = path;
  }
}

const CLIENT_CACHE_TTL_MS = 5 * 60 * 1000;
const responseCache = new Map<string, { expiresAt: number; data: unknown }>();
const inFlightRequests = new Map<string, Promise<unknown>>();

export async function fetchApi<T>(
  path: string,
  signal?: AbortSignal
): Promise<T> {
  const cached = responseCache.get(path);
  if (cached && Date.now() < cached.expiresAt) {
    return cached.data as T;
  }

  let pending = inFlightRequests.get(path);
  if (!pending) {
    pending = (async () => {
      const res = await fetch(`${API_BASE_URL}${path}`, {
        cache: "no-store",
      });

      if (!res.ok) {
        let detail = `Lỗi API (${res.status})`;
        try {
          const body = (await res.json()) as { detail?: string };
          if (body?.detail) {
            detail = body.detail;
          }
        } catch {
          // ignore non-json error body
        }
        throw new ApiError(res.status, path, detail);
      }

      const data = await res.json();
      responseCache.set(path, {
        expiresAt: Date.now() + CLIENT_CACHE_TTL_MS,
        data,
      });
      return data;
    })().finally(() => {
      inFlightRequests.delete(path);
    });

    inFlightRequests.set(path, pending);
  }

  if (!signal) {
    return pending as Promise<T>;
  }

  if (signal.aborted) {
    throw new DOMException("The operation was aborted.", "AbortError");
  }

  return new Promise<T>((resolve, reject) => {
    const onAbort = () => {
      reject(new DOMException("The operation was aborted.", "AbortError"));
    };
    signal.addEventListener("abort", onAbort, { once: true });
    pending!
      .then((data) => resolve(data as T))
      .catch(reject)
      .finally(() => signal.removeEventListener("abort", onAbort));
  });
}

export const api = {
  getOverview: (signal?: AbortSignal) =>
    fetchApi<OverviewResponse>("/overview", signal),

  getClusteringDates: (signal?: AbortSignal) =>
    fetchApi<ClusteringDatesResponse>("/clustering/dates", signal),

  getMarketClustering: (asOfDate: string, signal?: AbortSignal) =>
    fetchApi<MarketClusteringResponse>(
      `/clustering/market?as_of_date=${encodeURIComponent(asOfDate)}`,
      signal
    ),

  getFinancialClustering: (quarterKey: string, signal?: AbortSignal) =>
    fetchApi<FinancialClusteringResponse>(
      `/clustering/financial?quarter_key=${encodeURIComponent(quarterKey)}`,
      signal
    ),

  getBacktestSummary: (signal?: AbortSignal) =>
    fetchApi<BacktestSummaryResponse>("/backtest/summary", signal),

  getBacktestTargets: (
    decisionDate?: string,
    topOnly = true,
    signal?: AbortSignal
  ) => {
    const params = new URLSearchParams();
    if (decisionDate) params.set("decision_date", decisionDate);
    params.set("top_only", String(topOnly));
    return fetchApi<BacktestTargetsResponse>(
      `/backtest/targets?${params.toString()}`,
      signal
    );
  },

  searchStocks: (q: string, signal?: AbortSignal) =>
    fetchApi<StockSearchResponse>(
      `/stocks/search?q=${encodeURIComponent(q)}`,
      signal
    ),

  getStockDetail: (ticker: string, signal?: AbortSignal) =>
    fetchApi<StockDetailResponse>(
      `/stocks/${encodeURIComponent(ticker)}`,
      signal
    ),
};
