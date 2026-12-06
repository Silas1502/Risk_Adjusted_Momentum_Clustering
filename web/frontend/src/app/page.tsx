"use client";

import { useCallback, useEffect, useState } from "react";
import { BarChart2, Calendar, Database, Layers } from "lucide-react";
import { api } from "@/services/api";
import type { OverviewResponse } from "@/types";
import { ErrorBanner, LoadingCard } from "@/components/ui/StateViews";

export default function OverviewPage() {
  const [data, setData] = useState<OverviewResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadOverview = useCallback(async (signal?: AbortSignal) => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.getOverview(signal);
      setData(res);
    } catch (err) {
      if ((err as Error).name === "AbortError") return;
      setError(
        err instanceof Error
          ? err.message
          : "Không thể kết nối tới Backend API /overview."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    void loadOverview(controller.signal);
    return () => controller.abort();
  }, [loadOverview]);

  if (loading) {
    return (
      <div className="max-w-[1440px] w-full space-y-6">
        <LoadingCard rows={3} heightClass="h-36" />
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <LoadingCard rows={2} heightClass="h-28" />
          <LoadingCard rows={2} heightClass="h-28" />
          <LoadingCard rows={2} heightClass="h-28" />
          <LoadingCard rows={2} heightClass="h-28" />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <LoadingCard rows={4} heightClass="h-48" />
          <LoadingCard rows={4} heightClass="h-48" />
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="max-w-[1440px] w-full space-y-6">
        <ErrorBanner
          title="Không thể tải dữ liệu Tổng quan (/overview)"
          message={
            error ||
            "Backend API chưa sẵn sàng hoặc chưa cấu hình NEXT_PUBLIC_API_URL."
          }
          onRetry={() => void loadOverview()}
        />
      </div>
    );
  }

  const hose = data.exchanges?.HOSE ?? 0;
  const hnx = data.exchanges?.HNX ?? 0;
  const upcom = data.exchanges?.UPCoM ?? 0;

  return (
    <div className="max-w-[1440px] w-full space-y-6">
      <section className="bg-white border border-slate-200 rounded-lg p-6">
        <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
          <span className="inline-flex items-center px-2.5 py-0.5 rounded text-xs font-mono bg-slate-100 text-slate-700 border border-slate-200">
            Run: {data.run_version}
          </span>
          <span className="text-xs text-slate-500">
            Chế độ chỉ đọc (Read-only serving)
          </span>
        </div>
        <h1 className="text-2xl font-bold text-slate-900 leading-snug">
          Tổng quan Hệ thống Phân cụm động lượng điều chỉnh rủi ro cho thị trường
          chứng khoán Việt Nam &amp; Chiến lược Đầu tư (2016–2025)
        </h1>
        <p className="mt-2.5 text-sm text-slate-600 leading-relaxed">
          Nền tảng trực quan hóa kết quả nghiên cứu định lượng khép kín từ thu
          thập dữ liệu (M1), đối chuẩn phân cụm độc lập Thị trường &amp; Tài
          chính (M2) đến kiểm chứng danh mục giao thoa (M3). Giao diện vận hành
          ở chế độ chỉ đọc từ bộ dữ liệu đã khóa.
        </p>
      </section>

      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <div className="flex items-center gap-2 text-xs font-medium text-slate-500">
            <BarChart2 className="w-4 h-4 text-emerald-700" />
            <span>Vũ trụ cổ phiếu</span>
          </div>
          <div className="mt-2.5 text-2xl font-bold text-emerald-700">
            {data.total_tickers.toLocaleString("vi-VN")} mã
          </div>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <div className="flex items-center gap-2 text-xs font-medium text-slate-500">
            <Layers className="w-4 h-4 text-blue-700" />
            <span>Phạm vi sàn</span>
          </div>
          <div className="mt-2.5 text-base font-semibold text-blue-700 leading-snug">
            HOSE ({hose}) · HNX ({hnx}) · UPCoM ({upcom})
          </div>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <div className="flex items-center gap-2 text-xs font-medium text-slate-500">
            <Calendar className="w-4 h-4 text-amber-600" />
            <span>Giai đoạn</span>
          </div>
          <div className="mt-2.5 text-base font-semibold text-amber-700 leading-snug">
            {data.period}
          </div>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-4">
          <div className="flex items-center gap-2 text-xs font-medium text-slate-500">
            <Database className="w-4 h-4 text-emerald-800" />
            <span>Hai luồng dữ liệu</span>
          </div>
          <div className="mt-2.5 text-sm font-semibold text-emerald-800 leading-snug">
            {data.market_periods} kỳ tháng (Thị trường) &amp;{" "}
            {data.financial_periods} kỳ quý (Tài chính B-PIT)
          </div>
        </div>
      </section>

      <section className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-white border border-slate-200 rounded-lg p-5 space-y-3">
          <h2 className="text-base font-semibold text-slate-900 border-b border-slate-100 pb-2">
            Mục đích Phân cụm (M2)
          </h2>
          <p className="text-sm text-slate-600">
            Tách nhóm cổ phiếu độc lập theo hai góc nhìn:
          </p>
          <ul className="text-sm text-slate-700 list-disc pl-5 space-y-2 leading-relaxed">
            <li>
              <strong>Phân hệ Thị trường (K-Means k=3):</strong> Phân loại theo
              động lượng và rủi ro thành 3 cụm: <em>Dẫn dắt</em>,{" "}
              <em>Bình ổn</em>, <em>Tụt hậu</em> (nhóm <code>ILLIQUID</code>{" "}
              được tách riêng).
            </li>
            <li>
              <strong>Phân hệ Tài chính B-PIT (K-Means k=2):</strong> Sàng lọc
              sức khỏe doanh nghiệp theo dữ liệu công bố thực tế (Point-in-Time)
              thành 2 cụm: <em>Lành mạnh</em> và <em>Kém hiệu quả</em>.
            </li>
          </ul>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-5 space-y-3">
          <h2 className="text-base font-semibold text-slate-900 border-b border-slate-100 pb-2">
            Mục đích Backtest (M3)
          </h2>
          <p className="text-sm text-slate-600 leading-relaxed">
            Kiểm chứng hiệu quả chiến lược <strong>COMBINED</strong> (giao thoa
            cụm <em>Dẫn dắt</em> Thị trường &cap; cụm <em>Lành mạnh</em> Tài
            chính) bằng cơ chế tái cân bằng hàng tháng, so sánh độc lập trên tập{" "}
            <strong>Train (2016–2023)</strong> và ngoài mẫu{" "}
            <strong>Test (2024–2025)</strong> với{" "}
            <strong>MOMENTUM_ONLY</strong>, <strong>EQUAL_WEIGHT</strong> và{" "}
            <strong>VNINDEX</strong>.
          </p>
          <div className="pt-1 text-xs text-slate-500 border-t border-slate-100">
            Quy tắc chuẩn hóa: Top 30% theo 6 tiêu chí xếp hạng (MC1–3, FC1–3) ·
            Phí mua 0.15% / bán 0.25% · Tối thiểu 10 mã.
          </div>
        </div>
      </section>
    </div>
  );
}
