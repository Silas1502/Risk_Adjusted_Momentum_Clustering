export default function BacktestPage() {
  return (
    <div className="max-w-6xl space-y-6">
      <header>
        <h1 className="text-xl font-bold text-slate-900">
          Backtest &amp; Chiến lược DStock M1–M2–M3 (2016–2025)
        </h1>
        <p className="text-sm text-slate-600 mt-1">
          Đánh giá hiệu quả các chiến lược (COMBINED, MOMENTUM_ONLY,
          EQUAL_WEIGHT) so với VNINDEX trên hai phân kỳ Train (2016–2023) và
          Test (2024–2025).
        </p>
      </header>

      <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-4">
        <h2 className="text-base font-semibold text-slate-900">
          Kết quả Backtest 10 năm (NAV &amp; Bảng hiệu năng — không dùng Sharpe
          Ratio)
        </h2>
        <div className="h-56 flex items-center justify-center text-sm text-slate-400 border border-dashed border-slate-200 rounded">
          Kết nối API /backtest/summary để hiển thị biểu đồ NAV và bảng chỉ số
          hiệu năng.
        </div>
      </section>

      <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-base font-semibold text-slate-900">
            Chi tiết lựa chọn tại ngày quyết định (decision_date)
          </h2>
          <span className="text-xs text-slate-500">
            Top 30% được chọn · Phí mua 0.15% / bán 0.25% · Tối thiểu 10 mã
          </span>
        </div>
        <div className="h-40 flex items-center justify-center text-sm text-slate-400 border border-dashed border-slate-200 rounded">
          Kết nối API /backtest/targets để chọn decision_date và xem bảng Top
          30% kèm 6 chỉ số (MC1–3, FC1–3) &amp; Ranking.
        </div>
      </section>
    </div>
  );
}
