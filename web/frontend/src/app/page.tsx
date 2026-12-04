export default function OverviewPage() {
  return (
    <div className="max-w-6xl space-y-6">
      <section className="bg-white border border-slate-200 rounded-lg p-6">
        <h1 className="text-2xl font-bold text-slate-900">
          Tổng quan Hệ thống Phân cụm động lượng điều chỉnh rủi ro &amp; Chiến
          lược Đầu tư (2016–2025)
        </h1>
        <p className="mt-2 text-sm text-slate-600 leading-relaxed">
          Nền tảng trực quan hóa kết quả nghiên cứu định lượng khép kín từ thu
          thập dữ liệu (M1), đối chuẩn phân cụm độc lập Thị trường &amp; Tài
          chính (M2) đến kiểm chứng danh mục giao thoa (M3). Giao diện vận hành
          ở chế độ chỉ đọc từ bộ dữ liệu đã khóa.
        </p>
      </section>

      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <div className="text-xs font-medium text-slate-500">
            Vũ trụ cổ phiếu
          </div>
          <div className="mt-2 text-2xl font-bold text-emerald-700">
            1.522 mã
          </div>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <div className="text-xs font-medium text-slate-500">Phạm vi sàn</div>
          <div className="mt-2 text-base font-semibold text-blue-700">
            HOSE (405) · HNX (299) · UPCoM (818)
          </div>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <div className="text-xs font-medium text-slate-500">Giai đoạn</div>
          <div className="mt-2 text-base font-semibold text-amber-700">
            10 năm (2016–2025) + 2015 đệm
          </div>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <div className="text-xs font-medium text-slate-500">
            Hai luồng dữ liệu
          </div>
          <div className="mt-2 text-sm font-semibold text-emerald-800">
            120 kỳ tháng (Thị trường) &amp; 40 kỳ quý (Tài chính B-PIT)
          </div>
        </div>
      </section>

      <section className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-white border border-slate-200 rounded-lg p-5 space-y-2">
          <h2 className="text-base font-semibold text-slate-900">
            Mục đích Phân cụm (M2)
          </h2>
          <p className="text-sm text-slate-600">
            Tách nhóm cổ phiếu độc lập theo hai góc nhìn:
          </p>
          <ul className="text-sm text-slate-700 list-disc pl-5 space-y-1.5">
            <li>
              <strong>Phân hệ Thị trường (K-Means k=3):</strong> Phân loại theo
              động lượng và rủi ro thành 3 cụm: Dẫn dắt, Bình ổn, Tụt hậu.
            </li>
            <li>
              <strong>Phân hệ Tài chính B-PIT (K-Means k=2):</strong> Sàng lọc
              sức khỏe doanh nghiệp theo dữ liệu công bố thực tế thành 2 cụm:
              Lành mạnh và Kém hiệu quả.
            </li>
          </ul>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-5 space-y-2">
          <h2 className="text-base font-semibold text-slate-900">
            Mục đích Backtest (M3)
          </h2>
          <p className="text-sm text-slate-600 leading-relaxed">
            Kiểm chứng hiệu quả chiến lược <strong>COMBINED</strong> (giao thoa
            cụm Dẫn dắt Thị trường &cap; cụm Lành mạnh Tài chính) bằng cơ chế
            tái cân bằng hàng tháng, so sánh độc lập trên tập Train
            (2016–2023) và ngoài mẫu Test (2024–2025) với{" "}
            <strong>MOMENTUM_ONLY</strong>, <strong>EQUAL_WEIGHT</strong> và{" "}
            <strong>VNINDEX</strong>.
          </p>
        </div>
      </section>
    </div>
  );
}
