"use client";

import type { PerformanceMetricItem } from "@/types";
import { formatDecimal, formatPercent } from "@/lib/format";
import type { PeriodFilter } from "@/components/backtest/NavDrawdownChart";

const STRATEGY_ORDER = ["COMBINED", "MOMENTUM_ONLY", "EQUAL_WEIGHT", "VNINDEX"];

export function MetricsComparisonTable({
  metrics,
  periodFilter,
}: {
  metrics: PerformanceMetricItem[];
  periodFilter: PeriodFilter;
}) {
  // Group by segment, preferring Test first then Train (matching Backtest.png)
  const segmentMap = new Map<string, PerformanceMetricItem[]>();
  for (const m of metrics) {
    const upper = m.segment.toUpperCase();
    if (periodFilter === "TRAIN" && !upper.includes("TRAIN")) continue;
    if (periodFilter === "TEST" && !upper.includes("TEST")) continue;
    if (!segmentMap.has(m.segment)) {
      segmentMap.set(m.segment, []);
    }
    segmentMap.get(m.segment)!.push(m);
  }

  const orderedSegments = Array.from(segmentMap.entries()).sort(([a], [b]) => {
    const aTest = a.toUpperCase().includes("TEST") ? 0 : 1;
    const bTest = b.toUpperCase().includes("TEST") ? 0 : 1;
    return aTest - bTest;
  });

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-semibold text-slate-800">
          Bảng chỉ số hiệu năng
        </h3>
        <span className="text-[11px] text-slate-500">
          Chuẩn báo cáo M3 (không dùng Sharpe Ratio)
        </span>
      </div>

      <div className="overflow-x-auto border border-slate-200 rounded-md">
        <table className="w-full text-xs sm:text-sm text-left border-collapse">
          <thead>
            <tr className="bg-slate-50 border-b border-slate-200 text-slate-600">
              <th className="py-2.5 px-3 font-semibold">Chiến lược</th>
              <th className="py-2.5 px-3 font-semibold text-right">Tổng LN</th>
              <th className="py-2.5 px-3 font-semibold text-right">CAGR</th>
              <th className="py-2.5 px-3 font-semibold text-right">
                Độ biến động
              </th>
              <th className="py-2.5 px-3 font-semibold text-right">
                Max Drawdown
              </th>
              <th className="py-2.5 px-3 font-semibold text-right">Calmar</th>
              <th className="py-2.5 px-3 font-semibold text-right">
                Tháng dương
              </th>
              <th className="py-2.5 px-3 font-semibold text-right">Số CP TB</th>
            </tr>
          </thead>
          <tbody>
            {orderedSegments.length === 0 ? (
              <tr>
                <td
                  colSpan={8}
                  className="py-6 text-center text-slate-400 text-sm"
                >
                  Không có dữ liệu hiệu năng cho phân kỳ đã chọn.
                </td>
              </tr>
            ) : (
              orderedSegments.map(([segment, items]) => {
                const sortedItems = [...items].sort((a, b) => {
                  const ia = STRATEGY_ORDER.indexOf(a.strategy);
                  const ib = STRATEGY_ORDER.indexOf(b.strategy);
                  return (ia === -1 ? 99 : ia) - (ib === -1 ? 99 : ib);
                });
                const nPeriods = sortedItems[0]?.n_periods;
                return (
                  <FragmentGroup
                    key={segment}
                    segment={segment}
                    nPeriods={nPeriods}
                    rows={sortedItems}
                  />
                );
              })
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function FragmentGroup({
  segment,
  nPeriods,
  rows,
}: {
  segment: string;
  nPeriods?: number;
  rows: PerformanceMetricItem[];
}) {
  return (
    <>
      <tr className="bg-blue-50/70 border-y border-slate-200">
        <td
          colSpan={8}
          className="py-2 px-3 font-semibold text-slate-800 text-xs"
        >
          Giai đoạn {segment}
          {nPeriods ? ` (${nPeriods} kỳ)` : ""}
        </td>
      </tr>
      {rows.map((r) => {
        const isCombined = r.strategy === "COMBINED";
        return (
          <tr
            key={`${segment}-${r.strategy}`}
            className={`border-b border-slate-100 hover:bg-slate-50/70 ${
              isCombined ? "font-semibold text-slate-900 bg-slate-50/40" : "text-slate-700"
            }`}
          >
            <td className="py-2 px-3 font-mono text-xs">{r.strategy}</td>
            <td className="py-2 px-3 text-right font-mono">
              {formatPercent(r.total_return_pct, { alreadyPct: true })}
            </td>
            <td className="py-2 px-3 text-right font-mono">
              {formatPercent(r.cagr_pct, { alreadyPct: true })}
            </td>
            <td className="py-2 px-3 text-right font-mono">
              {formatPercent(r.volatility_pct, { alreadyPct: true })}
            </td>
            <td className="py-2 px-3 text-right font-mono text-red-700">
              {formatPercent(r.max_drawdown_pct, { alreadyPct: true })}
            </td>
            <td className="py-2 px-3 text-right font-mono">
              {formatDecimal(r.calmar_ratio, 2)}
            </td>
            <td className="py-2 px-3 text-right font-mono">
              {formatPercent(r.positive_month_pct, {
                alreadyPct: true,
                decimals: 1,
              })}
            </td>
            <td className="py-2 px-3 text-right font-mono">
              {formatDecimal(r.avg_num_stocks, 1)}
            </td>
          </tr>
        );
      })}
    </>
  );
}
