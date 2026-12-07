"use client";

import { useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BarChart3,
  Home,
  Layers,
  Menu,
  Search,
  TrendingUp,
  X,
} from "lucide-react";

const NAV_ITEMS = [
  { href: "/", label: "Tổng quan", icon: Home },
  { href: "/clustering", label: "Phân cụm", icon: Layers },
  { href: "/backtest", label: "Backtest & Chiến lược", icon: TrendingUp },
  { href: "/search", label: "Tìm kiếm", icon: Search },
];

function SidebarContent({ onNavigate }: { onNavigate?: () => void }) {
  const pathname = usePathname();

  return (
    <div className="flex flex-col justify-between h-full">
      <div>
        <div className="px-5 py-5 border-b border-slate-200">
          <Link
            href="/"
            onClick={onNavigate}
            className="flex items-center gap-3"
          >
            <div className="w-9 h-9 rounded-lg bg-blue-900 text-white flex items-center justify-center shrink-0">
              <BarChart3 className="w-5 h-5" />
            </div>
            <div>
              <div className="font-bold text-lg text-slate-900 leading-tight">
                DELTA
              </div>
              <div className="text-[11px] text-slate-500 leading-tight mt-0.5">
                Phân cụm &amp; Chiến lược TTCK VN
              </div>
            </div>
          </Link>
        </div>

        <nav className="p-3 space-y-1">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active =
              item.href === "/"
                ? pathname === "/"
                : pathname.startsWith(item.href);
            return (
              <Link
                key={item.href}
                href={item.href}
                onClick={onNavigate}
                className={`flex items-center gap-3 px-3.5 py-2.5 rounded-md text-sm font-medium transition-colors ${
                  active
                    ? "bg-blue-900 text-white"
                    : "text-slate-700 hover:bg-slate-100"
                }`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>
      </div>

      <div className="p-4 border-t border-slate-200 text-xs text-slate-500 space-y-2">
        <div
          title="Run ID: M3_10Y_CANONICAL_2016_2025"
          className="inline-block px-2.5 py-1 rounded bg-slate-100 text-slate-700 font-medium text-[11px]"
        >
          Kỳ dữ liệu: 2016 – 2025
        </div>
        <p className="italic leading-relaxed text-[11px] text-slate-500">
          Dữ liệu nghiên cứu định lượng — Không phải khuyến nghị mua/bán.
        </p>
      </div>
    </div>
  );
}

export function Sidebar() {
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <>
      {/* Mobile top bar */}
      <header className="md:hidden sticky top-0 z-30 flex items-center justify-between px-4 py-3 bg-white border-b border-slate-200">
        <Link href="/" className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-blue-900 text-white flex items-center justify-center">
            <BarChart3 className="w-4 h-4" />
          </div>
          <div>
            <div className="font-bold text-base text-slate-900 leading-tight">
              DELTA
            </div>
            <div className="text-[11px] text-slate-500 leading-tight">
              Phân cụm &amp; Chiến lược TTCK VN
            </div>
          </div>
        </Link>
        <button
          type="button"
          onClick={() => setMobileOpen(true)}
          aria-label="Mở menu điều hướng"
          className="p-2 rounded-md border border-slate-200 text-slate-700 hover:bg-slate-100"
        >
          <Menu className="w-5 h-5" />
        </button>
      </header>

      {/* Mobile slide-over drawer */}
      {mobileOpen && (
        <div className="md:hidden fixed inset-0 z-40 flex">
          <div
            className="fixed inset-0 bg-slate-900/40"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative z-50 w-64 max-w-[80vw] bg-white border-r border-slate-200 h-full flex flex-col">
            <button
              type="button"
              onClick={() => setMobileOpen(false)}
              aria-label="Đóng menu điều hướng"
              className="absolute top-4 right-3 p-1.5 rounded-md text-slate-500 hover:bg-slate-100"
            >
              <X className="w-4 h-4" />
            </button>
            <SidebarContent onNavigate={() => setMobileOpen(false)} />
          </aside>
        </div>
      )}

      {/* Desktop fixed left sidebar */}
      <aside className="hidden md:flex w-60 shrink-0 border-r border-slate-200 bg-white flex-col sticky top-0 h-screen">
        <SidebarContent />
      </aside>
    </>
  );
}
