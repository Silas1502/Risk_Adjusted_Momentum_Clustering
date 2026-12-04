"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV_ITEMS = [
  { href: "/", label: "Tổng quan" },
  { href: "/clustering", label: "Phân cụm" },
  { href: "/backtest", label: "Backtest & Chiến lược" },
  { href: "/search", label: "Tìm kiếm" },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-60 shrink-0 border-r border-slate-200 bg-white flex flex-col justify-between min-h-screen">
      <div>
        <div className="px-5 py-5 border-b border-slate-200">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded bg-blue-900 text-white flex items-center justify-center font-bold text-sm">
              DS
            </div>
            <div>
              <div className="font-bold text-slate-900 leading-tight">DStock</div>
              <div className="text-xs text-slate-500">
                Phân cụm &amp; Chiến lược TTCK VN
              </div>
            </div>
          </div>
        </div>

        <nav className="p-3 space-y-1">
          {NAV_ITEMS.map((item) => {
            const active =
              item.href === "/"
                ? pathname === "/"
                : pathname.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`block px-3.5 py-2.5 rounded-md text-sm font-medium transition-colors ${
                  active
                    ? "bg-blue-900 text-white"
                    : "text-slate-700 hover:bg-slate-100"
                }`}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>
      </div>

      <div className="p-4 border-t border-slate-200 text-xs text-slate-500 space-y-2">
        <div className="inline-block px-2 py-1 rounded bg-slate-100 text-slate-700 font-mono text-[11px]">
          M3_10Y_CANONICAL_2016_2025
        </div>
        <p className="leading-relaxed">
          Dữ liệu nghiên cứu định lượng — Không phải khuyến nghị mua/bán.
        </p>
      </div>
    </aside>
  );
}
