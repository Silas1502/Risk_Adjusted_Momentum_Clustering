# DELTA — Phân cụm Động lượng Điều chỉnh theo Rủi ro & Chiến lược Đầu tư TTCK Việt Nam (2016–2025)

**DELTA** (*Risk-Adjusted Momentum Clustering*) là hệ thống nghiên cứu định lượng và ứng dụng web fullstack nhằm thu thập, chuẩn hóa dữ liệu thị trường – tài chính chuẩn **Point-in-Time (B-PIT)** cho toàn bộ **1.522 mã cổ phiếu** Việt Nam (HOSE, HNX, UPCoM) giai đoạn **2016–2025**, đối chuẩn các thuật toán phân cụm và kiểm chứng chiến lược đầu tư đa nhân tố không *look-ahead bias*.

---

## Mục lục

1. [Bối cảnh](#1-bối-cảnh)
2. [Mục tiêu đề tài](#2-mục-tiêu-đề-tài)
3. [Trình tự thực hiện (M1 → M2 → M3 → Web)](#3-trình-tự-thực-hiện-m1--m2--m3--web)
4. [Kết quả đạt được](#4-kết-quả-đạt-được)
5. [Link Web & Giao diện](#5-link-web--giao-diện)
6. [Cấu trúc thư mục & Cài đặt nhanh](#6-cấu-trúc-thư-mục--cài-đặt-nhanh)

---

## 1. Bối cảnh

- Thị trường chứng khoán Việt Nam có hơn 1.500 mã niêm yết/đăng ký giao dịch trên 3 sàn (**HOSE: 405**, **HNX: 299**, **UPCoM: 818**) với sự phân hóa rất lớn về thanh khoản, mức độ biến động và chất lượng nền tảng tài chính.
- Các chiến lược đầu tư theo động lượng (*momentum*) truyền thống thường dễ sụt giảm mạnh khi thị trường đảo chiều nếu không xét đến rủi ro đuôi trái (*downside risk*), sụt giảm tối đa (*max drawdown*) và tính thanh khoản.
- Trong nghiên cứu định lượng tài chính, việc dùng báo cáo tài chính (BCTC) theo ngày kết thúc kỳ dễ mắc lỗi **look-ahead bias** (dùng dữ liệu trước khi doanh nghiệp thực sự công bố). Vì vậy cần một pipeline tách bạch giữa dữ liệu thị trường theo tháng và BCTC quý theo đúng ngày công bố thực tế (`usable_from_date`).

---

## 2. Mục tiêu đề tài

1. **M1 — Xây dựng nền tảng dữ liệu chuẩn hóa (2015–2025):**
   - Thu thập giá giao dịch ngày và chỉ số `VNINDEX` chuẩn đơn vị VND/cổ phiếu (`C8 V2 Canonical`), dùng năm 2015 làm vùng đệm lookback 252 phiên.
   - Thu thập BCTC hợp nhất quý và ghép nối ngày công bố thông tin thực tế từ cổng 3 Sở GDCK để tạo bộ dữ liệu tài chính chuẩn **B-PIT** (*Binary Point-in-Time*).
2. **M2 — Đối chuẩn thuật toán phân cụm hai tầng:**
   - So sánh 28 cấu hình (`K-Means`, `PCA + K-Means`, `Ward`, `GMM` với $k \in [2..8]$) trên hai phân hệ độc lập: **Thị trường** (9 đặc trưng động lượng – rủi ro, 120 kỳ tháng) và **Tài chính B-PIT** (9 đặc trưng tài chính, 40 kỳ quý).
   - Chọn mô hình khả thi tối ưu bằng quy chuẩn hai tầng (*Two-Tier Hard Gate*: kích thước cụm nhỏ nhất $\ge 5\%$ và điểm quy chuẩn `CQS` kết hợp Silhouette & Davies-Bouldin).
3. **M3 — Kiểm chứng chiến lược & Triển khai Web Fullstack:**
   - Kết hợp nhóm dẫn dắt Thị trường $\cap$ Tài chính (`COMBINED`) bằng cơ chế *As-Of Join* (`usable_from_date <= decision_date`), tách biệt **Train (2016–2023)** và **Test ngoài mẫu (2024–2025)**, đối chứng với `MOMENTUM_ONLY`, `EQUAL_WEIGHT` và `VNINDEX`.
   - Xây dựng ứng dụng web đọc-chỉ (`Next.js` + `FastAPI` + `Supabase PostgreSQL`) giúp trực quan hóa phân cụm, kết quả backtest và tra cứu lịch sử từng cổ phiếu.

---

## 3. Trình tự thực hiện (M1 → M2 → M3 → Web)

![Trình tự thực hiện M1 → M2 → M3 → Web](Giao%20diện/Trình%20tự%20thực%20hiện.jpg)

| Giai đoạn | Nội dung thực hiện | Tệp thực thi chính |
|---|---|---|
| **M1 — Thu thập & Chuẩn hóa** | Thu thập giá daily DStock API, BCTC hợp nhất quý, ngày CBTT 3 Sở; chuẩn hóa `C8 V2 Canonical` và tính 9 đặc trưng thị trường (120 tháng) + 19 chỉ số tài chính B-PIT (40 quý). | `scripts/collect_dstock_market_prices.py`, `scripts/collect_dstock_financials.py`, `scripts/collect_exchange_disclosure_dates.py`, `scripts/build_dstock_c8_v2.py`, `scripts/build_quarterly_indicators.py`, `scripts/merge_and_build_gold_indicators.py` |
| **M2 — Phân cụm Thị trường** | Thực nghiệm 9 bước chuẩn hóa (log, winsorize, z-score, đối chuẩn 28 cấu hình, đánh giá độ ổn định `Temporal ARI`, profiling & xuất nhãn). | [notebooks/M2_market_clustering_2016_2025.ipynb](notebooks/M2_market_clustering_2016_2025.ipynb) |
| **M2 — Phân cụm Tài chính** | Thực nghiệm 9 bước chuẩn hóa trên 40 kỳ quý BCTC B-PIT (khử mùa vụ TTM/YoY, đối chuẩn 28 cấu hình, profiling & xuất nhãn). | [notebooks/M2_financial_clustering_2016_2025.ipynb](notebooks/M2_financial_clustering_2016_2025.ipynb) |
| **M3 — Backtest & Chiến lược** | Ghép cụm Thị trường $\cap$ Tài chính tại mỗi `decision_date` với điều kiện `usable_from_date <= decision_date`, xếp hạng 6 tiêu chí (`MC1–MC3`, `FC1–FC3`), chọn Top 30% và chạy backtest hàng tháng. | [notebooks/M3_backtest_2016_2025.ipynb](notebooks/M3_backtest_2016_2025.ipynb) |
| **Web M3-B — Triển khai** | Nạp kết quả đã chốt lên Supabase (`seed_data.py`), dựng API FastAPI read-only (`web/backend`) và giao diện Next.js 4 tab (`web/frontend`). | `web/database/seed_data.py`, `web/backend/app/main.py`, `web/frontend/src/app/` |

---

## 4. Kết quả đạt được

### 4.1. Kết quả đối chuẩn Phân cụm (M2)

- **Phân hệ Thị trường (120 kỳ tháng):** Mô hình **K-Means ($k = 3$)** được chọn với `CQS = 91.60` và kích thước cụm nhỏ nhất đạt `15.0%` (tách rõ nhóm dẫn dắt động lượng, nhóm trung tính/phòng thủ và nhóm rủi ro cao; các mã thiếu thanh khoản được gắn nhãn `ILLIQUID`).
- **Phân hệ Tài chính B-PIT (40 kỳ quý):** Mô hình **K-Means ($k = 2$)** được chọn với `CQS = 77.74` và kích thước cụm nhỏ nhất đạt `33.6%` (tách nhóm doanh nghiệp nền tảng tài chính tốt và nhóm nền tảng yếu).

### 4.2. Kết quả Backtest Chiến lược (M3)

Số liệu trích xuất từ `data/experiments/m3/canonical_run_2016_2025/m3_performance_metrics_train_test.csv`:

#### Giai đoạn Train (2016–2023 — 95 kỳ)

| Chiến lược | Tổng LN (%) | CAGR (%) | Độ biến động (%) | Max Drawdown (%) | Calmar Ratio | Tỷ lệ tháng dương (%) | Số CP TB |
|---|---:|---:|---:|---:|---:|---:|---:|
| **COMBINED** | 78.94 | 7.63 | 26.73 | -43.65 | 0.17 | 50.5 | 11.0 |
| **MOMENTUM_ONLY** | 343.06 | 20.69 | 21.46 | -37.40 | 0.55 | 65.3 | 200.8 |
| **EQUAL_WEIGHT** | 296.07 | 18.99 | 20.78 | -39.84 | 0.48 | 63.2 | 678.3 |
| **VNINDEX** | 109.36 | 9.78 | 21.36 | -43.15 | 0.23 | 68.4 | 1.0 |

#### Giai đoạn Test ngoài mẫu (2024–2025 — 22 kỳ)

| Chiến lược | Tổng LN (%) | CAGR (%) | Độ biến động (%) | Max Drawdown (%) | Calmar Ratio | Tỷ lệ tháng dương (%) | Số CP TB |
|---|---:|---:|---:|---:|---:|---:|---:|
| **COMBINED** | **112.29** | **50.77** | 24.09 | -15.60 | **3.25** | **68.2** | 11.0 |
| **MOMENTUM_ONLY** | 40.87 | 20.55 | 16.01 | -7.93 | 2.59 | 63.6 | 260.0 |
| **EQUAL_WEIGHT** | 28.80 | 14.80 | 13.82 | -7.47 | 1.98 | 63.6 | 868.5 |
| **VNINDEX** | 45.07 | 22.50 | 15.93 | -5.87 | 3.84 | 59.1 | 1.0 |

> **Nhận xét:** Trên tập kiểm thử ngoài mẫu **2024–2025**, chiến lược **COMBINED** (chọn lọc kép theo cả cụm dẫn dắt Thị trường và Tài chính B-PIT, danh mục cô đọng trung bình 11 mã/kỳ) đạt tổng lợi nhuận **112,29%** (CAGR **50,77%**), vượt trội đáng kể so với `VNINDEX` (45,07%), `MOMENTUM_ONLY` (40,87%) và `EQUAL_WEIGHT` (28,80%).

---

## 5. Link Web & Giao diện

| Thành phần | Liên kết |
|---|---|
| **Ứng dụng Web (Vercel)** | https://risk-adjusted-momentum-clustering.vercel.app |
| **Backend API (Render)** | https://risk-adjusted-momentum-clustering.onrender.com |
| **Swagger API Docs** | https://risk-adjusted-momentum-clustering.onrender.com/docs |
| **Health Check** | https://risk-adjusted-momentum-clustering.onrender.com/health |

> **Cơ chế chống ngủ (Render) & chống pause (Supabase):** Backend hỗ trợ cả `GET` và `HEAD /health` ([main.py](web/backend/app/main.py)), mỗi lần gọi sẽ thực hiện một truy vấn `SELECT` nhẹ vào bảng `run_manifests` trên Supabase. Chỉ cần cấu hình **UptimeRobot** hoặc **cron-job.org** ping `/health` mỗi **5–14 phút** để giữ Render Free không ngủ đông sau 15 phút và đồng thời giữ Supabase không bị `Paused` sau 7 ngày.

### Giao diện 4 phân hệ chính của DELTA

| Tổng quan | Phân cụm |
|---|---|
| ![Tổng quan](Giao%20diện/Tổng%20quan.png) | ![Phân cụm](Giao%20diện/Phân%20cụm.png) |
| **Backtest & Chiến lược** | **Tìm kiếm cổ phiếu** |
| ![Backtest](Giao%20diện/Backtest.png) | ![Tìm kiếm](Giao%20diện/Tìm%20kiếm.png) |

---

## 6. Cấu trúc thư mục & Cài đặt nhanh

### Cấu trúc thư mục

| Thư mục / Tệp | Vai trò |
|---|---|
| `src/delta_t1/` | Thư viện lõi Python (`ingestion`, `features`, `indicators`, `clustering`, `evaluation`, `experiments`, `backtest`, `m3`, `reporting`) |
| `scripts/` | Các script thu thập dữ liệu DStock/3 Sở, chuẩn hóa C8 V2 và tính chỉ số B-PIT |
| `notebooks/` | 3 Jupyter Notebook tái lập toàn bộ M2 Thị trường, M2 Tài chính B-PIT và M3 Backtest |
| `web/database/` | Schema SQL (`schema.sql`), RLS (`policies.sql`) và script nạp dữ liệu lên Supabase (`seed_data.py`) |
| `web/backend/` | FastAPI Read-Only Backend phục vụ dữ liệu qua Supabase + TTL cache + GZip |
| `web/frontend/` | Next.js 14+ (App Router, TypeScript, Tailwind CSS, Recharts) với 4 tab trực quan |
| `docs/` | Tài liệu đề bài, kế hoạch tổng thể M1–M3, kế hoạch Web M3-B, quyết định kiến trúc (`DECISIONS.md`) |
| `Giao diện/` | Ảnh chụp giao diện mẫu của 4 tab web |

### Chạy Web ở môi trường Local

1. **Khởi chạy Backend (FastAPI):**
   ```powershell
   cd web/backend
   pip install -r requirements.txt
   uvicorn app.main:app --reload --port 8000
   ```
   *(Cần cấu hình `SUPABASE_URL`, `SUPABASE_ANON_KEY` trong `.env` theo mẫu `web/backend/.env.example`.)*

2. **Khởi chạy Frontend (Next.js):**
   ```powershell
   cd web/frontend
   npm install
   npm run dev
   ```
   *(Cấu hình `NEXT_PUBLIC_API_URL=http://localhost:8000` trong `.env.local` theo mẫu `web/frontend/.env.local.example`, sau đó truy cập `http://localhost:3000`.)*

---

> **Lưu ý:** Toàn bộ số liệu và kết quả backtest trên hệ thống phục vụ mục đích **nghiên cứu định lượng**, không phải khuyến nghị mua/bán chứng khoán. Chi tiết nguyên tắc dữ liệu và kiến trúc xem thêm tại [AGENTS.md](AGENTS.md) và [docs/KE_HOACH_TONG_THE_M1_M2_M3_2016_2025.md](docs/KE_HOACH_TONG_THE_M1_M2_M3_2016_2025.md).
