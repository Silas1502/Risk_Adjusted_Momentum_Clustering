"use client";

import { useMemo, useState } from "react";
import {
  CartesianGrid,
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
type ChartMode = "total_return" | "drawdown";
type StrategyKey = "COMBINED" | "MOMENTUM_ONLY" | "EQUAL_WEIGHT" | "VNINDEX";

const CHART_TABS: ReadonlyArray<{
  id: ChartMode;
  label: string;
  title: string;
}> = [
  {
    id: "total_return",
    label: "Tổng lợi nhuận",
    title:
      "Diễn biến Tổng lợi nhuận lũy kế (%) – COMBINED, MOMENTUM_ONLY, EQUAL_WEIGHT và VNINDEX",
  },
  {
    id: "drawdown",
    label: "Drawdown",
    title: "Diễn biến Drawdown (%) – Mức sụt giảm từ đỉnh",
  },
];

const STRATEGY_CONFIG: ReadonlyArray<{
  key: StrategyKey;
  label: string;
  color: string;
  dash: string | undefined;
}> = [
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
];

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

function setStrategyValue(
  row: ChartRow,
  strategy: string,
  val: number | undefined
) {
  if (val === undefined || !Number.isFinite(val)) return;
  if (strategy === "COMBINED") row.COMBINED = val;
  else if (strategy === "MOMENTUM_ONLY") row.MOMENTUM_ONLY = val;
  else if (strategy === "EQUAL_WEIGHT") row.EQUAL_WEIGHT = val;
  else if (strategy === "VNINDEX") row.VNINDEX = val;
}

export function NavDrawdownChart({
  navSeries,
  periodFilter,
}: {
  navSeries: NavSeriesItem[];
  periodFilter: PeriodFilter;
}) {
  const [chartMode, setChartMode] = useState<ChartMode>("total_return");
  const [visibleStrategies, setVisibleStrategies] = useState<
    Record<StrategyKey, boolean>
  >({
    COMBINED: true,
    MOMENTUM_ONLY: true,
    EQUAL_WEIGHT: true,
    VNINDEX: true,
  });

  const toggleStrategy = (key: StrategyKey) => {
    setVisibleStrategies((prev) => ({ ...prev, [key]: !prev[key] }));
  };

  const { rows, splitDate } = useMemo(() => {
    const filtered = navSeries.filter((item) => {
      if (periodFilter === "TRAIN") return isTrainSegment(item.segment);
      if (periodFilter === "TEST") return isTestSegment(item.segment);
      return true;
    });

    const byDate = new Map<string, ChartRow>();
    let firstTestDate: string | null = null;

    const grouped = new Map<string, NavSeriesItem[]>();
    for (const item of filtered) {
      if (isTestSegment(item.segment)) {
        if (!firstTestDate || item.date < firstTestDate) {
          firstTestDate = item.date;
        }
      }
      if (!byDate.has(item.date)) {
        byDate.set(item.date, { date: item.date, segment: item.segment });
      }
      const key = `${item.segment}__${item.strategy}`;
      const list = grouped.get(key);
      if (list) list.push(item);
      else grouped.set(key, [item]);
    }

    for (const items of Array.from(grouped.values())) {
      items.sort((a, b) => a.date.localeCompare(b.date));

      for (const item of items) {
        const row = byDate.get(item.date)!;
        const val =
          chartMode === "total_return"
            ? (item.nav - 1.0) * 100.0
            : (item.drawdown_pct ?? undefined);

        setStrategyValue(row, item.strategy, val);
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

  const activeTab =
    CHART_TABS.find((t) => t.id === chartMode) ?? CHART_TABS[0];

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-sm font-semibold text-slate-800">
          {activeTab.title}
        </h3>
        <div className="inline-flex flex-wrap rounded border border-slate-200 bg-slate-50 p-0.5">
          {CHART_TABS.map((tab) => (
            <button
              key={tab.id}
              type="button"
              onClick={() => setChartMode(tab.id)}
              className={`px-3 py-1 text-xs font-medium rounded transition-colors cursor-pointer ${
                chartMode === tab.id
                  ? "bg-blue-900 text-white"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {rows.length === 0 ? (
        <div className="h-[360px] flex items-center justify-center text-sm text-slate-400 border border-dashed border-slate-200 rounded">
          Không có dữ liệu chuỗi thời gian cho phân kỳ này.
        </div>
      ) : (
        <>
          <div className="h-[360px] w-full">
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
                  tickFormatter={(v: number) => `${v.toFixed(0)}%`}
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
                      ? `${formatDecimal(num, 2)}%`
                      : "N/A";
                    return [display, String(name ?? "")];
                  }}
                  labelFormatter={(label) => `Ngày: ${String(label ?? "")}`}
                />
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
                {STRATEGY_CONFIG.map((s) =>
                  visibleStrategies[s.key] ? (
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
                  ) : null
                )}
              </LineChart>
            </ResponsiveContainer>
          </div>

          <div className="flex flex-wrap items-center justify-center gap-2 pt-1 text-xs">
            {STRATEGY_CONFIG.map((s) => {
              const active = visibleStrategies[s.key];
              return (
                <button
                  key={s.key}
                  type="button"
                  onClick={() => toggleStrategy(s.key)}
                  title="Bấm để bật / tắt đường chiến lược"
                  className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full border transition-all cursor-pointer ${
                    active
                      ? "bg-white text-slate-800 border-slate-300 shadow-xs"
                      : "bg-slate-50 text-slate-400 border-slate-200 opacity-60 hover:opacity-100"
                  }`}
                >
                  <span
                    className="w-3 h-0.5 inline-block"
                    style={{ backgroundColor: s.color }}
                  />
                  <span className="font-medium">{s.label}</span>
                </button>
              );
            })}
          </div>
        </>
      )}
    </div>
  );
}
