"use client";

import type { MarketHistoryItem } from "@/types";
import {
  formatDecimal,
  formatPercent,
  formatVndBillions,
  getClusterMeta,
} from "@/lib/format";

export function MarketColumn({
  history,
}: {
  history: MarketHistoryItem[];
}) {
  const sortedAsc = [...history].sort((a, b) =>
    a.as_of_date.localeCompare(b.as_of_date)
  );
  const latest = sortedAsc.length > 0 ? sortedAsc[sortedAsc.length - 1] : null;
  const latestMeta = getClusterMeta(
    latest?.is_liquid === false ? "ILLIQUID" : latest?.cluster_label
  );

  const features = [
    {
      key: "mom_21",
      value: formatPercent(latest?.mom_21),
      highlightPositive: (latest?.mom_21 ?? 0) > 0,
    },
    {
      key: "mom_63",
      value: formatPercent(latest?.mom_63),
      highlightPositive: (latest?.mom_63 ?? 0) > 0,
    },
    {
      key: "mom_126",
      value: formatPercent(latest?.mom_126),
      highlightPositive: (latest?.mom_126 ?? 0) > 0,
    },
    {
      key: "mom_252",
      value: formatPercent(latest?.mom_252),
      highlightPositive: (latest?.mom_252 ?? 0) > 0,
    },
    {
      key: "vol_63",
      value: formatPercent(latest?.vol_63),
      highlightPositive: false,
    },
    {
      key: "downside_vol_63",
      value: formatPercent(latest?.downside_vol_63),
      highlightPositive: false,
    },
    {
      key: "mdd_126",
      value: formatPercent(latest?.mdd_126),
      highlightPositive: false,
    },
    {
      key: "beta_126",
      value: formatDecimal(latest?.beta_126, 2),
      highlightPositive: false,
    },
    {
      key: "liquidity_21",
      value: formatVndBillions(latest?.liquidity_21, "tỷ/ngày"),
      highlightPositive: false,
    },
  ];

  return (
    <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-4">
      <h2 className="text-base font-bold text-slate-900 border-b border-slate-200 pb-2.5 uppercase tracking-tight">
        THÔNG TIN THỊ TRƯỜNG (Theo Tháng — C8 V2)
      </h2>

      {!latest ? (
        <div className="text-sm text-slate-500 py-8 text-center border border-dashed border-slate-200 rounded">
          Không có dữ liệu thị trường cho mã này.
        </div>
      ) : (
        <>
          <div
            className={`px-3.5 py-2.5 rounded-md border text-sm font-semibold ${latestMeta.badgeClass}`}
          >
            Cụm hiện tại:{" "}
            {latest.is_liquid ? latestMeta.viLabel : "ILLIQUID (Thanh khoản thấp)"}
          </div>

          <div className="space-y-2">
            <div className="text-xs font-medium text-slate-700">
              Dòng thời gian cụm ({sortedAsc.length} tháng:{" "}
              {sortedAsc[0].as_of_date.slice(0, 4)}–
              {latest.as_of_date.slice(0, 4)})
            </div>
            <div className="flex w-full h-5 rounded overflow-hidden border border-slate-200 bg-slate-100">
              {sortedAsc.map((item) => {
                const color = item.is_liquid
                  ? getClusterMeta(item.cluster_label).color
                  : "#94a3b8";
                const label = item.is_liquid
                  ? item.cluster_label || "N/A"
                  : "ILLIQUID";
                return (
                  <div
                    key={item.as_of_date}
                    style={{ backgroundColor: color }}
                    className="flex-1 h-full border-r border-white/20 last:border-r-0"
                    title={`${item.as_of_date}: ${label}`}
                  />
                );
              })}
            </div>
            <div className="flex flex-wrap items-center gap-4 text-[11px] text-slate-600 pt-0.5">
              <span className="inline-flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-sm bg-[#15803d]" />
                Dẫn dắt
              </span>
              <span className="inline-flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-sm bg-[#2563eb]" />
                Bình ổn
              </span>
              <span className="inline-flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-sm bg-[#c2410c]" />
                Tụt hậu
              </span>
              <span className="inline-flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-sm bg-slate-400" />
                ILLIQUID
              </span>
            </div>
          </div>

          <div className="overflow-x-auto border border-slate-200 rounded-md">
            <table className="w-full text-xs sm:text-sm text-left border-collapse">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-200 text-slate-600">
                  <th className="py-2 px-3 font-semibold">
                    Chỉ số (Thị trường)
                  </th>
                  <th className="py-2 px-3 font-semibold text-right">
                    Giá trị mới nhất ({latest.as_of_date.slice(0, 7)})
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {features.map((f) => {
                  const isNA = f.value === "N/A";
                  return (
                    <tr key={f.key} className="hover:bg-slate-50/70">
                      <td className="py-2 px-3 font-mono text-xs text-slate-800">
                        {f.key}
                      </td>
                      <td
                        className={`py-2 px-3 text-right font-mono font-semibold ${
                          isNA
                            ? "text-amber-700"
                            : f.highlightPositive
                            ? "text-emerald-700"
                            : "text-slate-900"
                        }`}
                      >
                        {f.value}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </>
      )}
    </section>
  );
}
