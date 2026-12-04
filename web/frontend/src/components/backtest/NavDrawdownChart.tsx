"use client";

import { useMemo, useState } from "react";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { NavSeriesItem } from "@/types";
import { formatDecimal } from "@/lib/format";

export type PeriodFilter = "ALL" | "TRAIN" | "TEST";

const STRATEGY_CONFIG = [
  { key: "COMBINED", label: "COMBINED", color: "#1e3a8a", dash: undefined },
  {
    key: "MOMENTUM_ONLY",
    label: "MOMENTUM_ONLY",
    color: "#2563eb",
    dash: undefined,
  },
  {
    key: "EQUAL_WEIGHT",
    label: "EQUAL_WEIGHT",
    color: "#64748b",
    dash: undefined,
  },
  { key: "VNINDEX", label: "VNINDEX", color: "#f97316", dash: "5 5" },
] as const;

interface ChartRow {
  date: string;
  segment: string;
  COMBINED?: number;
  MOMENTUM_ONLY?: number;
  EQUAL_WEIGHT?: number;
  VNINDEX?: number;
}

function isTrainSegment(seg: string): boolean {
  return seg.toUpperCase().includes("TRAIN");
}

function isTestSegment(seg: string): boolean {
  return seg.toUpperCase().includes("TEST");
}

export function NavDrawdownChart({
  navSeries,
  periodFilter,
}: {
  navSeries: NavSeriesItem[];
  periodFilter: PeriodFilter;
}) {
  const [chartMode, setChartMode] = useState<"nav" | "drawdown">("nav");

  const { rows, splitDate } = useMemo(() => {
    const filtered = navSeries.filter((item) => {
      if (periodFilter === "TRAIN") return isTrainSegment(item.segment);
      if (periodFilter === "TEST") return isTestSegment(item.segment);
      return true;
    });

    const byDate = new Map<string, ChartRow>();
    let firstTestDate: string | null = null;

    for (const item of filtered) {
      if (isTestSegment(item.segment)) {
        if (!firstTestDate || item.date < firstTestDate) {
          firstTestDate = item.date;
        }
      }
      let row = byDate.get(item.date);
      if (!row) {
        row = { date: item.date, segment: item.segment };
        byDate.set(item.date, row);
      }
      const val =
        chartMode === "nav" ? item.nav : (item.drawdown_pct ?? undefined);
      if (val !== undefined && val !== null) {
        if (item.strategy === "COMBINED") row.COMBINED = val;
        else if (item.strategy === "MOMENTUM_ONLY") row.MOMENTUM_ONLY = val;
        else if (item.strategy === "EQUAL_WEIGHT") row.EQUAL_WEIGHT = val;
        else if (item.strategy === "VNINDEX") row.VNINDEX = val;
      }
    }

    const sorted = Array.from(byDate.values()).sort((a, b) =>
      a.date.localeCompare(b.date)
    );
    return {
      rows: sorted,
      splitDate: periodFilter === "ALL" ? firstTestDate : null,
    };
  }, [navSeries, periodFilter, chartMode]);

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-sm font-semibold text-slate-800">
          {chartMode === "nav"
            ? "Diễn biến NAV (gốc = 1.0) – COMBINED, MOMENTUM_ONLY, EQUAL_WEIGHT và VNINDEX"
            : "Diễn biến Drawdown (%) – Mức sụt giảm từ đỉnh"}
        </h3>
        <div className="inline-flex rounded border border-slate-200 bg-slate-50 p-0.5">
          <button
            type="button"
            onClick={() => setChartMode("nav")}
            className={`px-3 py-1 text-xs font-medium rounded transition-colors ${
              chartMode === "nav"
                ? "bg-blue-900 text-white"
                : "text-slate-600 hover:text-slate-900"
            }`}
          >
            NAV
          </button>
          <button
            type="button"
            onClick={() => setChartMode("drawdown")}
            className={`px-3 py-1 text-xs font-medium rounded transition-colors ${
              chartMode === "drawdown"
                ? "bg-blue-900 text-white"
                : "text-slate-600 hover:text-slate-900"
            }`}
          >
            Drawdown
          </button>
        </div>
      </div>

      {rows.length === 0 ? (
        <div className="h-72 flex items-center justify-center text-sm text-slate-400 border border-dashed border-slate-200 rounded">
          Không có dữ liệu chuỗi thời gian cho phân kỳ này.
        </div>
      ) : (
        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart
              data={rows}
              margin={{ top: 16, right: 20, left: 4, bottom: 8 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
              <XAxis
                dataKey="date"
                tick={{ fontSize: 11, fill: "#475569" }}
                stroke="#94a3b8"
                minTickGap={32}
                tickFormatter={(d: string) => d.slice(0, 7)}
              />
              <YAxis
                tick={{ fontSize: 11, fill: "#475569" }}
                stroke="#94a3b8"
                tickFormatter={(v: number) =>
                  chartMode === "nav" ? v.toFixed(2) : `${v.toFixed(0)}%`
                }
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#ffffff",
                  borderColor: "#cbd5e1",
                  borderRadius: "6px",
                  fontSize: "12px",
                }}
                formatter={(value, name) => {
                  const num =
                    typeof value === "number" ? value : Number(value);
                  const display = Number.isFinite(num)
                    ? chartMode === "nav"
                      ? formatDecimal(num, 3)
                      : `${formatDecimal(num, 2)}%`
                    : "N/A";
                  return [display, String(name ?? "")];
                }}
                labelFormatter={(label) => `Ngày: ${String(label ?? "")}`}
              />
              <Legend wrapperStyle={{ fontSize: "12px", paddingTop: "8px" }} />
              {splitDate && (
                <ReferenceLine
                  x={splitDate}
                  stroke="#64748b"
                  strokeDasharray="4 4"
                  label={{
                    value: "Train | Test",
                    position: "top",
                    fill: "#475569",
                    fontSize: 11,
                  }}
                />
              )}
              {STRATEGY_CONFIG.map((s) => (
                <Line
                  key={s.key}
                  type="monotone"
                  dataKey={s.key}
                  name={s.label}
                  stroke={s.color}
                  strokeWidth={s.key === "COMBINED" ? 2.5 : 1.8}
                  strokeDasharray={s.dash}
                  dot={false}
                  isAnimationActive={false}
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}
