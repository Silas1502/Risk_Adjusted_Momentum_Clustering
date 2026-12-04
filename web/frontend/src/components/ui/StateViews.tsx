"use client";

import { AlertCircle, RefreshCw } from "lucide-react";

export function LoadingCard({
  rows = 4,
  heightClass = "h-48",
}: {
  rows?: number;
  heightClass?: string;
}) {
  return (
    <div
      className={`bg-white border border-slate-200 rounded-lg p-5 animate-pulse space-y-3 ${heightClass}`}
    >
      <div className="h-4 w-1/3 bg-slate-200 rounded" />
      <div className="space-y-2 pt-2">
        {Array.from({ length: rows }).map((_, i) => (
          <div
            key={i}
            className="h-3 bg-slate-100 rounded"
            style={{ width: `${88 - i * 10}%` }}
          />
        ))}
      </div>
    </div>
  );
}

export function ErrorBanner({
  title = "Không thể tải dữ liệu từ Backend API",
  message,
  onRetry,
}: {
  title?: string;
  message: string;
  onRetry?: () => void;
}) {
  return (
    <div className="bg-white border border-red-200 rounded-lg p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div className="flex items-start gap-3">
        <AlertCircle className="w-5 h-5 text-red-600 shrink-0 mt-0.5" />
        <div className="space-y-1">
          <h3 className="text-sm font-semibold text-red-900">{title}</h3>
          <p className="text-xs text-red-700 leading-relaxed">{message}</p>
        </div>
      </div>
      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-medium text-white bg-blue-900 rounded-md hover:bg-blue-800 shrink-0 self-start sm:self-center"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          Thử lại
        </button>
      )}
    </div>
  );
}
