import type { Metadata } from "next";
import "./globals.css";
import { Sidebar } from "@/components/layout/Sidebar";

export const metadata: Metadata = {
  title: {
    default: "DELTA — Phân cụm & Chiến lược TTCK VN",
    template: "%s | Delta",
  },
  description:
    "Hệ thống phân cụm động lượng điều chỉnh rủi ro & kiểm chứng chiến lược TTCK Việt Nam",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="vi">
      <body className="min-h-screen flex flex-col md:flex-row bg-[#F8FAFC] text-[#0F172A] antialiased">
        <Sidebar />
        <main className="flex-1 p-4 sm:p-6 md:p-8 overflow-x-hidden">
          {children}
        </main>
      </body>
    </html>
  );
}
