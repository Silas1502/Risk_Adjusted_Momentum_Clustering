"use client";

import Link from "next/link";
import type { BacktestTargetsResponse } from "@/types";
import {
  formatDecimal,
  formatPercent,
  formatVndBillions,
} from "@/lib/format";

export function TargetPortfolioTable({
  targets,
  selectedDate,
  onDateChange,
  loading,
}: {
  targets: BacktestTargetsResponse | null;
  selectedDate: string;
  onDateChange: (date: string) => void;
  loading: boolean;
}) {
  const availableDates = targets?.available_dates ?? [];
  const items = targets?.items ?? [];

  return (
    <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-3">
        <h2 className="text-base font-semibold text-slate-900">
          Chi tiết lựa chọn tại ngày quyết định
        </h2>

        <div className="flex flex-wrap items-center gap-3 text-xs">
          <div className="flex items-center gap-2">
            <label
              htmlFor="decision-date-select"
              className="text-slate-600 font-medium"
            >
              decision_date:
            </label>
            <select
              id="decision-date-select"
              value={selectedDate}
              onChange={(e) => onDateChange(e.target.value)}
              disabled={availableDates.length === 0}
              className="px-2.5 py-1.5 border border-slate-200 rounded bg-white text-slate-900 font-mono text-xs focus:outline-none focus:border-blue-900"
            >
              {availableDates.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </div>
          <span className="text-slate-500 hidden sm:inline">|</span>
          <span className="text-slate-600">
            Top 30% được chọn · Phí mua 0.15% / bán 0.25% · Tối thiểu 10 mã
          </span>
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-600">
        <span className="font-semibold text-slate-800">
          Top 30% kèm 6 chỉ số &amp; Ranking
        </span>
        {targets && (
          <span>
            Đã chọn:{" "}
            <strong className="text-slate-900">{targets.selected_count}</strong>{" "}
            / {targets.total_candidates} ứng viên
            {targets.segment ? ` (${targets.segment})` : ""}
          </span>
        )}
      </div>

      {loading ? (
        <div className="h-44 animate-pulse bg-slate-100 rounded" />
      ) : items.length === 0 ? (
        <div className="h-36 flex items-center justify-center text-sm text-slate-400 border border-dashed border-slate-200 rounded">
          Không có dữ liệu danh mục mục tiêu cho ngày {selectedDate || "..."}.
        </div>
      ) : (
        <div className="overflow-x-auto border border-slate-200 rounded-md">
          <table className="w-full text-xs sm:text-sm text-left border-collapse">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 text-slate-600">
                <th className="py-2.5 px-3 font-semibold">Rank</th>
                <th className="py-2.5 px-3 font-semibold">Mã CP</th>
                <th className="py-2.5 px-3 font-semibold">Nhóm</th>
                <th className="py-2.5 px-3 font-semibold text-right">
                  MC1: mom_126
                </th>
                <th className="py-2.5 px-3 font-semibold text-right">
                  MC2: downside_vol_63
                </th>
                <th className="py-2.5 px-3 font-semibold text-right">
                  MC3: liquidity_21
                </th>
                <th className="py-2.5 px-3 font-semibold text-right">
                  FC1: ROE
                </th>
                <th className="py-2.5 px-3 font-semibold text-right">
                  FC2: F-score
                </th>
                <th className="py-2.5 px-3 font-semibold text-right">
                  FC3: Z-score
                </th>
                <th className="py-2.5 px-3 font-semibold text-right">
                  Tỷ trọng %
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {items.map((row) => (
                <tr key={row.ticker} className="hover:bg-slate-50/70">
                  <td className="py-2 px-3 font-mono text-slate-700">
                    {row.rank}
                  </td>
                  <td className="py-2 px-3 font-semibold">
                    <Link
                      href={`/search?ticker=${encodeURIComponent(row.ticker)}`}
                      className="text-blue-700 hover:underline font-mono"
                    >
                      {row.ticker}
                    </Link>
                  </td>
                  <td className="py-2 px-3">
                    <span
                      className={`inline-block px-2 py-0.5 rounded text-[11px] font-medium ${
                        row.is_top_30
                          ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                          : "bg-slate-100 text-slate-600"
                      }`}
                    >
                      {row.is_top_30 ? "Top 30%" : row.status_flag || "Ứng viên"}
                    </span>
                  </td>
                  <td className="py-2 px-3 text-right font-mono text-slate-800">
                    {formatPercent(row.mc1_mom_126)}
                  </td>
                  <td className="py-2 px-3 text-right font-mono text-slate-800">
                    {formatPercent(row.mc2_downside_vol_63)}
                  </td>
                  <td className="py-2 px-3 text-right font-mono text-slate-800">
                    {formatVndBillions(row.mc3_liquidity_21, "tỷ")}
                  </td>
                  <td className="py-2 px-3 text-right font-mono text-slate-800">
                    {formatPercent(row.fc1_roe)}
                  </td>
                  <td className="py-2 px-3 text-right font-mono text-slate-800">
                    {row.fc2_f_score !== null && row.fc2_f_score !== undefined
                      ? row.fc2_f_score.toFixed(0)
                      : "N/A"}
                  </td>
                  <td className="py-2 px-3 text-right font-mono text-slate-800">
                    {formatDecimal(row.fc3_z_score, 2)}
                  </td>
                  <td className="py-2 px-3 text-right font-mono font-semibold text-slate-900">
                    {formatPercent(row.target_weight)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
