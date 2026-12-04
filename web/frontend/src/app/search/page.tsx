"use client";

import { useState } from "react";

export default function SearchPage() {
  const [ticker, setTicker] = useState("FPT");

  return (
    <div className="max-w-6xl space-y-6">
      <div className="flex gap-2 bg-white border border-slate-200 rounded-lg p-3">
        <input
          type="text"
          value={ticker}
          onChange={(e) => setTicker(e.target.value.toUpperCase())}
          placeholder="Nhập mã cổ phiếu (VD: FPT, VCB, HPG)..."
          className="flex-1 px-3 py-2 text-sm border border-slate-200 rounded focus:outline-none focus:border-blue-900"
        />
        <button
          type="button"
          className="px-5 py-2 text-sm font-medium bg-blue-900 text-white rounded hover:bg-blue-800"
        >
          Tìm kiếm
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-3">
          <h2 className="text-base font-semibold text-slate-900 border-b border-slate-200 pb-2">
            THÔNG TIN THỊ TRƯỜNG (Theo Tháng — C8 V2)
          </h2>
          <p className="text-sm text-slate-500">
            Cụm hiện tại, timeline 120 tháng (2016–2025) và 9 đặc trưng động
            lượng–rủi ro của mã <strong>{ticker || "..."}</strong>.
          </p>
        </section>

        <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-3">
          <h2 className="text-base font-semibold text-slate-900 border-b border-slate-200 pb-2">
            THÔNG TIN TÀI CHÍNH B-PIT (Theo Quý — đủ 19 chỉ số)
          </h2>
          <p className="text-sm text-slate-500">
            Cụm hiện tại kèm usable_from_date, timeline 40 quý và bảng đầy đủ 19
            chỉ số tài chính quý (hiển thị N/A nếu thiếu dữ liệu, không điền 0).
          </p>
        </section>
      </div>
    </div>
  );
}
