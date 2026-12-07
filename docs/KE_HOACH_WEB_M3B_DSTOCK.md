# 📋 KẾ HOẠCH TRIỂN KHAI WEB FULLSTACK: DStock M1–M2–M3 (2016–2025)

> **Dự án:** DELTA — Phân cụm động lượng & Chiến lược đầu tư TTCK Việt Nam (2016–2025)  
> **Run chuẩn hóa:** `M3_10Y_CANONICAL_2016_2025`  
> **Tài liệu gốc đối chiếu:** [KE_HOACH_TONG_THE_M1_M2_M3_2016_2025.md](./KE_HOACH_TONG_THE_M1_M2_M3_2016_2025.md)

---

## Mục lục

1. [Tổng quan hệ thống Web (M3-B)](#1-tổng-quan-hệ-thống-web-m3-b)
2. [Yêu cầu kỹ thuật & Kiến trúc](#2-yêu-cầu-kỹ-thuật--kiến-trúc)
3. [Cấu trúc thư mục `web/`](#3-cấu-trúc-thư-mục-web)
4. [Thiết kế Database (Supabase PostgreSQL)](#4-thiết-kế-database-supabase-postgresql)
5. [Thiết kế Backend API (FastAPI Read-Only)](#5-thiết-kế-backend-api-fastapi-read-only)
6. [Thiết kế Frontend (Next.js 14+ — Sidebar dọc 4 Tab)](#6-thiết-kế-frontend-nextjs-14--sidebar-dọc-4-tab)
7. [Kế hoạch Deployment (Vercel + Render + Supabase)](#7-kế-hoạch-deployment-vercel--render--supabase)
8. [Checklist nghiệm thu M3-B](#8-checklist-nghiệm-thu-m3-b)

---

## 1. Tổng quan hệ thống Web (M3-B)

### Mô tả dự án

Xây dựng ứng dụng web **fullstack** cho phân hệ hiển thị **M3-B (Dashboard / Product Layer)** của hệ thống **DStock M1–M2–M3 (2016–2025)**. Website trình bày trực quan kết quả nghiên cứu định lượng trên **1.522 mã cổ phiếu** thuộc 3 sàn **HOSE (405), HNX (299), UPCoM (818)** qua hai luồng dữ liệu độc lập (**Thị trường C8 V2 — 120 kỳ tháng** và **Tài chính B-PIT — 40 kỳ quý**) cùng kết quả kiểm chứng danh mục **M3 Backtest** tách biệt **Train (2016–2023)** và **Test (2024–2025)**.

### Nguyên tắc bắt buộc của tầng Web

- **Chỉ đọc (Read-only serving):** Backend và Frontend chỉ đọc dữ liệu đã được pipeline M1–M2–M3 tính toán, xác minh và khóa trong `manifest.json`. Không fit lại mô hình K-Means, không tính lại feature/PIT trên web.
- **Tách bạch 2 hệ phân cụm:** Thị trường (`K-Means k=3`, cập nhật theo tháng `as_of_date`) và Tài chính B-PIT (`K-Means k=2`, cập nhật theo quý, mỗi mã có `usable_from_date` riêng theo ngày công bố thực tế) luôn được hiển thị đúng tần suất thời gian riêng biệt.
- **Trung thực dữ liệu thiếu:** Giá trị thiếu hoặc trạng thái `ILLIQUID`, `STALE` hiển thị rõ `N/A` / badge trạng thái, tuyệt đối không forward-fill hay biến thành `0`.
- **Chuẩn báo cáo M3:** Không hiển thị **Sharpe Ratio** trong các bảng hiệu năng Development/Holdout (sử dụng Tổng LN, CAGR, Độ biến động, Max Drawdown, Calmar Ratio, Tỷ lệ tháng dương, Số CP TB).
- **Không khuyến nghị đầu tư:** Hiển thị nhãn lưu ý đây là kết quả nghiên cứu định lượng, không phải khuyến nghị mua/bán.

---

## 2. Yêu cầu kỹ thuật & Kiến trúc

### 2.1. Tech Stack

| Layer | Công nghệ | Hosting / Lưu trữ |
|-------|-----------|-------------------|
| **Data & Models (Offline M1–M3)** | Python (`scripts/`, `notebooks/`), `.parquet`, `.json`, `.joblib` | Local / GitHub (`data/clustering/`, `data/experiments/m3/`) |
| **Database (Serving DB)** | PostgreSQL (Read-only cho Web) | **Supabase** |
| **Backend API** | FastAPI (Python 3.10+, Pydantic, `supabase` / `psycopg`) | **Render.com** |
| **Frontend** | Next.js 14+ (App Router, TypeScript, Tailwind CSS, Recharts) | **Vercel** |
| **Version Control** | Git + GitHub | GitHub |

### 2.2. Kiến trúc luồng dữ liệu

```text
[Offline Pipeline M1 -> M2 -> M3]
  scripts/ & notebooks/ (.parquet, .json, .csv, manifest.json)
        │
        ▼ (Script seed_data.py chạy 1 lần mỗi kỳ chốt dữ liệu)
┌────────────────────┐      ┌─────────────────────┐      ┌────────────────────┐
│   Supabase DB      │◀─────│   FastAPI Backend   │◀─────│  Next.js Frontend  │
│   (PostgreSQL)     │─────▶│   (Render - Read)   │─────▶│  (Vercel - 4 Tabs) │
└────────────────────┘      └─────────────────────┘      └────────────────────┘
  • market_snapshots          • GET /health                • Tab Tổng quan
  • financial_snapshots       • GET /overview              • Tab Phân cụm
  • m3_nav_series             • GET /clustering/...        • Tab Backtest
  • m3_metrics                • GET /backtest/...          • Tab Tìm kiếm
  • m3_target_portfolios      • GET /stocks/{ticker}
  • run_manifests
```

---

## 3. Cấu trúc thư mục `web/`

```text
web/
├── backend/                          # [B1-B10] FastAPI Read-Only Backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                   # Khởi tạo FastAPI, CORS, routers
│   │   ├── config.py                 # Đọc biến môi trường (SUPABASE_URL, SUPABASE_KEY, CORS_ORIGINS)
│   │   ├── database.py               # Client kết nối Supabase (kèm fallback đọc local artifact nếu cần)
│   │   ├── schemas.py                # Pydantic response models
│   │   └── routers/
│   │       ├── overview.py           # GET /overview, GET /manifest
│   │       ├── clustering.py         # GET /clustering/market, GET /clustering/financial
│   │       ├── backtest.py           # GET /backtest/summary, /backtest/nav, /backtest/targets
│   │       └── stocks.py             # GET /stocks/search, GET /stocks/{ticker}
│   ├── requirements.txt              # fastapi, uvicorn, pydantic, supabase, python-dotenv
│   └── Dockerfile                    # Cấu hình container cho Render (nếu cần)
│
├── database/                         # [D1-D6] Quản lý Schema & Seed lên Supabase
│   ├── schema.sql                    # CREATE TABLE + Indexes cho 6 bảng phục vụ web
│   ├── policies.sql                  # Bật RLS & Policy chỉ cho phép SELECT (public/anon read-only)
│   └── seed_data.py                  # Script đọc .parquet/.json/.csv từ data/ để import vào Supabase
│
└── frontend/                         # [F1-F10] Next.js 14+ App Router
    ├── src/
    │   ├── app/
    │   │   ├── layout.tsx            # Khung chung: Sidebar dọc bên trái (4 tab) + vùng nội dung phải
    │   │   ├── page.tsx              # Tab 1: Tổng quan (/)
    │   │   ├── clustering/
    │   │   │   └── page.tsx          # Tab 2: Phân cụm (/clustering)
    │   │   ├── backtest/
    │   │   │   └── page.tsx          # Tab 3: Backtest & Chiến lược (/backtest)
    │   │   └── search/
    │   │       └── page.tsx          # Tab 4: Tìm kiếm mã (/search)
    │   ├── components/
    │   │   ├── layout/
    │   │   │   └── Sidebar.tsx       # Sidebar dọc: Logo DStock, 4 Tab, Badge Run & Disclaimer
    │   │   ├── clustering/
    │   │   │   ├── ClusterScatterChart.tsx   # Biểu đồ phân cụm theo snapshot
    │   │   │   └── IndicatorGlossaryTable.tsx # Bảng giải thích ý nghĩa chỉ số
    │   │   ├── backtest/
    │   │   │   ├── NavDrawdownChart.tsx      # Biểu đồ NAV & Drawdown 4 chiến lược
    │   │   │   ├── MetricsComparisonTable.tsx # Bảng hiệu năng Train/Test (không Sharpe)
    │   │   │   └── TargetPortfolioTable.tsx  # Bảng Top 30% kèm 6 chỉ số & Ranking
    │   │   └── search/
    │   │       ├── MarketColumn.tsx          # Cột trái: Cụm & 9 đặc trưng Thị trường
    │   │       └── FinancialColumn.tsx       # Cột phải: Cụm B-PIT & đủ 19 chỉ số Tài chính
    │   ├── services/
    │   │   └── api.ts                # Fetch wrapper gọi FastAPI Backend
    │   └── types/
    │       └── index.ts              # TypeScript interfaces khớp schemas.py
    ├── .env.local.example            # NEXT_PUBLIC_API_URL=http://localhost:8000
    ├── package.json
    └── tailwind.config.ts
```

---

## 4. Thiết kế Database (Supabase PostgreSQL)

### 4.1. Danh sách bảng (`web/database/schema.sql`)

| STT | Tên bảng | Nguồn dữ liệu import | Cột chính & Mục đích | Mức độ |
|-----|----------|----------------------|----------------------|--------|
| D1 | `run_manifests` | `data/experiments/m3/canonical_run_2016_2025/manifest.json` & `data/clustering/market/manifest.json` | `id`, `run_version`, `config_json` (JSONB), `created_at` — Truy nguyên cấu hình & phiên bản run | Bắt buộc |
| D2 | `market_snapshots` | `market_clustering_labels_2016_2025.parquet` + `feature_snapshots.parquet` | `ticker`, `exchange`, `as_of_date`, `split` (`TRAIN`/`TEST`), `cluster_id`, `cluster_label`, `is_liquid`, `pca_x`, `pca_y`, 9 đặc trưng (`mom_21`, `mom_63`, `mom_126`, `mom_252`, `vol_63`, `downside_vol_63`, `mdd_126`, `beta_126`, `liquidity_21`) | Bắt buộc |
| D3 | `financial_snapshots` | `financial_clustering_labels_2016_2025.parquet` + `quarterly_indicators_2016_2025.parquet` | `ticker`, `exchange`, `quarter_key`, `year`, `quarter`, `usable_from_date`, `split`, `cluster_id`, `cluster_label`, `pca_x`, `pca_y`, đầy đủ **19 chỉ số tài chính quý** (`shares`, `bvps`, `market_cap`, `eps_ttm`, `pe_ttm`, `pb`, `roe_ttm`, `roa_ttm`, `gross_margin`, `net_margin`, `revenue_growth`, `profit_growth`, `debt_to_equity`, `current_ratio`, `asset_turnover`, `cfo_to_ni`, `f_score`, `m_score`, `z_score_dp`) | Bắt buộc |
| D4 | `m3_performance_metrics` | `m3_performance_metrics_train_test.csv` | `segment` (`Train (2016–2023)` / `Test (2024–2025)`), `strategy`, `n_periods`, `total_return_pct`, `cagr_pct`, `volatility_pct`, `max_drawdown_pct`, `calmar_ratio`, `positive_month_pct`, `avg_num_stocks` *(Không có cột Sharpe)* | Bắt buộc |
| D5 | `m3_nav_series` | `nav_train_2016_2023.parquet` & `nav_test_2024_2025.parquet` | `segment`, `date`, `strategy`, `nav`, `drawdown_pct` | Bắt buộc |
| D6 | `m3_target_portfolios` | `target_portfolios_m3.json` | `decision_date`, `segment`, `ticker`, `rank`, `is_top_30`, `combined_score`, `mc1_mom_126`, `mc2_downside_vol_63`, `mc3_liquidity_21`, `fc1_roe`, `fc2_f_score`, `fc3_z_score`, `target_weight`, `status_flag` | Bắt buộc |

### 4.2. Giải thích chi tiết từng bảng trong Database

1. **`run_manifests` — Lưu cấu hình & phiên bản chạy chuẩn hóa**
   - **Mục đích:** Lưu siêu dữ liệu (metadata) của các lần chạy đã khóa (`manifest.json`), gồm phiên bản run (`M3_10Y_CANONICAL_2016_2025`), tham số mô hình (`market_model`, `financial_model`), quy tắc giao dịch (`top_share`, `hysteresis_hold_share`, `buy_fee`, `sell_fee`, `n_min`, `stale_months`) và mốc thời gian Train/Test.
   - **Phục vụ trên Web:** Hiển thị badge phiên bản ở góc dưới Sidebar và các thẻ thông số tổng quan trên **Tab Tổng quan** & **Tab Backtest**.

2. **`market_snapshots` — Dữ liệu phân cụm & 9 đặc trưng Thị trường theo tháng**
   - **Mục đích:** Gộp kết quả nhãn cụm từ `market_clustering_labels_2016_2025.parquet` và 9 đặc trưng động lượng–rủi ro từ `feature_snapshots.parquet` cho 120 snapshot cuối tháng (`2016–2025`), phân vùng rõ `TRAIN` (`2016–2023`) và `TEST` (`2024–2025`). Lưu thêm tọa độ chiếu **LDA 2D** (`pca_x` = `LD1`, `pca_y` = `LD2`, tính sẵn offline từ 9 đặc trưng chuẩn hóa T1 fit trên `TRAIN`) để frontend vẽ trực tiếp biểu đồ scatter tách rõ 3 cụm mà không tính lại trên web.
   - **Phục vụ trên Web:**
     - **Tab Phân cụm (chế độ Thị trường):** Vẽ biểu đồ Scatter 2D trên trục `LD1 – LD2` theo `as_of_date`, thống kê tỷ trọng 3 cụm (`Dẫn dắt`, `Bình ổn`, `Tụt hậu`) và tách riêng nhóm `ILLIQUID`.
     - **Tab Tìm kiếm (cột trái):** Vẽ dải timeline 120 tháng và bảng 9 đặc trưng mới nhất của từng mã.

3. **`financial_snapshots` — Dữ liệu phân cụm B-PIT & đủ 19 chỉ số Tài chính theo quý**
   - **Mục đích:** Gộp nhãn cụm tài chính (`financial_clustering_labels_2016_2025.parquet`) với bộ 19 chỉ số tài chính quý (`quarterly_indicators_2016_2025.parquet`) theo 40 kỳ quý (`2016–2025`), kèm tọa độ chiếu PCA 2D (`pca_x` = `PC1`, `pca_y` = `PC2`, tính sẵn offline từ 9 đặc trưng tài chính chuẩn hóa T1). Bảng giữ nguyên cột `usable_from_date` (ngày công bố hợp lệ theo Point-in-Time) và giữ nguyên `NULL` cho các ô thiếu dữ liệu (tuyệt đối không điền `0`).
   - **Phục vụ trên Web:**
     - **Tab Phân cụm (chế độ Tài chính B-PIT):** Vẽ biểu đồ Scatter 2D trên trục `PC1 – PC2` theo kỳ quý, thống kê tỷ trọng 2 cụm (`Lành mạnh`, `Kém hiệu quả`) và hiển thị `usable_from_date` riêng của từng mã trên tooltip.
     - **Tab Tìm kiếm (cột phải):** Vẽ dải timeline 40 quý và hiển thị bảng đầy đủ 19 chỉ số (Định giá & Quy mô, Hiệu quả sinh lời & Tăng trưởng, Đòn bẩy & Điểm chất lượng), render `N/A` khi giá trị là `NULL`.

4. **`m3_performance_metrics` — Bảng tổng hợp hiệu năng Backtest M3 (Train & Test)**
   - **Mục đích:** Lưu nguyên trạng bảng chỉ số hiệu năng đã tính sẵn từ `m3_performance_metrics_train_test.csv` cho 2 phân kỳ (`Train (2016–2023)` — 95 kỳ và `Test (2024–2025)` — 22 kỳ) và 4 chiến lược (`COMBINED`, `MOMENTUM_ONLY`, `EQUAL_WEIGHT`, `VNINDEX`). Không lưu hay tính Sharpe Ratio.
   - **Phục vụ trên Web:** Render trực tiếp **Bảng chỉ số hiệu năng** trong **Tab Backtest & Chiến lược**.

5. **`m3_nav_series` — Chuỗi thời gian tăng trưởng NAV & Drawdown**
   - **Mục đích:** Lưu chuỗi giá trị tài sản ròng (`nav`, gốc = 1.0) và mức sụt giảm (`drawdown_pct`) theo từng kỳ tháng của 4 chiến lược từ `nav_train_2016_2023.parquet` và `nav_test_2024_2025.parquet`.
   - **Phục vụ trên Web:** Vẽ biểu đồ đường diễn biến NAV (có bộ lọc `Tất cả` / `Train` / `Test` và vạch phân tách `Train | Test`) trong **Tab Backtest & Chiến lược**.

6. **`m3_target_portfolios` — Danh mục mục tiêu, 6 chỉ số & Ranking theo `decision_date`**
   - **Mục đích:** Lưu danh sách cổ phiếu đủ điều kiện giao thoa 2 cụm Dẫn dắt tại từng ngày quyết định (`decision_date`) từ `target_portfolios_m3.json`, kèm thứ hạng (`rank`), cờ `is_top_30`, 6 tiêu chí xếp hạng (`MC1: mom_126`, `MC2: downside_vol_63`, `MC3: liquidity_21`, `FC1: ROE`, `FC2: F-score`, `FC3: Z-score`) và tỷ trọng mục tiêu (`target_weight`).
   - **Phục vụ trên Web:** Render phần **Chi tiết lựa chọn tại ngày quyết định** (dropdown `decision_date` + bảng Top 30% kèm 6 chỉ số & Ranking) ở nửa dưới **Tab Backtest & Chiến lược**.

### 4.3. Quy tắc bảo mật & Index (`web/database/policies.sql`)

| Yêu cầu | Chi tiết kỹ thuật |
|---------|-------------------|
| **RLS & Policies** | Bật `ROW LEVEL SECURITY` trên cả 6 bảng; chỉ cấp quyền `SELECT` cho role đọc công khai (`anon` / `authenticated`). Không cho phép `INSERT`/`UPDATE`/`DELETE` từ phía client/frontend. |
| **Indexing** | Tạo B-Tree index trên `(as_of_date)`, `(ticker, as_of_date)` ở `market_snapshots`; `(quarter_key)`, `(ticker, usable_from_date)` ở `financial_snapshots`; `(decision_date, rank)` ở `m3_target_portfolios` để truy vấn < 50ms. |
| **Giá trị NULL** | Cho phép `NULL` ở các cột chỉ số khi cổ phiếu thiếu dữ liệu ở kỳ tương ứng; tuyệt đối không dùng `DEFAULT 0`. |

### 4.4. Quy chuẩn ánh xạ dữ liệu & Tiền xử lý hiển thị (`web/database/seed_data.py`)

Khi đồng bộ dữ liệu từ các artifact nguồn vào Supabase, `seed_data.py` bắt buộc tuân thủ các quy định sau:

1. **Quy chuẩn xử lý `ILLIQUID` & dữ liệu thiếu trong `market_snapshots`:**
   - Giữ nguyên trạng `is_liquid = (liquidity_status == 'LIQUID')`, `cluster_id = cluster`, `cluster_label = cluster_name` theo đúng dữ liệu đã khóa trong `market_clustering_labels_2016_2025.parquet`.
   - Đối với các bản ghi `ILLIQUID` (không có giá trị `*_t1`), đặt `pca_x = NULL` và `pca_y = NULL`; không nội suy hoặc điền `0`.

2. **Quy chuẩn tính tọa độ chiếu 2D (`pca_x`, `pca_y`) phục vụ trực quan hóa:**
   - **Thị trường ($k=3$):** Sử dụng **LDA 2D** (`LinearDiscriminantAnalysis(n_components=2)`) và chỉ **`.fit()` trên tập `TRAIN`** (`split == 'TRAIN'`, `is_liquid == True`, đủ 9 biến `*_t1`), sau đó áp dụng **`.transform()`** cho cả `TRAIN` và `TEST` nhằm tách rõ 3 cụm mà vẫn giữ hệ trục cố định, chống rò rỉ dữ liệu.
   - **Tài chính B-PIT ($k=2$):** Sử dụng **PCA 2D** (`PCA(n_components=2, random_state=42)`) và chỉ **`.fit()` trên tập `TRAIN`** (`split == 'TRAIN'`, `cluster != -1`, đủ 9 biến `*_t1`), sau đó áp dụng **`.transform()`** cho cả `TRAIN` và `TEST`.
   - Lưu thông số thành phần (`loadings`, `explained_variance_ratio`, `axis_labels`) vào `run_manifests.config_json` để tầng API/Frontend gán nhãn giải thích ý nghĩa kinh tế cho các trục.

3. **Quy chuẩn ánh xạ `financial_snapshots`:**
   - Chuẩn hóa trường `quarter` từ `'Q1'..'Q4'` sang số nguyên `1..4`; `quarter_key` ánh xạ từ `quarter_id` (ví dụ `'2025_Q4'`).
   - Trường `usable_from_date` ánh xạ trực tiếp từ `publication_date` của artifact nguồn (giữ `NULL` nếu khuyết thiếu, không tự cộng ngày).
   - Trường `exchange` thực hiện đối chiếu (join) từ `artifacts/reports/m1-market-foundation-v2/per_security.csv` (để `NULL` nếu không khớp).
   - Các bản ghi thiếu dữ liệu (`cluster == -1`) lưu nguyên `cluster_id = -1`, `cluster_label = cluster_name`, đồng thời giữ `pca_x = NULL`, `pca_y = NULL`.

4. **Quy chuẩn ánh xạ `m3_target_portfolios` từ `target_portfolios_m3.json`:**
   - Đọc nhánh `combined` (`{decision_date: {ticker: target_weight}}`); phân định `segment = 'TRAIN'` (`decision_date <= '2023-12-31'`) và `'TEST'` (`decision_date >= '2024-01-01'`).
   - Gán `is_top_30 = True`, `status_flag = 'SELECTED'`, và đánh số `rank` từ `1..N` theo `target_weight` giảm dần (trường hợp bằng tỷ trọng thì sắp xếp theo thứ tự `ticker`).
   - Thực hiện join lấy 6 tiêu chí thực tế từ dữ liệu đã có: `mc1_mom_126`, `mc2_downside_vol_63`, `mc3_liquidity_21` từ `market_snapshots` tại đúng `decision_date`; `fc1_roe` (`roe_ttm`), `fc2_f_score` (`f_score`), `fc3_z_score` (`z_score_dp`) từ bản ghi `financial_snapshots` mới nhất thỏa mãn `usable_from_date <= decision_date` (giữ `NULL` nếu thiếu).
   - Trường `combined_score` giữ `NULL` do artifact gốc không xuất trường này (không tự tính lại công thức xếp hạng ở tầng DB/Web).

---

## 5. Thiết kế Backend API (FastAPI Read-Only)

| # | Endpoint | Chức năng & Tham số | Mức độ |
|---|----------|---------------------|--------|
| B1 | Swagger UI `/docs` | Tự động sinh tài liệu OpenAPI từ FastAPI + Pydantic schemas | Bắt buộc |
| B2 | `GET /health` | Kiểm tra trạng thái sống của API, kết nối Supabase và phiên bản `manifest` đang phục vụ | Bắt buộc |
| B3 | `GET /overview` | Trả về metadata tổng quan: số mã (1.522), phân bổ 3 sàn (HOSE/HNX/UPCoM), giai đoạn 2016–2025, cấu hình run từ `run_manifests` | Bắt buộc |
| B4 | `GET /clustering/dates` | Trả về danh sách các mốc thời gian hợp lệ (`market_dates`: 120 tháng; `financial_quarters`: 40 quý) | Bắt buộc |
| B5 | `GET /clustering/market?as_of_date=YYYY-MM-DD` | Trả về danh sách mã tại snapshot tháng, tọa độ `PC1`/`PC2` (`pca_x`, `pca_y`), tâm cụm 2D, nhãn giải thích trục từ trọng số PCA, giá trị gốc cho tooltip, thống kê tỷ trọng 3 cụm (`Dẫn dắt`, `Bình ổn`, `Tụt hậu`) và tách riêng nhóm `ILLIQUID` | Bắt buộc |
| B6 | `GET /clustering/financial?quarter_key=2025_Q4` | Trả về danh sách mã tại kỳ quý B-PIT (mỗi điểm kèm `usable_from_date` riêng theo ngày công bố thực tế), tọa độ `PC1`/`PC2` (`pca_x`, `pca_y`), tâm cụm 2D, nhãn giải thích trục từ trọng số PCA, giá trị gốc cho tooltip và thống kê tỷ trọng 2 cụm (`Lành mạnh`, `Kém hiệu quả`) | Bắt buộc |
| B7 | `GET /backtest/summary` | Trả về bảng chỉ số hiệu năng từ `m3_performance_metrics` (tách Train/Test, 4 chiến lược, không Sharpe Ratio) + chuỗi NAV/Drawdown từ `m3_nav_series` | Bắt buộc |
| B8 | `GET /backtest/targets?decision_date=YYYY-MM-DD` | Trả về danh sách `decision_date` khả dụng và bảng xếp hạng danh mục tại ngày quyết định (Top 30%, 6 chỉ số `MC1..3` & `FC1..3`, `rank`, `target_weight`) | Bắt buộc |
| B9 | `GET /stocks/search?q=FPT` | Autocomplete gợi ý mã cổ phiếu (tên mã, sàn) phục vụ ô tìm kiếm | Bắt buộc |
| B10 | `GET /stocks/{ticker}` | Trả về đồng thời 2 nhánh cho 1 mã: lịch sử cụm + 9 đặc trưng **Thị trường** theo tháng và lịch sử cụm + đầy đủ **19 chỉ số Tài chính B-PIT** theo quý (`NULL` giữ nguyên) | Bắt buộc |
| B11 | CORS Middleware | Chỉ cho phép domain Vercel Frontend (và `localhost:3000` khi dev) gọi API | Bắt buộc |

---

## 6. Thiết kế Frontend (Next.js 14+ — Sidebar dọc 4 Tab)

### 6.1. Phong cách giao diện & Khung chung

- **Phong cách:** Thực dụng, tối giản theo chuẩn dashboard tài chính định lượng (nền sáng `#F8FAFC` / `#FFFFFF`, viền mảnh `#E2E8F0`, chữ `#0F172A`, không hiệu ứng glow/neon/glassmorphism/gradient AI).
- **Sidebar dọc cố định bên trái (~240px):**
  - Trên cùng: Tên **DStock** + phụ đề *Phân cụm & Chiến lược TTCK VN*.
  - Giữa: **4 Tab điều hướng dọc**: `Tổng quan`, `Phân cụm`, `Backtest & Chiến lược`, `Tìm kiếm`.
  - Dưới cùng: Badge `Run: M3_10Y_CANONICAL_2016_2025` + ghi chú *"Dữ liệu nghiên cứu định lượng — Không phải khuyến nghị mua/bán"*.

### 6.2. Yêu cầu chi tiết từng Tab

| # | Route & Tab | Thành phần bắt buộc | Mức độ |
|---|-------------|---------------------|--------|
| F1 | `/` — **Tổng quan** | 1. Hero giới thiệu mục đích website (chế độ chỉ đọc từ dữ liệu khóa).<br>2. 4 thẻ giới thiệu dữ liệu (1.522 mã, HOSE/HNX/UPCoM, 2016–2025 + 2015 đệm, 120 tháng & 40 quý B-PIT).<br>3. 2 cột giải thích mục đích **Phân cụm (M2)** và mục đích **Backtest (M3)**. | Bắt buộc |
| F2 | `/clustering` — **Phân cụm** | 1. 2 nút chuyển (Segmented Toggle): **Thị trường (K-Means k=3)** \| **Tài chính B-PIT (K-Means k=2)**.<br>2. Bộ chọn thời gian snapshot (`as_of_date` theo tháng hoặc `quarter_key` theo quý; `usable_from_date` hiển thị theo từng mã trên tooltip).<br>3. Biểu đồ Scatter 2D cố định: Thị trường dùng **`LD1 – LD2` (LDA 2D)**, Tài chính dùng **`PC1 – PC2` (PCA 2D)** (kèm chú thích các biến đóng góp chính trên nhãn trục, vẽ tâm cụm, tooltip hiển thị giá trị chỉ số gốc; không thêm nút chuyển sang 2 biến gốc) + thẻ thống kê tỷ trọng cụm.<br>4. Bảng giải thích ý nghĩa các chỉ số (tự đổi theo hệ Thị trường hoặc Tài chính đang chọn). | Bắt buộc |
| F3 | `/backtest` — **Backtest & Chiến lược** | 1. Phần trên — **Kết quả Backtest 10 năm**: Bộ lọc Train (`2016–2023`) / Test (`2024–2025`) / Tất cả; biểu đồ NAV + Drawdown 4 đường (`COMBINED`, `MOMENTUM_ONLY`, `EQUAL_WEIGHT`, `VNINDEX`); bảng hiệu năng (không Sharpe Ratio).<br>2. Phần dưới — **Chi tiết theo `decision_date`**: Dropdown chọn `decision_date`, hiển thị danh sách **Top 30%** kèm **6 chỉ số (`MC1..3`, `FC1..3`)**, **Ranking** và tỷ trọng phân bổ. | Bắt buộc |
| F4 | `/search` — **Tìm kiếm** | 1. Ô input tìm kiếm mã cổ phiếu (có gợi ý autocomplete).<br>2. Chia đôi 2 cột (50% – 50%):<br>• **Cột trái (Thị trường):** Cụm hiện tại, lịch sử nhãn cụm 120 tháng, bảng 9 đặc trưng động lượng–rủi ro.<br>• **Cột phải (Tài chính B-PIT):** Cụm hiện tại kèm `usable_from_date`, lịch sử nhãn cụm 40 quý, bảng đầy đủ **19 chỉ số tài chính quý** (hiển thị `N/A` nếu `NULL`). | Bắt buộc |
| F5 | **UX & Trạng thái** | Responsive desktop/mobile, Loading skeleton khi chờ API, thông báo lỗi rõ ràng khi Backend lỗi, giữ nguyên `N/A` cho dữ liệu thiếu. | Bắt buộc |

### 6.3. Thiết kế giao diện mẫu của 4 Tab (trong thư mục `Giao diện/`)

Các bản thiết kế giao diện chuẩn cho 4 tab đã được lưu trong thư mục `Giao diện/` làm mẫu đối chiếu khi code Frontend:

1. **Tab 1 — Tổng quan:** [Tổng quan.png](../Giao%20di%E1%BB%87n/T%E1%BB%95ng%20quan.png)  
   ![Giao diện Tab Tổng quan](../Giao%20di%E1%BB%87n/T%E1%BB%95ng%20quan.png)
   - Sidebar dọc bên trái cố định (`DStock`, 4 tab điều hướng, footer cảnh báo nghiên cứu).
   - Vùng phải gồm: Khối giới thiệu mục đích website, hàng 4 thẻ dữ liệu (`1.522 mã`, `HOSE/HNX/UPCoM`, `2016–2025 + 2015 đệm`, `120 kỳ tháng & 40 kỳ quý`), và 2 cột mục đích `Phân cụm (M2)` – `Backtest (M3)`.

2. **Tab 2 — Phân cụm:** [Phân cụm.png](../Giao%20di%E1%BB%87n/Ph%C3%A2n%20c%E1%BB%A5m.png)  
   ![Giao diện Tab Phân cụm](../Giao%20di%E1%BB%87n/Ph%C3%A2n%20c%E1%BB%A5m.png)
   - Thanh điều khiển trên cùng: Segmented Toggle (`Thị trường` | `Tài chính`) và Dropdown chọn `Snapshot` (tự đổi giữa tháng `as_of_date` và quý `quarter_key`).
   - Hàng trên: Biểu đồ Scatter 2D phân cụm + thẻ tóm tắt tỷ trọng cụm và nhóm `ILLIQUID`.
   - Hàng dưới: Bảng giải thích ý nghĩa các chỉ số (tự động chuyển đổi theo hệ đang chọn).

3. **Tab 3 — Backtest & Chiến lược:** [Backtest.png](../Giao%20di%E1%BB%87n/Backtest.png)  
   ![Giao diện Tab Backtest & Chiến lược](../Giao%20di%E1%BB%87n/Backtest.png)
   - Nửa trên: Bộ lọc phân kỳ (`Tất cả` / `Train (2016–2023)` / `Test (2024–2025)`), biểu đồ đường NAV 4 chiến lược có vạch ngăn Train/Test, và bảng chỉ số hiệu năng (không Sharpe Ratio).
   - Nửa dưới: Bộ chọn `decision_date` và bảng **Top 30% kèm 6 chỉ số (`MC1..3`, `FC1..3`) & Ranking**.

4. **Tab 4 — Tìm kiếm:** [Tìm kiếm.png](../Giao%20di%E1%BB%87n/T%C3%ACm%20ki%E1%BA%BFm.png)  
   ![Giao diện Tab Tìm kiếm](../Giao%20di%E1%BB%87n/T%C3%ACm%20ki%E1%BA%BFm.png)
   - Thanh tìm kiếm mã cổ phiếu + dải định danh nhanh (`Sàn`, `Trạng thái dữ liệu`).
   - Chia đôi 2 cột song song: Cột trái **Thông tin Thị trường** (nhãn hiện tại, timeline 120 tháng, 9 đặc trưng) và Cột phải **Thông tin Tài chính B-PIT** (nhãn hiện tại + `usable_from_date`, timeline 40 quý, bảng đủ **19 chỉ số tài chính** chia 3 nhóm và hiển thị `N/A` khi thiếu).

*(Lưu ý khi triển khai code: Một số con số chi tiết trong ảnh mockup chỉ mang tính minh họa bố cục; khi code Frontend phải đọc 100% dữ liệu thật từ API Backend/Supabase.)*

---

## 7. Kế hoạch Deployment (Vercel + Render + Supabase)

| # | Hạng mục | Cấu hình cụ thể | Mức độ |
|---|----------|-----------------|--------|
| P1 | **Supabase** | Chạy `web/database/schema.sql` và `policies.sql`, chạy `web/database/seed_data.py` từ local để nạp dữ liệu đã chốt từ `.parquet`/`.json`. | Bắt buộc |
| P2 | **Render (Backend)** | Deploy thư mục `web/backend` (Python FastAPI). Khai báo `SUPABASE_URL`, `SUPABASE_KEY`, `CORS_ORIGINS`. Không đưa thư mục `data/` 2 GB lên build Docker/Render. | Bắt buộc |
| P3 | **Vercel (Frontend)** | Deploy thư mục `web/frontend` (Next.js). Khai báo `NEXT_PUBLIC_API_URL` trỏ tới URL Render. | Bắt buộc |
| P4 | **Kiểm tra End-to-End** | Verify `GET /health` trên Render, verify 4 tab trên Vercel URL đọc đúng số liệu từ Supabase, kiểm tra `node --check` / `next build`. | Bắt buộc |
| P5 | **Keep-Alive (Chống ngủ & Chống pause)** | 1. Dùng **UptimeRobot** hoặc **cron-job.org** ping `GET` hoặc `HEAD https://<render-url>/health` mỗi **5–14 phút** để chống Render Free ngủ đông sau 15 phút (không dùng GitHub Actions).<br>2. Endpoint `GET / HEAD /health` trong `web/backend/app/main.py` đã thực hiện truy vấn `SELECT` nhẹ vào `run_manifests`, giúp Supabase luôn có hoạt động đọc và tránh bị `Paused` sau 7 ngày. | Khuyến nghị |

---

## 8. Checklist nghiệm thu M3-B

- [ ] Toàn bộ 4 tab (`Tổng quan`, `Phân cụm`, `Backtest & Chiến lược`, `Tìm kiếm`) hoạt động mượt mà với Sidebar dọc bên trái.
- [ ] Số liệu Backtest trên web khớp 100% với `data/experiments/m3/canonical_run_2016_2025/m3_performance_metrics_train_test.csv` và không xuất hiện Sharpe Ratio.
- [ ] Tab Tìm kiếm hiển thị tách biệt Thị trường (theo tháng) và Tài chính B-PIT (theo quý + `usable_from_date`) với đầy đủ 19 chỉ số tài chính, không biến `NULL` thành `0`.
- [ ] Backend FastAPI trên Render mở được `/docs` và `/health` trả về `ok` (kèm `supabase_connected: true`).
- [ ] Đã cấu hình lịch ping `/health` (UptimeRobot / cron-job.org) để chống Render sleep và Supabase pause.
- [ ] Frontend Next.js trên Vercel hiển thị tốt trên cả desktop và mobile.

---

## 9. Tự động hóa Pipeline M1 → M2 → M3 → Web & Thông báo Email

### 9.1. Kiến trúc Script Tự động hóa

| Thành phần | Tệp thực thi | Vai trò |
|---|---|---|
| **M2 Thị trường** | `scripts/run_m2_market.py` | Tách từ notebook M2 Thị trường (`K-Means k=3`), hỗ trợ `--skip-benchmark`. |
| **M2 Tài chính B-PIT** | `scripts/run_m2_financial.py` | Tách từ notebook M2 Tài chính (`K-Means k=2`), tự động bao phủ các quý mới từ 2026+. |
| **M3 Backtest** | `scripts/run_m3_backtest.py` | Tách từ notebook M3 Backtest, tự trích xuất `monthly_prices` nếu có tháng mới và xuất artifact cho `seed_data.py`. |
| **Orchestrator tổng** | `scripts/run_full_pipeline.py` | Entry point duy nhất hỗ trợ `--mode full \| monthly \| financial \| m2-m3-only`, có **Data Quality Gate** fail-closed trước khi gọi `web/database/seed_data.py`. |
| **Wrapper Windows** | `scripts/run_auto_update.ps1` | Chọn môi trường Python phù hợp (`pyarrow`, `sklearn`, `pandas`), chạy `run_full_pipeline.py` và lưu log vào `logs/`. |

### 9.2. Lịch chạy tự động (Windows Task Scheduler)

| Tên Task | Lịch chạy | Chế độ | Mục đích |
|---|---|---|---|
| `DELTA_Monthly_Pipeline` | **07:00 ngày 01 hàng tháng** | `--mode monthly` | Cập nhật giá M1 Thị trường → M2 Thị trường → M3 Backtest → Data Gate → Seed Supabase. |
| `DELTA_Weekly_Financial` | **20:00 Chủ nhật hàng tuần** | `--mode financial` | Cập nhật BCTC & ngày CBTT 3 Sở (`usable_from_date`) → M2 Tài chính → M3 Backtest → Data Gate → Seed Supabase. |

*(Cả 2 Task đều bật `StartWhenAvailable` để tự chạy bù ngay khi mở máy nếu đúng giờ hẹn máy đang tắt.)*

### 9.3. Thông báo qua Email (Gmail SMTP)

- `scripts/run_full_pipeline.py` tự động đọc `NOTIFY_EMAIL`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_APP_PASSWORD` từ `.env` (mẫu tại `.env.example`).
- Sau mỗi lần chạy (thành công hoặc lỗi), hệ thống tự động gửi email báo cáo tới `minhkhoivo1502@gmail.com` (kèm thời gian chạy, kết quả Data Gate hoặc chi tiết lỗi).
- Lệnh kiểm tra nhanh: `python scripts/run_full_pipeline.py --test-email`.
