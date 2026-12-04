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

export async function fetchApi<T>(
  path: string,
  signal?: AbortSignal
): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    cache: "no-store",
    signal,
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

  return res.json() as Promise<T>;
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
