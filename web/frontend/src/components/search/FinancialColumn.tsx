"use client";

import type { FinancialHistoryItem } from "@/types";
import {
  formatDecimal,
  formatPercent,
  formatQuarterLabel,
  formatSharesMillions,
  formatVndBillions,
  formatVndPerShare,
  getClusterMeta,
} from "@/lib/format";

interface IndicatorRow {
  key: string;
  desc: string;
  value: string;
  highlightPositive?: boolean;
}

export function FinancialColumn({
  history,
}: {
  history: FinancialHistoryItem[];
}) {
  const sortedAsc = [...history].sort((a, b) =>
    a.quarter_key.localeCompare(b.quarter_key)
  );
  const latest = sortedAsc.length > 0 ? sortedAsc[sortedAsc.length - 1] : null;
  const latestMeta = getClusterMeta(latest?.cluster_label);

  const groups: Array<{ title: string; rows: IndicatorRow[] }> = latest
    ? [
        {
          title: "Định giá & Quy mô",
          rows: [
            {
              key: "shares",
              desc: "Số CP lưu hành",
              value: formatSharesMillions(latest.shares),
            },
            {
              key: "bvps",
              desc: "Giá trị sổ sách/CP",
              value: formatVndPerShare(latest.bvps),
            },
            {
              key: "market_cap",
              desc: "Vốn hóa thị trường",
              value: formatVndBillions(latest.market_cap, "tỷ"),
            },
            {
              key: "eps_ttm",
              desc: "EPS 4 quý trượt",
              value: formatVndPerShare(latest.eps_ttm),
            },
            {
              key: "pe_ttm",
              desc: "P/E 4 quý trượt",
              value: formatDecimal(latest.pe_ttm, 2),
            },
            {
              key: "pb",
              desc: "Hệ số P/B",
              value: formatDecimal(latest.pb, 2),
            },
          ],
        },
        {
          title: "Hiệu quả sinh lời & Tăng trưởng",
          rows: [
            {
              key: "roe_ttm",
              desc: "ROE 4 quý trượt",
              value: formatPercent(latest.roe_ttm),
            },
            {
              key: "roa_ttm",
              desc: "ROA 4 quý trượt",
              value: formatPercent(latest.roa_ttm),
            },
            {
              key: "gross_margin",
              desc: "Biên LN gộp",
              value: formatPercent(latest.gross_margin),
            },
            {
              key: "net_margin",
              desc: "Biên LN ròng",
              value: formatPercent(latest.net_margin),
            },
            {
              key: "revenue_growth",
              desc: "Tăng trưởng DT YoY",
              value: formatPercent(latest.revenue_growth),
              highlightPositive: (latest.revenue_growth ?? 0) > 0,
            },
            {
              key: "profit_growth",
              desc: "Tăng trưởng LNST YoY",
              value: formatPercent(latest.profit_growth),
              highlightPositive: (latest.profit_growth ?? 0) > 0,
            },
          ],
        },
        {
          title: "Đòn bẩy & Điểm chất lượng",
          rows: [
            {
              key: "debt_to_equity",
              desc: "Nợ / VCSH",
              value: formatDecimal(latest.debt_to_equity, 2),
            },
            {
              key: "current_ratio",
              desc: "Thanh toán hiện hành",
              value: formatDecimal(latest.current_ratio, 2),
            },
            {
              key: "asset_turnover",
              desc: "Vòng quay tổng tài sản TTM",
              value: formatDecimal(latest.asset_turnover, 2),
            },
            {
              key: "cfo_to_ni",
              desc: "Chất lượng dòng tiền CFO/LNST",
              value: formatDecimal(latest.cfo_to_ni, 2),
            },
            {
              key: "f_score",
              desc: "Piotroski F-Score 0–9",
              value:
                latest.f_score !== null && latest.f_score !== undefined
                  ? latest.f_score.toFixed(0)
                  : "N/A",
              highlightPositive: (latest.f_score ?? 0) >= 6,
            },
            {
              key: "m_score",
              desc: "Beneish M-Score",
              value: formatDecimal(latest.m_score, 2),
            },
            {
              key: "z_score_dp",
              desc: "Altman Z-Score cải biên",
              value: formatDecimal(latest.z_score_dp, 2),
            },
          ],
        },
      ]
    : [];

  return (
    <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-4">
      <h2 className="text-base font-bold text-slate-900 border-b border-slate-200 pb-2.5 uppercase tracking-tight">
        THÔNG TIN TÀI CHÍNH B-PIT (Theo Quý)
      </h2>

      {!latest ? (
        <div className="text-sm text-slate-500 py-8 text-center border border-dashed border-slate-200 rounded">
          Không có dữ liệu tài chính B-PIT cho mã này.
        </div>
      ) : (
        <>
          <div
            className={`px-3.5 py-2.5 rounded-md border text-sm font-semibold flex flex-wrap items-center justify-between gap-2 ${latestMeta.badgeClass}`}
          >
            <span>
              Cụm hiện tại:{" "}
              {latest.cluster_id !== null && latest.cluster_id !== -1
                ? latestMeta.viLabel
                : latest.cluster_label || "Thiếu dữ liệu"}
            </span>
            <span className="font-mono text-xs">
              usable_from_date: {latest.usable_from_date ?? "N/A"}
            </span>
          </div>

          <div className="space-y-2">
            <div className="text-xs font-medium text-slate-700">
              Dòng thời gian cụm ({sortedAsc.length} quý:{" "}
              {sortedAsc[0].quarter_key.slice(0, 4)}–
              {latest.quarter_key.slice(0, 4)}, ngày công bố/usable)
            </div>
            <div className="flex w-full h-5 rounded overflow-hidden border border-slate-200 bg-slate-100">
              {sortedAsc.map((item) => {
                const hasCluster =
                  item.cluster_id !== null && item.cluster_id !== -1;
                const color = hasCluster
                  ? getClusterMeta(item.cluster_label).color
                  : "#94a3b8";
                return (
                  <div
                    key={item.quarter_key}
                    style={{ backgroundColor: color }}
                    className="flex-1 h-full border-r border-white/25 last:border-r-0"
                    title={`${item.quarter_key} (usable: ${
                      item.usable_from_date ?? "N/A"
                    }): ${item.cluster_label || "N/A"}`}
                  />
                );
              })}
            </div>
            <p className="text-[11px] italic text-slate-500">
              (Mỗi ô = 1 quý, usable &le; ngày công bố BCTC. Mới nhất:{" "}
              {formatQuarterLabel(latest.quarter_key)} usable:{" "}
              {latest.usable_from_date ?? "N/A"})
            </p>
          </div>

          <div className="overflow-x-auto border border-slate-200 rounded-md">
            <table className="w-full text-xs sm:text-sm text-left border-collapse">
              <thead>
                <tr className="bg-slate-50 border-b border-slate-200 text-slate-600">
                  <th className="py-2 px-3 font-semibold">Chỉ số</th>
                  <th className="py-2 px-3 font-semibold">Mô tả</th>
                  <th className="py-2 px-3 font-semibold text-right">
                    Giá trị ({formatQuarterLabel(latest.quarter_key)})
                  </th>
                </tr>
              </thead>
              <tbody>
                {groups.map((grp) => (
                  <GroupRows
                    key={grp.title}
                    title={grp.title}
                    rows={grp.rows}
                  />
                ))}
              </tbody>
            </table>
          </div>

          <p className="text-xs italic text-slate-500">
            Ghi chú: hiển thị <strong>N/A</strong> nếu thiếu dữ liệu, tuyệt đối
            không điền 0.
          </p>
        </>
      )}
    </section>
  );
}

function GroupRows({ title, rows }: { title: string; rows: IndicatorRow[] }) {
  return (
    <>
      <tr className="bg-blue-50/70 border-y border-slate-200">
        <td colSpan={3} className="py-1.5 px-3 font-semibold text-xs text-slate-800">
          {title}
        </td>
      </tr>
      {rows.map((r) => {
        const isNA = r.value === "N/A";
        return (
          <tr key={r.key} className="border-b border-slate-100 hover:bg-slate-50/70">
            <td className="py-1.5 px-3 font-mono text-xs text-slate-800 whitespace-nowrap">
              {r.key}
            </td>
            <td className="py-1.5 px-3 text-slate-600 text-xs">{r.desc}</td>
            <td
              className={`py-1.5 px-3 text-right font-mono text-xs font-semibold whitespace-nowrap ${
                isNA
                  ? "text-amber-700"
                  : r.highlightPositive
                  ? "text-emerald-700"
                  : "text-slate-900"
              }`}
            >
              {r.value}
            </td>
          </tr>
        );
      })}
    </>
  );
}
