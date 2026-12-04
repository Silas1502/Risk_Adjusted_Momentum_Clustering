"use client";

import { useState } from "react";

export default function ClusteringPage() {
  const [system, setSystem] = useState<"market" | "financial">("market");

  return (
    <div className="max-w-6xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div className="inline-flex rounded-md border border-slate-200 bg-white p-1">
          <button
            type="button"
            onClick={() => setSystem("market")}
            className={`px-4 py-1.5 text-sm font-medium rounded ${
              system === "market"
                ? "bg-blue-900 text-white"
                : "text-slate-700 hover:bg-slate-100"
            }`}
          >
            Thị trường (K-Means k=3)
          </button>
          <button
            type="button"
            onClick={() => setSystem("financial")}
            className={`px-4 py-1.5 text-sm font-medium rounded ${
              system === "financial"
                ? "bg-blue-900 text-white"
                : "text-slate-700 hover:bg-slate-100"
            }`}
          >
            Tài chính B-PIT (K-Means k=2)
          </button>
        </div>

        <div className="text-sm text-slate-600 bg-white border border-slate-200 rounded-md px-3 py-1.5">
          {system === "market"
            ? "Snapshot: Chọn kỳ tháng (as_of_date)"
            : "Snapshot: Chọn kỳ quý (usable_from_date)"}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 bg-white border border-slate-200 rounded-lg p-5 min-h-[320px] flex flex-col justify-between">
          <div>
            <h2 className="text-base font-semibold text-slate-900">
              Biểu đồ Phân cụm 2D (PC1 – PC2)
            </h2>
            <p className="text-xs text-slate-500 mt-1">
              Trục X: PC1 · Trục Y: PC2 (tổng hợp từ 9 đặc trưng chuẩn hóa T1)
            </p>
          </div>
          <div className="flex-1 flex items-center justify-center text-sm text-slate-400 border border-dashed border-slate-200 rounded mt-4">
            Kết nối API /clustering/{system} sau khi nạp Supabase để hiển thị
            Scatter Plot PC1–PC2.
          </div>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-5 space-y-3">
          <h2 className="text-base font-semibold text-slate-900">
            Tóm tắt snapshot
          </h2>
          <p className="text-sm text-slate-600">
            {system === "market"
              ? "Hiển thị tổng số mã, tỷ trọng 3 cụm (Dẫn dắt, Bình ổn, Tụt hậu) và tách riêng nhóm ILLIQUID."
              : "Hiển thị tổng số doanh nghiệp, tỷ trọng 2 cụm (Lành mạnh, Kém hiệu quả) và ngày usable_from_date."}
          </p>
        </div>
      </div>

      <div className="bg-white border border-slate-200 rounded-lg p-5">
        <h2 className="text-base font-semibold text-slate-900 mb-3">
          {system === "market"
            ? "Giải thích 9 đặc trưng Động lượng – Rủi ro (Phân hệ Thị trường)"
            : "Giải thích 9 đặc trưng & 19 chỉ số Tài chính B-PIT"}
        </h2>
        <p className="text-sm text-slate-600">
          {system === "market"
            ? "mom_21, mom_63, mom_126, mom_252, vol_63, downside_vol_63, mdd_126, beta_126, liquidity_21."
            : "roe_ttm, roa_ttm, gross_margin, net_margin, revenue_growth, profit_growth, debt_to_equity, current_ratio, asset_turnover."}
        </p>
      </div>
    </div>
  );
}
