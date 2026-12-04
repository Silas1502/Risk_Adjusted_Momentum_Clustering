"use client";

const MARKET_GLOSSARY = [
  {
    code: "mom_21, mom_63, mom_126, mom_252",
    meaning: "Động lượng sinh lời giá 1, 3, 6, 12 tháng",
    unit: "Tỷ lệ % (21–252 phiên)",
  },
  {
    code: "vol_63",
    meaning: "Độ biến động lợi suất năm hóa",
    unit: "% / năm (63 phiên)",
  },
  {
    code: "downside_vol_63",
    meaning: "Biến động rủi ro chiều giảm (đuôi trái)",
    unit: "% / năm (63 phiên)",
  },
  {
    code: "mdd_126",
    meaning: "Mức sụt giảm tối đa từ đỉnh (Max Drawdown)",
    unit: "% (126 phiên)",
  },
  {
    code: "beta_126",
    meaning: "Độ nhạy rủi ro hệ thống so với VNINDEX",
    unit: "Hệ số (126 phiên)",
  },
  {
    code: "liquidity_21",
    meaning: "Giá trị giao dịch khớp lệnh bình quân",
    unit: "VND / ngày (21 phiên)",
  },
];

const FINANCIAL_GLOSSARY = [
  {
    code: "roe_ttm",
    meaning: "Tỷ suất sinh lời trên vốn chủ sở hữu 4 quý trượt (TTM)",
    unit: "Tỷ lệ % (TTM)",
  },
  {
    code: "roa_ttm",
    meaning: "Tỷ suất sinh lời trên tổng tài sản 4 quý trượt (TTM)",
    unit: "Tỷ lệ % (TTM)",
  },
  {
    code: "gross_margin",
    meaning: "Biên lợi nhuận gộp",
    unit: "Tỷ lệ % (TTM)",
  },
  {
    code: "net_margin",
    meaning: "Biên lợi nhuận ròng sau thuế",
    unit: "Tỷ lệ % (TTM)",
  },
  {
    code: "revenue_growth",
    meaning: "Tăng trưởng doanh thu thuần cùng kỳ (YoY)",
    unit: "Tỷ lệ % (YoY)",
  },
  {
    code: "profit_growth",
    meaning: "Tăng trưởng lợi nhuận sau thuế cùng kỳ (YoY)",
    unit: "Tỷ lệ % (YoY)",
  },
  {
    code: "debt_to_equity",
    meaning: "Hệ số đòn bẩy Tổng nợ / Vốn chủ sở hữu",
    unit: "Lần (x)",
  },
  {
    code: "current_ratio",
    meaning: "Hệ số khả năng thanh toán hiện hành (TSNH / NNH)",
    unit: "Lần (x)",
  },
  {
    code: "asset_turnover",
    meaning: "Vòng quay tổng tài sản (Doanh thu TTM / Tổng tài sản)",
    unit: "Vòng (x)",
  },
];

export function IndicatorGlossaryTable({
  system,
}: {
  system: "market" | "financial";
}) {
  const rows = system === "market" ? MARKET_GLOSSARY : FINANCIAL_GLOSSARY;

  return (
    <div className="bg-white border border-slate-200 rounded-lg p-5">
      <h2 className="text-base font-semibold text-slate-900 mb-3">
        {system === "market"
          ? "Giải thích 9 đặc trưng Động lượng – Rủi ro (Phân hệ Thị trường)"
          : "Giải thích 9 đặc trưng Tài chính B-PIT dùng cho phân cụm (K-Means k=2)"}
      </h2>

      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left border-collapse">
          <thead>
            <tr className="border-b border-slate-200 text-xs uppercase text-slate-500 bg-slate-50">
              <th className="py-2.5 px-3 font-semibold">Chỉ số</th>
              <th className="py-2.5 px-3 font-semibold">Ý nghĩa kinh tế</th>
              <th className="py-2.5 px-3 font-semibold">Đơn vị / Chu kỳ</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {rows.map((r) => (
              <tr key={r.code} className="hover:bg-slate-50/70">
                <td className="py-2.5 px-3 font-mono text-xs font-semibold text-slate-900 whitespace-nowrap">
                  {r.code}
                </td>
                <td className="py-2.5 px-3 text-slate-700">{r.meaning}</td>
                <td className="py-2.5 px-3 text-slate-600 whitespace-nowrap">
                  {r.unit}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <p className="mt-3 text-xs italic text-slate-500">
        {system === "market"
          ? "Khi chuyển sang nút \"Tài chính B-PIT (K-Means k=2)\", bảng tự động đổi sang 9 chỉ số tài chính."
          : "Các chỉ số tài chính được chốt theo ngày công bố thực tế (usable_from_date — Point-in-Time). Xem đầy đủ 19 chỉ số của từng mã tại Tab Tìm kiếm."}
      </p>
    </div>
  );
}
