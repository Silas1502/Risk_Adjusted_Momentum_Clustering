# KẾ HOẠCH TỔNG THỂ TOÀN DIỆN M1 – M2 – M3: THU THẬP, ĐỐI CHUẨN PHÂN CỤM & CHIẾN LƯỢC ĐẦU TƯ TTCK VIỆT NAM (2016–2025)
## (HỢP NHẤT TOÀN DIỆN PHÂN HỆ THỊ TRƯỜNG, TÀI CHÍNH B-PIT, BACKTEST & MASTER SCHEMA GITHUB)

> **Dự án:** DELTA — Phân cụm động lượng điều chỉnh theo rủi ro cho cổ phiếu Việt Nam  
> **Kho mã nguồn:** `trongnguyen1010/Risk-Adjusted-Momentum-Clustering`  
> **Tài liệu nguồn hợp nhất:**  
> • [notebooks/M2_market_clustering_2016_2025.ipynb](../notebooks/M2_market_clustering_2016_2025.ipynb) (Phân hệ Thị trường 9 bước chuẩn hóa)  
> • [notebooks/M2_financial_clustering_2016_2025.ipynb](../notebooks/M2_financial_clustering_2016_2025.ipynb) (Phân hệ Tài chính B-PIT 9 bước chuẩn hóa)  
> • [M3/KE_HOACH_M3_SCHEMA_GITHUB.md](../M3/KE_HOACH_M3_SCHEMA_GITHUB.md) (Master Schema M3 Backtest, Dashboard & Báo cáo tái lập)  
> **Phiên bản:** 2.1 (Bổ sung đầy đủ chi tiết M1 & M2 cho 2 phân hệ và Master Schema M3 GitHub)  
> **Ngày cập nhật:** 30/11/2026  
> **Trạng thái:** **MASTER IMPLEMENTATION & INTEGRATION PLAN (KẾ HOẠCH TỔNG THỂ TOÀN DIỆN)**  
> **Phạm vi dữ liệu:** 10 năm trọn vẹn (2016 – 2025) cho toàn bộ 1.522 mã chứng khoán trên 3 sàn **HOSE**, **HNX**, **UPCoM**.

---

## MỤC LỤC TỔNG THỂ

- [PHẦN I: KIẾN TRÚC TỔNG THỂ & SƠ ĐỒ DÒNG DỮ LIỆU END-TO-END (M1 → M2 → M3)](#phần-i-kiến-trúc-tổng-thể--sơ-đồ-dòng-dữ-liệu-end-to-end-m1--m2--m3)
- [PHẦN II: THỰC THI CHUẨN HÓA M1 & M2 THỊ TRƯỜNG (MARKET WORKSTREAM)](#phần-ii-thực-thi-chuẩn-hóa-m1--m2-thị-trường-market-workstream)
  - [1. Milestone M1: Chuẩn hóa Canonical C8 V2 & 19 Artifacts Thị trường](#1-milestone-m1-thu-thập-chuẩn-hóa-canonical-c8-v2--bộ-19-artifacts-đặc-trưng-thị-trường)
  - [2. Milestone M2: Đối chuẩn & Phân cụm Thị trường (9 Bước Notebook)](#2-milestone-m2-thực-nghiệm-đối-chuẩn-đa-thuật-toán--phân-cụm-thị-trường-9-bước-thực-thi-notebook)
- [PHẦN III: THỰC THI CHUẨN HÓA M1 & M2 TÀI CHÍNH (FINANCIAL B-PIT WORKSTREAM)](#phần-iii-thực-thi-chuẩn-hóa-m1--m2-tài-chính-financial-b-pit-workstream)
  - [1. Milestone M1: BCTC DStock, Ngày công bố 3 Sở & 19 Chỉ số B-PIT](#1-milestone-m1-thu-thập-bctc-dstock-ngày-công-bố-3-sở--tính-toán-19-chỉ-số-quý-chuẩn-b-pit)
  - [2. Milestone M2: Đối chuẩn & Phân cụm Tài chính B-PIT (9 Bước Notebook)](#2-milestone-m2-thực-nghiệm-đối-chuẩn-đa-thuật-toán--phân-cụm-tài-chính-b-pit-9-bước-thực-thi-notebook)
- [PHẦN IV: DANH MỤC ARTIFACTS & TỆP MÔ HÌNH BÀN GIAO M1 & M2](#phần-iv-danh-mục-artifacts--tệp-mô-hình-bàn-giao-m1--m2)
- [PHẦN V: MASTER SCHEMA M3 — DỮ LIỆU, BACKTEST, DASHBOARD & BÁO CÁO](#phần-v-master-schema-m3--kế-hoạch-tổng-thể-kết-hợp-dữ-liệu-backtest-dashboard-và-báo-cáo-tái-lập)
  - [0. Cách đọc tài liệu](#0-cách-đọc-tài-liệu)
  - [1. Tài liệu nguồn bắt buộc](#1-tài-liệu-nguồn-bắt-buộc)
  - [2. Kiến trúc nghiên cứu M3](#2-kiến-trúc-nghiên-cứu-m3)
  - [3. Các quy tắc (PIT, Staleness, Thanh khoản, Eligibility, Ranking, Khớp lệnh)](#3-các-quy-tắc)
  - [4. Các quyết định đã khóa và dependency còn mở](#4-các-quyết-định-đã-khóa-và-dependency-còn-mở)
  - [5. Khung dữ liệu chung](#5-khung-dữ-liệu-chung)
- [PHẦN A — M3-A: BACKTEST THEO 4 BƯỚC, BẮT ĐẦU TỪ CÁC M3-A RUNTIME INPUT ĐÃ PIN](#phần-a--m3-a-backtest-theo-4-bước-bắt-đầu-từ-các-m3-a-runtime-input-đã-pin)
  - [6. Điểm bắt đầu của M3-A](#6-điểm-bắt-đầu-của-m3-a)
  - [7. Luồng hoạt động duy nhất của Backtest](#7-luồng-hoạt-động-duy-nhất-của-backtest)
  - [8. Tổng quan nhiệm vụ nằm trong 4 bước](#8-tổng-quan-nhiệm-vụ-nằm-trong-4-bước)
  - [9. Bước 1 — Chọn cổ phiếu và tạo Target Portfolio](#9-bước-1--chọn-cổ-phiếu-và-tạo-target-portfolio-cho-5-strategy)
  - [10. Bước 2 — Giả lập mua/bán theo Engine GitHub](#10-bước-2--giả-lập-muabán-theo-engine-github)
  - [11. Bước 3 — Holding Period](#11-bước-3--holding-period)
  - [12. Bước 4 — Chuyển sang kỳ tiếp theo](#12-bước-4--chuyển-sang-kỳ-tiếp-theo)
  - [13. Chạy 4 bước trên Development (Train) & Holdout (Test) 2016–2025](#13-chạy-4-bước-trên-development-và-holdout-hiện-hành-train--test-split-20162025)
  - [14. Các Strategy được chạy trong cùng Output Contract](#14-các-strategy-được-chạy-trong-cùng-output-contract)
  - [15. Ví dụ minh họa chi tiết qua 3 kỳ](#15-ví-dụ-minh-họa-chi-tiết-qua-3-kỳ)
  - [16. Schema Canonical M3-A theo Output GitHub](#16-schema-canonical-m3-a-theo-output-github)
  - [17. Benchmark — VNINDEX](#17-benchmark--vnindex)
  - [18. Sau khi chạy xong 4 bước mới tính Performance](#18-sau-khi-chạy-xong-4-bước-mới-tính-performance)
  - [19. Checklist toàn bộ M3-A theo 4 bước](#19-checklist-toàn-bộ-m3-a-theo-4-bước)
- [PHẦN B — M3-B: TRIỂN KHAI WEB FULLSTACK & TỰ ĐỘNG HÓA PIPELINE (DELTA M3-B)](#phần-b--m3-b-triển-khai-web-fullstack--tự-động-hóa-pipeline-delta-m3-b)
  - [1. Tổng quan hệ thống Web (M3-B)](#1-tổng-quan-hệ-thống-web-m3-b)
  - [2. Yêu cầu kỹ thuật & Kiến trúc](#2-yêu-cầu-kỹ-thuật--kiến-trúc)
  - [3. Cấu trúc thư mục `web/`](#3-cấu-trúc-thư-mục-web)
  - [4. Thiết kế Database (Supabase PostgreSQL)](#4-thiết-kế-database-supabase-postgresql)
  - [5. Thiết kế Backend API (FastAPI Read-Only)](#5-thiết-kế-backend-api-fastapi-read-only)
  - [6. Thiết kế Frontend (Next.js 14+ — Sidebar dọc 4 Tab)](#6-thiết-kế-frontend-nextjs-14--sidebar-dọc-4-tab)
  - [7. Kế hoạch Deployment (Vercel + Render + Supabase)](#7-kế-hoạch-deployment-vercel--render--supabase)
  - [8. Checklist nghiệm thu M3-B](#8-checklist-nghiệm-thu-m3-b)
  - [9. Tự động hóa Pipeline M1 → M2 → M3 → Web & Thông báo Email](#9-tự-động-hóa-pipeline-m1--m2--m3--web--thông-báo-email)

---

# PHẦN I: KIẾN TRÚC TỔNG THỂ & SƠ ĐỒ DÒNG DỮ LIỆU END-TO-END (M1 → M2 → M3)

Hệ thống DELTA được thiết kế theo kiến trúc phân tầng độc lập (Decoupled Layered Architecture) gồm hai luồng dữ liệu song song (Thị trường C8 V2 & Tài chính BCTC Quý Chuẩn B-PIT), hội tụ tại tầng đối chuẩn thuật toán phân cụm (M2) và tích hợp vào danh mục đầu tư đa nhân tố (M3).

![Kiến trúc quy trình DELTA: M1 → M2 → M3](../Giao%20diện/Kiến%20trúc%20quy%20trình%20DELTA.jpg)

---

# PHẦN II: THỰC THI CHUẨN HÓA M1 & M2 THỊ TRƯỜNG (MARKET WORKSTREAM)

## 1. MILESTONE M1: THU THẬP, CHUẨN HÓA CANONICAL C8 V2 & BỘ 19 ARTIFACTS ĐẶC TRƯNG THỊ TRƯỜNG
> **Mục đích của mốc M1 (Thị trường):** Xây dựng nền tảng dữ liệu giá và khối lượng sạch, đồng nhất đơn vị (VND/cổ phiếu) cho toàn thị trường trong 10 năm (`2016–2025`), kèm bộ 9 đặc trưng động lượng – rủi ro theo từng tháng và lịch giao dịch chuẩn để làm đầu vào tin cậy cho phân cụm M2 (loại bỏ dữ liệu nhiễu, thiếu phiên hoặc sai lệch đơn vị).
> Kế thừa phương pháp luận từ `docs/ke_hoach_thu_thap_thi_truong_dstock_va_phan_cum_2016_2025.md` và mã nguồn thu thập `scripts/collect_dstock_market_prices.py`, `scripts/build_dstock_c8_v2.py`.

### 1.1. Vũ trụ 1.522 mã cổ phiếu & Thu thập Dữ liệu Giá Sơ cấp DStock API (2015–2025)
* **Vũ trụ mục tiêu:** 1.522 mã cổ phiếu bao phủ toàn bộ 3 sàn chứng khoán Việt Nam:
  - **HOSE:** 405 mã cổ phiếu niêm yết.
  - **HNX:** 299 mã cổ phiếu niêm yết.
  - **UPCoM:** 818 mã doanh nghiệp đăng ký giao dịch.
  - Quản lý định danh chứng khoán tập trung tại [per_security.csv](../artifacts/reports/m1-market-foundation-v2/per_security.csv).
* **Nguồn dữ liệu:** DStock Finfo API (`https://api-finfo.vndirect.com.vn/v4/stock_prices`).
* **Cơ chế thu thập:**
  - Thu thập song song đa luồng (8 workers) toàn bộ chuỗi lịch sử từ `2015-01-01` đến `2025-12-31`.
  - Năm 2015 đóng vai trò vùng đệm (Lookback buffer 252 phiên giao dịch) để tính toán các chỉ số động lượng dài hạn 12 tháng (`mom_252`) cho năm 2016.
  - Thu thập đồng bộ chuỗi điểm số chỉ số chuẩn thị trường **VNINDEX Benchmark** (`data/crawl/market/VNINDEX.parquet`).
  - Quy chuẩn đơn vị tiền tệ: Giá chuyển đổi chuẩn về **VND/cổ phiếu** (thay vì nghìn đồng), khối lượng khớp lệnh tính bằng **cổ phiếu**, giá trị giao dịch tính bằng **VND**.
  - Kết quả sơ cấp lưu tại: `data/crawl/market/{ticker}.parquet` và tệp hợp nhất `data/crawl/market/dstock_market_prices_2015_2025.parquet`.

### 1.2. Tái lập Bộ Dữ liệu Chuẩn hóa C8 V2 Canonical (Market Foundation V2)
Sử dụng công cụ `scripts/build_dstock_c8_v2.py` để làm sạch, khử trùng lặp và đóng gói bộ 4 tệp canonical chuẩn mực tại thư mục `data/clustering/market/canonical/`:
1. `prices_daily.jsonl`: Chuỗi dữ liệu giao dịch hàng ngày sạch của 1.522 mã (gồm `date`, `ticker`, `open`, `high`, `low`, `close`, `adClose`, `volume`, `value`).
2. `benchmark_daily.jsonl`: Chuỗi điểm số VNINDEX hàng ngày đối chuẩn.
3. `trading_calendar.jsonl`: Lịch giao dịch chính thức 3 sàn, phân định chính xác các ngày mở/đóng phiên hợp lệ.
4. `securities.jsonl`: Siêu dữ liệu định danh chứng khoán, sàn niêm yết và trạng thái giao dịch.

### 1.3. Tính toán Ma trận 9 Đặc trưng Động lượng – Rủi ro & Xuất xưởng Bộ 19 Artifacts C8 V2
* **Động cơ tính toán:** Mô-đun lõi `src/delta_t1/features/market.py`.
* **Ma trận 9 đặc trưng chuẩn Model A v4 được tính tại ngày cuối tháng của 120 snapshot (2016–2025):**
  1. `mom_21`: Động lượng giá ngắn hạn 1 tháng ($P_t / P_{t-21} - 1$).
  2. `mom_63`: Động lượng giá trung hạn 3 tháng ($P_t / P_{t-63} - 1$).
  3. `mom_126`: Động lượng giá trung-dài hạn 6 tháng ($P_t / P_{t-126} - 1$).
  4. `mom_252`: Động lượng giá dài hạn 12 tháng ($P_t / P_{t-252} - 1$).
  5. `vol_63`: Biến động lợi suất năm hóa 63 phiên ($\text{Std}(R_{63}) \times \sqrt{252}$).
  6. `downside_vol_63`: Biến động nửa dưới phía giảm 63 phiên (bắt giữ rủi ro đuôi trái).
  7. `mdd_126`: Mức sụt giảm tối đa từ đỉnh trong 126 phiên (Maximum Drawdown).
  8. `beta_126`: Hệ số rủi ro hệ thống Beta so với chỉ số VNINDEX 126 phiên.
  9. `liquidity_21`: Giá trị giao dịch khớp lệnh bình quân 21 phiên (VND/ngày).
* **Đóng gói dữ liệu đặc trưng:** Xuất bản tệp dữ liệu chuẩn hóa `feature_snapshots.parquet` (179.880 dòng) và `feature_snapshots.jsonl`.

### 1.4. Quy chuẩn Kiểm định Phiên Giao dịch (Session Audit) & Khóa Mã Băm Bất biến SHA256
* Xuất bản đầy đủ bộ 19 Artifacts C8 V2 tại `data/clustering/market/`:
  - `candidate_universe.csv`, `feature_readiness.csv`, `tradability_summary.csv`.
  - Kiểm toán phiên: `latest253_session_audit.csv`, `full_history_session_audit.csv`.
  - Kiểm toán chất lượng: `quality_summary.json`, `normalization_summary.json`.
  - Khóa mã băm SHA256: `manifest.json` bảo đảm tính bất biến của dữ liệu đầu vào.
* Nghiệm thu chất lượng dữ liệu: Đạt trạng thái `PASS` kiểm định tương thích với `scripts/verify_cafef_c8_results.py`.

---

## 2. MILESTONE M2: THỰC NGHIỆM ĐỐI CHUẨN ĐA THUẬT TOÁN & PHÂN CỤM THỊ TRƯỜNG (9 BƯỚC THỰC THI NOTEBOOK)
> **Mục đích của mốc M2 (Thị trường):** Đối chuẩn định lượng các thuật toán phân cụm (`K-Means`, `Ward`, `GMM`, `PCA+K-Means`) trên tập Train (`2016–2023`) và kiểm định ngoài mẫu trên Test (`2024–2025`) để tìm ra mô hình phân nhóm cổ phiếu tối ưu (`K-Means k=3`) dựa trên động lượng điều chỉnh theo rủi ro, đồng thời đánh giá độ ổn định nhãn cụm theo thời gian (`Temporal ARI`) trước khi đưa sang M3.
> Đối chiếu chuẩn xác theo Jupyter Notebook: [notebooks/M2_market_clustering_2016_2025.ipynb](../notebooks/M2_market_clustering_2016_2025.ipynb) (19 cells, 9 bước liên tục).

### Chi tiết 9 Bước Thực thi Phân hệ Thị trường:

#### Bước 0: Khởi tạo Môi trường, Thư viện và Cấu hình Siêu tham số
* Thiết lập mầm ngẫu nhiên bất biến: `SEED = 42`.
* Định danh 9 đặc trưng động lượng – rủi ro: `mom_21`, `mom_63`, `mom_126`, `mom_252`, `vol_63`, `downside_vol_63`, `mdd_126`, `beta_126`, `liquidity_21`.
* Cấu hình thư mục lưu trữ: `data/clustering/market/`.

#### Bước 1: Nạp Dữ liệu 9 Đặc trưng Thị trường từ C8 V2 Canonical
* Nạp dữ liệu từ tệp Parquet chuẩn hóa `data/clustering/market/canonical/feature_snapshots.parquet`.
* Quy mô dữ liệu: **179.880 dòng bản ghi** bao phủ 120 snapshot tháng (từ `2016-01-29` đến `2025-12-31`), theo dõi **1.499 mã cổ phiếu duy nhất**.

#### Bước 2: Khám phá Dữ liệu & Thống kê Ticker theo Năm
* Phân tích sự mở rộng của quy mô thị trường qua 10 năm:
  - Năm 2016: 685 mã hoạt động.
  - Năm 2020: 1.150 mã hoạt động.
  - Năm 2025: 1.410 mã sẵn sàng giao dịch.
* Xác nhận tính toàn vẹn và liên tục của chuỗi thời gian 120 tháng.

#### Bước 3: Áp dụng Bộ lọc Thanh khoản nhẹ (Light Liquidity Filter)
* Nhằm triệt tiêu hiện tượng cổ phiếu đóng băng giao dịch làm biến dạng hình học cụm:
  - Gắn nhãn `LIQUID` cho cổ phiếu có giao dịch thực thụ: tỷ lệ phiên khớp lệnh $> 50\%$ trong 63 phiên và `liquidity_21 >= 10.000.000 VND/ngày`.
  - Gắn nhãn `ILLIQUID` (-1) cho cổ phiếu kém thanh khoản.
  - Trung vị quy mô nhóm `LIQUID` đạt ~789 mã/tháng. Nhóm `ILLIQUID` được cô lập trong lúc huấn luyện và chỉ được gán vào tâm cụm gần nhất sau khi fit.

#### Bước 4: Biến đổi Không gian Đặc trưng T1 (Transform T1 per-snapshot)
* Biến đổi Point-in-Time độc lập tại từng snapshot tháng:
  1. Khử lệch thanh khoản: Áp dụng $\log(1 + \text{liquidity\_21})$.
  2. Cắt đuôi ngoại lai (Winsorization 1%–99%): Triệt tiêu cú sốc giá đơn lẻ.
  3. Chuẩn hóa Z-Score: Biến đổi về $\mu = 0, \sigma = 1$ độc lập per-snapshot, ngăn chặn tuyệt đối rò rỉ xuyên thời gian.

#### Bước 5: Phân tách Train/Test, Đối chuẩn 28 Cấu hình trên Tập Train & Kiểm định Ngoài Mẫu (Out-of-Sample) Thuật toán Hạng 1 trên Tập Test
* **Phân tách Dữ liệu Chuỗi thời gian (Time-Based Train/Test Split):**
  - **Tập Train (In-Sample / Development 2016–2023):** 96 snapshots tháng. Dùng để đối chuẩn 28 cấu hình và xác định cấu trúc cụm tối ưu.
  - **Tập Test (Out-of-Sample / Holdout 2024–2025):** 24 snapshots tháng. Dữ liệu ngoài mẫu hoàn toàn mới, dùng để kiểm định tính ổn định và chứng minh không bị Overfitting.
* **Khung 4 thuật toán đối sánh:** `KMeans Baseline`, `AgglomerativeClustering (Ward)`, `GaussianMixture (GMM)`, `PCA + KMeans` trên dải $k \in [2, 8]$ (28 cấu hình) trên tập Train.
* **Cơ chế Xếp Hạng Quy Chuẩn Hai Tầng (Two-Tier Hard Gate Ranking) trên Tập Train:**
  1. **Tầng 1 — Cổng Kiểm Định Khả Thi (Viability Gate):**
     $$\text{is\_viable} = (\text{mean\_min\_cluster\_ratio} \ge 0.05)$$
     Điều kiện logic `is_viable`: Cụm nhỏ nhất bình quân qua các kỳ phải chiếm $\ge 5\%$ số lượng cổ phiếu. Nếu vi phạm, đánh dấu `[DEGENERATE]` (Suy biến / Outlier Trap) và loại khỏi nhóm ứng viên thực tế.
  2. **Tầng 2 — Điểm Số Quy Chuẩn CQS (0–100):** Kết hợp cân bằng $50\% \text{ Normalized Silhouette} + 50\% \text{ Normalized DB (đảo chiều)}$.
  3. **Quy tắc Xếp hạng:** Nhóm `[VIABLE]` được ưu tiên đưa lên nửa đầu bảng theo CQS giảm dần.
* **Kết quả Bảng xếp hạng Thực nghiệm trên Tập Train (2016–2023):**
  - **HẠNG 1 & 2:** **`pca_kmeans` / `kmeans` ($k=3$)** — Trạng thái **`[VIABLE]`** | Điểm CQS = **$93.64$ / $93.30$** | Quy mô cụm nhỏ nhất = **$15.34\%$ / $15.58\%$** | Silhouette = $0.2536$ | Davies-Bouldin = $1.4584$.
  - **Hạng 3 & 4:** `kmeans` / `pca_kmeans` ($k=4$) — `[VIABLE]` | CQS = $88.71$ | Cụm min = $10.06\%$.
  - **Hạng 5 & 6:** `kmeans` / `pca_kmeans` ($k=2$) — `[VIABLE]` | CQS = $84.96$ | Cụm min = $33.89\%$.
* **Cấu hình Mô hình Nghiệm thu (Model Selection Contract):**
  - Khóa trực tiếp tham số: `CHOSEN_MODEL = 'K-Means'`, `CHOSEN_K = 3` (tuân thủ ADR D-DIR-01 / Model A v4).
* **Kiểm định Ngoài Mẫu (Out-of-Sample) Thuật toán K-Means (k=3) trên Tập Test (2024–2025):**
  - Đưa mô hình K-Means ($k=3$) sang dự đoán trên toàn bộ 24 tháng tập Test:
    - Silhouette Score (Trung vị): **$0.2599$** (vững chắc so với In-sample $0.2536$).
    - Davies-Bouldin Index (Trung vị): **$1.4521$** (phân tách cụm cực kỳ sắc nét).
    - Quy mô cụm nhỏ nhất: **$13.6\%$** (vượt xa ngưỡng Hard Gate $5.0\%$).
    - Temporal ARI: **$0.5574$** (ổn định thời gian rất cao).
  - **Kết luận:** Mô hình K-Means ($k=3$) không hề bị Overfitting trên tập Train mà khái quát hóa xuất sắc ngoài mẫu, trở thành mô hình phân cụm thị trường chính thức của dự án (Model A v4).

#### Bước 6: Đánh giá Độ ổn định Nhãn theo Thời gian (Temporal ARI)
* Đo lường tính kiên định của nhãn cụm qua 119 bước chuyển tiếp snapshot tháng liền kề với K-Means $k=3$.
* Chỉ số ARI trung bình đạt **$0.6358$** (trung vị $\approx 0.64$), chứng minh cấu trúc phân cụm 3 nhóm động lượng có độ ổn định thời gian cao, nhãn không bị hoán đổi hỗn loạn giữa các tháng.

#### Bước 7: Thống kê Quy mô Cụm & Đặc tả Hồ sơ Đặc trưng Từng Cụm (Cluster Profiling)
Phân tích hồ sơ kinh tế lượng của 3 cụm thị trường (K-Means $k=3$):
1. **Cụm Dẫn dắt Thị trường (Leading / Momentum Outperform):**
   - Động lượng giá 6 tháng (`mom_126`) và 12 tháng (`mom_252`) dương vượt trội, dòng tiền thanh khoản mạnh mẽ.
   - Chiếm tỷ trọng quy mô trung bình khoảng **$25\% - 35\%$** số mã giao dịch.
2. **Cụm Bình ổn / Tích lũy (Consolidating / Neutral):**
   - Động lượng đi ngang quanh mốc 0, biến động hẹp, tỷ lệ sụt giảm tối đa nông.
   - Chiếm tỷ trọng quy mô lớn nhất thị trường: khoảng **$45\% - 55\%$** số mã.
3. **Cụm Tụt hậu / Suy yếu (Lagging / Momentum Underperform):**
   - Động lượng giá âm sâu, rủi ro biến động giảm (`downside_vol_63`) và sụt giảm giá (`mdd_126`) rất cao.
   - Chiếm tỷ trọng quy mô khoảng **$15\% - 20\%$** số mã.

#### Bước 8: Xuất bản Tập Nhãn Phân Cụm 10 Năm & Đóng Gói Mô Hình Đại Diện K-Means (k=3)
* **1. Xuất bản Tập Nhãn Phân Cụm Chuỗi Thời Gian 10 Năm (Đầu vào cốt lõi duy nhất cho M3 Backtest):**
  - **Nguồn gốc dữ liệu:** Kế thừa nguyên vẹn 100% từ kết quả phân cụm động theo từng snapshot tháng ở Bước 6 và hồ sơ định danh kinh tế ở Bước 7 (`Dẫn dắt`, `Bình ổn`, `Tụt hậu`), **hoàn toàn KHÔNG tính toán hay phân cụm lại**.
  - **Bổ sung trường định danh phân vùng:** `df_clustered['split'] = np.where(df_clustered['as_of_date'].str[:4].astype(int) <= 2023, 'TRAIN', 'TEST')` giúp phân hệ M3 Backtest dễ dàng phân tách hiệu năng In-Sample (2016–2023) và Out-of-Sample (2024–2025).
  - **Tệp dữ liệu bàn giao:**
    - `data/clustering/market/market_clustering_labels_2016_2025.parquet` (179.880 dòng: 143.904 dòng TRAIN, 35.976 dòng TEST).
    - `data/clustering/market/market_clustering_labels_2016_2025.csv`.
* **2. Đóng Gói Mô Hình Đại Diện Toàn Cục `.joblib` (Phục vụ MLOps / Triển khai Web/App tương lai):**
  - **Mục đích sử dụng:** Tệp `.joblib` đóng vai trò là một mô hình tĩnh đại diện (Pooled Representative Model) phục vụ triển khai phần mềm (dự báo nhanh cho các dữ liệu mới từ năm 2026+ mà không cần chạy lại vòng lặp 10 năm lịch sử). **Tệp này không tham gia vào quá trình Backtest của M3.**
  - **Nguyên tắc đóng gói:** Thư viện `scikit-learn` yêu cầu gọi `.fit()` để xác định tọa độ tâm cụm trung bình (`cluster_centers_`). Để đảm bảo tính liêm chính học thuật và ngăn ngừa lỗi Data Leakage, lệnh `.fit()` chỉ gom dữ liệu đạt thanh khoản thuộc giai đoạn Train (`as_of_date <= 2023`, 113.880 dòng) để tính tâm cụm, tuyệt đối không fit trên dữ liệu Test (2024–2025).
  - **Metadata phiên bản:** `km_market.train_period_ = '2016-2023'`, `km_market.test_period_ = '2024-2025'`.
  - **Tệp mô hình bàn giao:** `data/clustering/market/market_kmeans_k3_model.joblib`.

---

# PHẦN III: THỰC THI CHUẨN HÓA M1 & M2 TÀI CHÍNH (FINANCIAL B-PIT WORKSTREAM)

## 1. MILESTONE M1: THU THẬP BCTC DSTOCK, NGÀY CÔNG BỐ 3 SỞ & TÍNH TOÁN 19 CHỈ SỐ QUÝ CHUẨN B-PIT
> **Mục đích của mốc M1 (Tài chính B-PIT):** Thu thập BCTC quý chuẩn VAS, kiểm định cân đối kế toán tuyệt đối và ghép nối ngày công bố thực tế (`publication_date`) theo chuẩn Point-in-Time nhằm loại bỏ hoàn toàn Look-ahead Bias, từ đó tính toán bộ 19 chỉ số tài chính quý khử mùa vụ (Rolling TTM & YoY) làm đầu vào cho M2 Tài chính và M3.
> Kế thừa phương pháp luận từ `docs/ke_hoach_thu_thap_va_tinh_toan_19_chi_so_tai_chinh.md` và các kịch bản `scripts/collect_dstock_financials.py`, `scripts/build_quarterly_indicators.py`.

### 1.1. Thu thập 15 Chỉ tiêu Kế toán Gốc Chuẩn VAS từ DStock Finfo API
* **Dữ liệu kế toán:** Thu thập từ DStock Finfo API bao phủ toàn bộ các quý từ 2015 đến 2025 (năm 2015 làm đệm 4 quý phục vụ rolling TTM và so sánh cùng kỳ YoY cho năm 2016).
* **Danh mục 15 chỉ tiêu gốc từ 3 báo cáo tài chính bắt buộc:**
  1. `code_100` (Mã VAS 100): Tài sản ngắn hạn (B01-DN).
  2. `code_110` (Mã VAS 110): Tiền và tương đương tiền (B01-DN).
  3. `code_131` (Mã VAS 131): Phải thu ngắn hạn của khách hàng (B01-DN).
  4. `code_140` (Mã VAS 140): Hàng tồn kho (B01-DN).
  5. `code_270` (Mã VAS 270): **Tổng cộng tài sản** (B01-DN).
  6. `code_300` (Mã VAS 300): **Nợ phải trả** (B01-DN).
  7. `code_310` (Mã VAS 310): Nợ ngắn hạn (B01-DN).
  8. `code_400` (Mã VAS 400): **Vốn chủ sở hữu** (B01-DN).
  9. `code_411` (Mã VAS 411): Vốn góp của chủ sở hữu (B01-DN).
  10. `code_10` (Mã VAS 10): **Doanh thu thuần về bán hàng & CCDV** (B02-DN).
  11. `code_11` (Mã VAS 11): Giá vốn hàng bán (B02-DN).
  12. `code_20` (Mã VAS 20): **Lợi nhuận gộp** (B02-DN).
  13. `code_50` (Mã VAS 50): Lợi nhuận kế toán trước thuế (B02-DN).
  14. `code_60` (Mã VAS 60): **Lợi nhuận sau thuế thu nhập doanh nghiệp** (B02-DN).
  15. `code_70` (Mã VAS 70): Lãi cơ bản trên cổ phiếu (EPS cơ bản báo cáo).
  16. *(Chỉ tiêu bổ trợ dòng tiền):* `code_cfo` (Mã VAS 20 trên B03-DN): Lưu chuyển tiền thuần từ hoạt động kinh doanh.
* **Kiểm định cân đối kế toán tuyệt đối:** Xác thực 100% bản ghi phải thỏa mãn phương trình kế toán:
  $$\text{Tổng tài sản (code\_270)} == \text{Nợ phải trả (code\_300)} + \text{Vốn CSH (code\_400)}$$
  $$\text{Doanh thu thuần (code\_10)} - \text{Giá vốn (code\_11)} == \text{Lợi nhuận gộp (code\_20)}$$
  Quy mô thu thập đạt **45.810 báo cáo quý cân đối** của **1.319 doanh nghiệp niêm yết**.

### 1.2. Thu thập Timestamp Công bố Thực tế (Point-in-Time) từ Cổng CBTT 3 Sở GDCK
* **Nguồn timestamp:** Cổng công bố thông tin điện tử của 3 Sở GDCK (HOSE `hsx.vn`, HNX và UPCoM CIMS `hnx.vn`).
* **Cơ chế xác định ngày khả dụng giao dịch (`usable_from_date`):**
  1. *Giai đoạn FY >= 2022:* Sử dụng ngày công bố điện tử thực tế từ cổng thông tin Sở/CafeF Disclosure.
  2. *Giai đoạn FY < 2022 (Lag Rule chuẩn hóa):* Do trước năm 2017 hệ thống CBTT điện tử chưa đồng bộ, áp dụng quy tắc độ trễ luật định: phiên giao dịch đầu tiên sau ngày chốt quý $+30$ ngày (Q1, Q3, Q4) hoặc $+60$ ngày (Q2 Bán niên soát xét).
  3. *Nguyên tắc Point-in-Time:* `usable_from_date` luôn là phiên giao dịch đầu tiên mở cửa **SAU** ngày công bố, triệt tiêu 100% rủi ro nhìn trước tương lai (*Look-ahead bias*).

### 1.3. Quy cách Tính toán Bộ 19 Chỉ số Tài chính Quý Khử Mùa vụ (Rolling TTM & YoY)
Để khử bỏ biến động mùa vụ giữa các quý trong năm:
* **Ma trận 4 Quý BCTC trong năm:**
  - $Q_1$ (Chốt 31/03): Cửa sổ trượt TTM $= Q_2(Y-1) + Q_3(Y-1) + Q_4(Y-1) + Q_1(Y)$; so sánh cùng kỳ $Q_1(Y) / Q_1(Y-1) - 1$.
  - $Q_2$ (Chốt 30/06): Cửa sổ trượt TTM $= Q_3(Y-1) + Q_4(Y-1) + Q_1(Y) + Q_2(Y)$; so sánh cùng kỳ $Q_2(Y) / Q_2(Y-1) - 1$.
  - $Q_3$ (Chốt 30/09): Cửa sổ trượt TTM $= Q_4(Y-1) + Q_1(Y) + Q_2(Y) + Q_3(Y)$; so sánh cùng kỳ $Q_3(Y) / Q_3(Y-1) - 1$.
  - $Q_4$ (Chốt 31/12): Cửa sổ trượt TTM $= Q_1(Y) + Q_2(Y) + Q_3(Y) + Q_4(Y)$ (Cả năm tài chính); so sánh cùng kỳ $Q_4(Y) / Q_4(Y-1) - 1$.
* **Bảng chi tiết 19 chỉ số tài chính tính toán theo quý:**
  1. `shares`: Số cổ phiếu lưu hành ($\text{code\_411} / 10.000$ theo chuẩn thị trường D-IND-01).
  2. `bvps`: Giá trị sổ sách mỗi cổ phần ($\text{code\_400} / \text{shares}$).
  3. `market_cap`: Vốn hóa thị trường ($\text{raw\_close} \times \text{shares}$).
  4. `eps_ttm`: Lãi cơ bản trên cổ phiếu 4 quý trượt ($\text{LNST}_{TTM} / \text{shares}$).
  5. `pe_ttm`: Hệ số giá trên thu nhập ($\text{raw\_close} / \text{eps\_ttm}$).
  6. `pb`: Hệ số giá trên giá trị sổ sách ($\text{raw\_close} / \text{bvps}$).
  7. `roe_ttm`: Tỷ suất sinh lời trên vốn chủ sở hữu trượt 4 quý ($\text{LNST}_{TTM} / \text{Vốn CSH bình quân}$).
  8. `roa_ttm`: Tỷ suất sinh lời trên tổng tài sản trượt 4 quý ($\text{LNST}_{TTM} / \text{Tổng tài sản bình quân}$).
  9. `gross_margin`: Biên lợi nhuận gộp quý đơn ($\text{code\_20} / \text{code\_10}$).
  10. `net_margin`: Biên lợi nhuận ròng quý đơn ($\text{code\_60} / \text{code\_10}$).
  11. `revenue_growth`: Tăng trưởng doanh thu cùng kỳ YoY ($Q_t / Q_{t-4} - 1$).
  12. `profit_growth`: Tăng trưởng lợi nhuận sau thuế cùng kỳ YoY ($Q_t / Q_{t-4} - 1$).
  13. `debt_to_equity`: Đòn bẩy tài chính Nợ/VCSH ($\text{code\_300} / \text{code\_400}$).
  14. `current_ratio`: Khả năng thanh toán hiện hành ($\text{code\_100} / \text{code\_310}$).
  15. `asset_turnover`: Vòng quay tổng tài sản TTM ($\text{Doanh thu}_{TTM} / \text{Tổng tài sản bình quân}$).
  16. `cfo_to_ni`: Chất lượng dòng tiền hoạt động kinh doanh ($\text{CFO} / \text{LNST}$).
  17. `f_score`: Điểm sức khỏe tài chính Piotroski F-Score (thang 0–9).
  18. `m_score`: Điểm rủi ro thao túng báo cáo tài chính Beneish M-Score.
  19. `z_score_dp`: Điểm an toàn kiệt quệ tài chính Altman Z-Score cải biên.

### 1.4. Xuất bản Bộ Dữ liệu Chuẩn Vàng 19 Chỉ số Quý (45.810 Dòng) & Trích xuất 9 Đặc trưng B-PIT
* **Xuất bản tệp chuẩn vàng:** `data/clustering/financial/quarterly_indicators_2016_2025.parquet` (và bản lưu trữ đối chứng tại `data/financial/`).
* **Trích xuất 9 đặc trưng phục vụ phân cụm Model B v4:**
  `roe_ttm`, `roa_ttm`, `gross_margin`, `net_margin`, `revenue_growth`, `profit_growth`, `debt_to_equity`, `current_ratio`, `asset_turnover`.

---

## 2. MILESTONE M2: THỰC NGHIỆM ĐỐI CHUẨN ĐA THUẬT TOÁN & PHÂN CỤM TÀI CHÍNH B-PIT (9 BƯỚC THỰC THI NOTEBOOK)
> **Mục đích của mốc M2 (Tài chính B-PIT):** Đối chuẩn 28 cấu hình phân cụm trên dữ liệu BCTC quý chuẩn B-PIT (Train `2016–2023`, Test `2024–2025`) để lựa chọn mô hình phân tách sức khỏe doanh nghiệp ổn định và cân bằng nhất (`K-Means k=2`: *Lành mạnh* vs *Kém hiệu quả*), đóng vai trò bộ lọc chất lượng cơ bản cho chiến lược M3.
> Đối chiếu chuẩn xác theo Jupyter Notebook: [notebooks/M2_financial_clustering_2016_2025.ipynb](../notebooks/M2_financial_clustering_2016_2025.ipynb) (19 cells, 9 bước liên tục).

### Chi tiết 9 Bước Thực thi Phân hệ Tài chính B-PIT:

#### Bước 0: Khởi tạo Môi trường, Thư viện và Cấu hình Siêu tham số
* Thiết lập `SEED = 42`.
* Định danh bộ 9 đặc trưng tài chính chuẩn B-PIT: `roe_ttm`, `roa_ttm`, `gross_margin`, `net_margin`, `revenue_growth`, `profit_growth`, `debt_to_equity`, `current_ratio`, `asset_turnover`.
* Cấu hình số cụm lựa chọn theo quy chuẩn: `K_BASELINE = 2`.

#### Bước 1: Nạp Dữ liệu 19 Chỉ số Tài chính Quý từ Parquet
* Nạp dữ liệu từ tệp Parquet chuẩn hóa `data/clustering/financial/quarterly_indicators_2016_2025.parquet`.
* Quy mô dữ liệu: **45.810 dòng bản ghi** bao phủ 44 kỳ quý BCTC, theo dõi **1.319 doanh nghiệp niêm yết**.

#### Bước 2: Khám phá Dữ liệu & Thống kê Doanh nghiệp theo Năm / Kỳ Quý BCTC
* Lọc chuỗi thời gian 40 kỳ quý chính thức từ `2016_Q1` đến `2025_Q4`.
* Số lượng doanh nghiệp công bố BCTC tăng dần đều đặn: từ ~850 doanh nghiệp (2016) lên ~1.200 doanh nghiệp (2024–2025).

#### Bước 3: Chuẩn bị Ma trận 9 Đặc trưng Chuẩn B-PIT & Kiểm tra Độ phủ
* Xác lập ma trận 9 chỉ số hoàn chỉnh (`complete cases only`).
* Loại bỏ các dòng khuyết thiếu cục bộ để đảm bảo thuật toán phân cụm không bị sai lệch cấu trúc toán học.

#### Bước 4: Biến đổi T1 theo từng Quý BCTC (Point-in-Time per-quarter)
* Chuẩn hóa độc lập tại từng kỳ quý BCTC:
  - Cắt đuôi ngoại lai (Winsorize 1%–99%) độc lập trên 9 biến tài chính.
  - Chuẩn hóa Z-Score per-quarter.
  - Bảo đảm nguyên tắc Point-in-Time: không sử dụng dữ liệu báo cáo tương lai để chuẩn hóa kỳ quá khứ.

#### Bước 5: Phân tách Train/Test, Đối chuẩn 28 Cấu hình trên Tập Train & Kiểm định Ngoài Mẫu (Out-of-Sample) Thuật toán Hạng 1 trên Tập Test
* **Phân tách Dữ liệu Chuỗi thời gian (Time-Based Train/Test Split):**
  - **Tập Train (In-Sample / Development 2016–2023):** 32 kỳ quý BCTC. Dùng để đối chuẩn 28 cấu hình và xác định cấu trúc phân cụm sức khỏe tài chính tối ưu.
  - **Tập Test (Out-of-Sample / Holdout 2024–2025):** 8 kỳ quý BCTC. Dữ liệu ngoài mẫu hoàn toàn mới, dùng để kiểm định tính ổn định của mô hình.
* **Áp dụng Quy chuẩn Hai Tầng trên Tập Train:**
  1. **Cổng Khả thi (Viability Gate):** $\text{is\_viable} = (\text{mean\_min\_cluster\_ratio} \ge 0.05)$ (cột logic `is_viable`).
     - Cấu hình $k \ge 6$ bị bẫy ngoại lai Outlier Trapping: cụm nhỏ nhất chỉ chiếm **$1.51\%$** $\to$ **Bị đánh dấu `[DEGENERATE]` và loại khỏi nhóm ứng viên thực tế**.
  2. **Điểm Quy chuẩn CQS:** Kết hợp $50\% \text{ Silhouette} + 50\% \text{ DB đảo chiều}$.
* **Kết quả Bảng xếp hạng Thực nghiệm Tài chính trên Tập Train (2016–2023):**
  - **Hạng 1 Bảng tổng sắp:** `pca_kmeans` ($k=3$) — `[VIABLE]` | CQS = $86.14$ | Cụm min = **$5.80\%$** (cận biên) | Silhouette = $0.2332$ | DB = $1.4780$.
  - **Hạng 2 (Chiến thắng Thực tế):** **`kmeans` ($k=2$)** — `[VIABLE]` | CQS = **$80.54$** | Cụm min = **$33.19\%$** | Silhouette = **$0.2351$** | DB = $1.7912$ | ARI = **$0.4865$**.
  - **Hạng 3:** `pca_kmeans` ($k=2$) — `[VIABLE]` | CQS = $80.22$ | Cụm min = $33.64\%$.
  - **Nhóm Suy biến (Bị loại):** `kmeans` ($k=3$) đạt CQS $87.15$ nhưng cụm min chỉ $4.54\% < 5.0\%$ $\to$ **Bị gắn cờ `[DEGENERATE]` (Hạng 17)**.

* **PHÂN TÍCH ĐỐI SÁNH CHUYÊN SÂU: `PCA + K-Means (k=3)` vs `K-Means (k=2)` TRONG TÀI CHÍNH:**

| Tiêu Chí Đánh Giá | PCA + K-Means ($k=3$) | K-Means ($k=2$) | Ý Nghĩa Thực Tiễn & Quyết Định |
| :--- | :---: | :---: | :--- |
| **Thứ hạng Tập Train** | **Hạng 1** | **Hạng 2** | `PCA+KMeans (k=3)` đạt CQS cao hơn nhờ DB ép nhỏ qua tầng PCA. |
| **Silhouette Tập Train (Trung vị)** | 0.2332 | **0.2351** | `K-Means (k=2)` có độ gắn kết cụm in-sample nhỉnh hơn. |
| **Silhouette Tập Test (Trung vị)** | 0.1809 | **0.2081** | **`K-Means (k=2)` vượt trội ngoài mẫu (+15.0%)**, chống suy thoái hiệu năng tốt hơn. |
| **Davies-Bouldin Tập Test (Trung vị)** | **1.7012** | 1.7170 | Khoảng cách DB ngoài mẫu giữa hai mô hình là tương đương nhau. |
| **Tỷ lệ Cụm Nhỏ Nhất Tập Train** | **5.80%** *(Cận biên)* | **33.19%** *(Rất an toàn)* | **Rủi ro lớn của $k=3$:** mấp mé ngưỡng suy biến 5.0%; bản $k=3$ thuần bị [DEGENERATE] (4.54%). |
| **Tỷ lệ Cụm Nhỏ Nhất Tập Test** | 23.24% | **48.09%** *(Lý tưởng)* | `K-Means (k=2)` đạt tỷ lệ phân bổ gần như 50–50 hoàn hảo trên tập Test. |
| **Temporal ARI Ngoài Mẫu (Test)** | 0.4855 | **0.5160** | `K-Means (k=2)` giữ nhãn bền vững hơn qua các quý BCTC (+6.3%). |

* **4 Lý do Quyết định Lựa chọn `K-Means (k=2)` làm Chuẩn Model B (Bundle v4):**
  1. **An toàn Tuyệt đối trước Rủi ro Suy biến Cụm:** Với $k=3$, không gian tài chính có xu hướng gom một nhóm nhỏ doanh nghiệp bất thường thành cụm thứ 3 ($5.8\%$), gây thiếu hụt nghiêm trọng cổ phiếu cho bước lọc M3. Với $k=2$, cụm nhỏ nhất luôn chiếm $\ge 33\%$.
  2. **Tổng quát hóa Vượt trội Ngoài Mẫu (Out-of-Sample Robustness):** Trên tập Test (2024–2025), `K-Means (k=2)` duy trì Silhouette đạt **$0.2081$** (cao hơn nhiều so với $0.1809$ của $k=3$), chứng minh mô hình không bị quá khớp (Overfitting).
  3. **Độ ổn định Nhãn Thời gian Cao (Temporal ARI):** Đạt **$0.5160$** ngoài mẫu, giúp danh mục M3 hạn chế tối đa việc đảo chuyển nhãn liên tục giữa các quý, giảm thiểu chi phí giao dịch tái cơ cấu danh mục.
  4. **Bản chất Kinh tế Tài chính & Nguyên lý Dao cạo Ockham:** Mục tiêu của Model B là **Bộ Lọc Chất Lượng Cơ Bản (Quality Gate)**: phân tách nhị phân trực quan giữa **Doanh nghiệp Lành mạnh (Healthy / Cluster 1)** và **Doanh nghiệp Kém hiệu quả / Rủi ro (Underperforming / Cluster 0)**, không cần thêm tầng biến đổi PCA gây nhiễu ý nghĩa kinh tế.

#### Bước 6: Đánh giá Độ ổn định Nhãn theo Thời gian (Temporal ARI)
* Tính toán chỉ số ARI đối sánh 39 bước chuyển tiếp quý BCTC liền kề với K-Means $k=2$.
* Chỉ số ARI trung vị đạt **$0.52$**, phản ánh đúng bản chất chu kỳ kinh doanh của doanh nghiệp: phân nhóm tài chính duy trì sự ổn định tương đối, không bị đảo lộn bất thường qua từng quý.

#### Bước 7: Thống kê Quy mô Cụm & Đặc tả Hồ sơ Đặc trưng Từng Cụm Tài chính (Cluster Profiling)
Phân tích hồ sơ tài chính 2 cụm (K-Means $k=2$):
1. **Cụm 0 — Doanh nghiệp Lành mạnh (Healthy / Strong Financials):**
   - Trung vị ROE TTM đạt $14.5\% - 18.2\%$, biên lợi nhuận ròng ổn định $> 8\%$, tỷ lệ Nợ/VCSH an toàn ($< 0.8$).
   - Chiếm tỷ trọng quy mô khoảng **$66.4\%$** số doanh nghiệp trên sàn.
2. **Cụm 1 — Doanh nghiệp Kém hiệu quả / Rủi ro cao (Weak / Distressed Financials):**
   - Trung vị ROE TTM sụt giảm sâu ($< 3\%$, thậm chí âm), biên lợi nhuận mỏng, tỷ lệ đòn bẩy nợ đột biến.
   - Chiếm tỷ trọng quy mô khoảng **$33.6\%$** số doanh nghiệp.

#### Bước 8: Xuất bản Tập Nhãn Phân Cụm Tài Chính 10 Năm & Đóng Gói Mô Hình Đại Diện K-Means (k=2)
* **1. Xuất bản Tập Nhãn Phân Cụm Chuỗi Thời Gian 10 Năm (Đầu vào cốt lõi duy nhất cho M3 Backtest):**
  - **Nguồn gốc dữ liệu:** Kế thừa nguyên vẹn 100% từ kết quả phân cụm động theo từng quý BCTC ở Bước 6 và hồ sơ định danh kinh tế ở Bước 7 (`Lành mạnh`, `Kém hiệu quả`), **hoàn toàn KHÔNG tính toán hay phân cụm lại**.
  - **Bổ sung trường định danh phân vùng:** `df_fin_clustered['split'] = np.where(df_fin_clustered['year'] <= 2023, 'TRAIN', 'TEST')` giúp phân hệ M3 Backtest dễ dàng phân tách hiệu năng In-Sample (2016–2023) và Out-of-Sample (2024–2025).
  - **Tệp dữ liệu bàn giao:**
    - `data/clustering/financial/financial_clustering_labels_2016_2025.parquet` (42.559 dòng: 33.525 dòng TRAIN, 9.034 dòng TEST).
    - `data/clustering/financial/financial_clustering_labels_2016_2025.csv`.
* **2. Đóng Gói Mô Hình Đại Diện Toàn Cục `.joblib` (Phục vụ MLOps / Triển khai Web/App tương lai):**
  - **Mục đích sử dụng:** Tệp `.joblib` đóng vai trò là một mô hình tĩnh đại diện (Pooled Representative Model) phục vụ triển khai phần mềm (chấm điểm nhanh sức khỏe tài chính cho các BCTC mới công bố trong tương lai mà không cần chạy lại vòng lặp 10 năm lịch sử). **Tệp này không tham gia vào quá trình Backtest của M3.**
  - **Nguyên tắc đóng gói:** Thư viện `scikit-learn` yêu cầu gọi `.fit()` để xác định tọa độ tâm cụm trung bình (`cluster_centers_`). Để đảm bảo tính liêm chính học thuật và ngăn ngừa lỗi Data Leakage, lệnh `.fit()` chỉ gom dữ liệu BCTC hợp lệ thuộc giai đoạn Train (`year <= 2023`, 33.525 dòng) để tính tâm cụm, tuyệt đối không fit trên dữ liệu Test (2024–2025).
  - **Metadata phiên bản:** `km_fin.train_period_ = '2016-2023'`, `km_fin.test_period_ = '2024-2025'`.
  - **Tệp mô hình bàn giao:** `data/clustering/financial/financial_kmeans_k2_model.joblib`.

---

# PHẦN IV: DANH MỤC ARTIFACTS & TỆP MÔ HÌNH BÀN GIAO M1 & M2

Toàn bộ các sản phẩm đã được kiểm tra, nghiệm thu và lưu trữ tại các đường dẫn tương đối chuẩn mực:

| Phân hệ | Loại tệp tin | Đường dẫn tệp tin | Mô tả chi tiết |
| :--- | :--- | :--- | :--- |
| **Thị trường** | Bảng xếp hạng M2 | `data/clustering/market/m2_market_algorithm_benchmark_leaderboard.parquet` | Bảng đối chuẩn 28 cấu hình theo Quy chuẩn Hai Tầng |
| **Thị trường** | Bảng xếp hạng CSV | `data/clustering/market/m2_market_algorithm_benchmark_leaderboard.csv` | Bảng đối chuẩn xuất định dạng CSV dễ đọc |
| **Thị trường** | Nhãn phân cụm Parquet | `data/clustering/market/market_clustering_labels_2016_2025.parquet` | Nhãn phân cụm 1.499 mã qua 120 snapshot tháng (179.880 dòng) |
| **Thị trường** | Nhãn phân cụm CSV | `data/clustering/market/market_clustering_labels_2016_2025.csv` | Nhãn phân cụm định dạng CSV |
| **Thị trường** | **Mô hình Huấn luyện** | **`data/clustering/market/market_kmeans_k3_model.joblib`** | **Mô hình K-Means k=3 hoàn chỉnh chuẩn scikit-learn** |
| **Tài chính** | Bảng xếp hạng M2 | `data/clustering/financial/m2_financial_algorithm_benchmark_leaderboard.parquet` | Bảng đối chuẩn 28 cấu hình tài chính theo Quy chuẩn Hai Tầng |
| **Tài chính** | Bảng xếp hạng CSV | `data/clustering/financial/m2_financial_algorithm_benchmark_leaderboard.csv` | Bảng đối chuẩn tài chính xuất định dạng CSV |
| **Tài chính** | Nhãn phân cụm Parquet | `data/clustering/financial/financial_clustering_labels_2016_2025.parquet` | Nhãn phân cụm 1.319 mã qua 40 kỳ quý BCTC (45.810 dòng) |
| **Tài chính** | Nhãn phân cụm CSV | `data/clustering/financial/financial_clustering_labels_2016_2025.csv` | Nhãn phân cụm định dạng CSV |
| **Tài chính** | **Mô hình Huấn luyện** | **`data/clustering/financial/financial_kmeans_k2_model.joblib`** | **Mô hình K-Means k=2 hoàn chỉnh chuẩn scikit-learn** |
| **Tài chính** | Bộ chỉ số quý sơ cấp | `data/clustering/financial/quarterly_indicators_2016_2025.parquet` | 19 Chỉ số tài chính quý đã khử mùa vụ TTM & YoY |

---

# PHẦN V: MASTER SCHEMA M3 — KẾ HOẠCH TỔNG THỂ KẾT HỢP DỮ LIỆU, BACKTEST, DASHBOARD VÀ BÁO CÁO TÁI LẬP
> **Mục đích của mốc M3 (Chiến lược, Backtest, Dashboard & Báo cáo):** Kết hợp 2 phân hệ phân cụm M2 thành chiến lược `COMBINED` (*Cụm Dẫn dắt Thị trường ∩ Cụm Lành mạnh Tài chính*, **Hysteresis Buffer: mua mới Top 30% / giữ lại Top 50%** theo 6 tiêu chí `MC1–3` & `FC1–3`), tiến hành Backtest Point-in-Time có **phí giao dịch thực tế TTCK VN (Mua `0.15%` + Bán `0.25%`)** (tách biệt Train/Test) để kiểm chứng xem chiến lược phân cụm có vượt trội hơn `VNINDEX`, `Equal-weight` và `Momentum-only` hay không, đồng thời đóng gói Dashboard trực quan hóa và Báo cáo kỹ thuật tái lập kết quả.
> Nội dung kế hoạch chi tiết M3 được tích hợp nguyên bản từ tài liệu gốc [M3/KE_HOACH_M3_SCHEMA_GITHUB.md](../M3/KE_HOACH_M3_SCHEMA_GITHUB.md) nhằm đảm bảo $100\%$ tính thống nhất phương pháp luận, các chốt chặn Point-in-Time, engine backtest 4 bước và hợp đồng dữ liệu GitHub.

---

**Dự án:** DELTA — Phân cụm động lượng điều chỉnh theo rủi ro cho cổ phiếu Việt Nam
**Kho mã nguồn:** `trongnguyen1010/Risk-Adjusted-Momentum-Clustering`
**Nhánh M3 tham chiếu:** `feature/indicators-v1`
**Nhánh M2/handoff tham chiếu:** `m2-clustering-experiment`
**Phiên bản kế hoạch:** cập nhật output contract + input contract theo GitHub và các quyết định của chủ dự án ngày 26/10/2026; bản rà soát + sync code 03/11/2026 (xem "Ghi chú rà soát 03/11/2026" ngay bên dưới)
**Trạng thái:** M3 Development + Holdout ĐÃ CHẠY, VERIFY VÀ SEAL (04/11/2026, code `c9c1f5f`, config LOCKED); Final Evaluation NOT_READY; M3-C PARTIAL; M3-B chưa làm
**Phạm vi:** M3-A Danh mục và backtest + M3-B Dashboard (Web Fullstack) + M3-C Báo cáo và khả năng tái lập

## GHI CHÚ RÀ SOÁT 03/11/2026

Bản này sửa trên commit `f507a3e`. Các thay đổi gồm làm rõ hoặc bổ sung. R1 và R7 thay đổi nội dung quyết định và đã được Nguyenex chốt ngày 03/11/2026 theo đề xuất rà soát; tất cả R1–R8 được ghi thành ADR `D-M3-01` trong `docs/DECISIONS.md`. Code/config đã sync cùng commit với bản này; trạng thái chạy và hướng dẫn cho nhóm trưởng nằm ở `M3_READINESS.md`.

| # | Mục | Thay đổi | Lý do |
|---|---|---|---|
| R1 | 3.1.5, 5.2.A, 36.1 | `cutoff(t) = max(30/04/(t+1), ngày usable theo Q-date)` — **ĐÃ KHÓA (D-M3-01)** | Với cutoff 30/04 cố định, FY < 2022 (usable sau 30/06/(t+1)) không có báo cáo nào để fit → B-PIT không xây được cho Development |
| R2 | 3.4.1, 5.2.A, 36.3 | Thứ tự Financial cluster (median ROE, tie D/E) tính trên tập fit B-PIT tại cutoff và đóng băng trong artifact | Tránh tính profile bằng báo cáo chưa usable tại decision_date |
| R3 | 3.9, 4, 36.4 | Segment boundary chuyển ĐỀ XUẤT → ĐÃ KHÓA; ghi hệ quả của `segment_end_date` Development = 2023-12-29 | Đầu tài liệu và Mục 36 đã ghi là khóa; Mục 3.9/Mục 4 chưa sync |
| R4 | 3.5.3, 3.7 | `N_candidates` đếm SAU khi loại `FINANCIAL_CRITERIA_MISSING`; N_min và `n_select` dùng cùng một N | Trước đây không nói rõ, có thể mở vị thế khi thực tế < 10 mã được chấm điểm |
| R5 | 3.8.6, 10.5.1 | Thiếu dữ liệu trần/sàn → fail-closed, flag `LIMIT_DATA_MISSING` | Tránh mặc định khớp lệnh khi không kiểm tra được Q12 |
| R6 | 3.4.7, 3.5.3, 5.3, 16.10 | Persist `universe_audit_<strategy>.csv` | Cần cho báo cáo tỷ lệ loại theo lý do, giải thích `UNIVERSE_TOO_SMALL`, và cho Notebook 01/02 của M3-C |
| R7 | 4, 31, 36 | M2 K=2: chỉ báo cáo số ứng viên, không chạy backtest — **ĐÃ KHÓA (D-M3-01)** | Development 42/60 tháng < 10 ứng viên → backtest gần như luôn `UNIVERSE_TOO_SMALL` |
| R8 | 31 (Giai đoạn 0, 3), 36.4 | ADR là bước đầu tiên; chạy lại feasibility (chỉ đếm) với B-PIT trước LOCKED | Các số Va (13/60 tháng < 10) đều đo trên B v4 |

## CẬP NHẬT QUYẾT ĐỊNH M3-A

Các decision M3 đã được owner phê duyệt có ưu tiên cao hơn các proposal hoặc mô tả cũ trong tài liệu.

Từ ngày 02/11/2026, decision queue Q1–Q17 và Q-date được coi là đã khóa về methodology theo nội dung chi tiết tại Mục 3, Mục 13, Mục 17 và Mục 36. Việc methodology đã khóa không đồng nghĩa implementation/input đã READY; các dependency kỹ thuật vẫn phải PASS trước official run.

Các điểm chính hiện hành:
- A v4, k=3, là Market model chính thức; M2 K=2 giữ làm legacy/research control, chỉ báo cáo số ứng viên, không chạy backtest (R7, D-M3-01).
- Financial clustering chính thức cho official M3 là B-PIT; hiện CHƯA READY cho tới khi build + audit + pin hoàn tất. Cutoff B-PIT = max(30/04/(t+1), ngày usable theo Q-date) (R1, D-M3-01).
- Market và Financial là hai hệ clustering độc lập; M3 chỉ kết hợp ở tầng strategy/portfolio.
- Combined Candidate Universe sử dụng Market leading cluster ∩ Financial leading cluster (Cụm Dẫn dắt Thị trường giao với Cụm Dẫn dắt Tài chính / Cụm Lành mạnh) sau các PIT/eligibility gate.
- ILLIQUID bị loại khỏi traded universe của M3.
- MC1 = động lượng 6 tháng (mom_126); MC2 = biến động giảm 63 phiên (downside_vol_63, thấp hơn tốt hơn); MC3 = thanh khoản/giá trị giao dịch 21 phiên (liquidity_21).
- FC1 = ROE; FC2 = Piotroski F-score; FC3 = Z-score; missing một phần → percentile 0.5 + flag, thiếu cả ba → loại khỏi Financial scoring.
- Combined score = 0.5 × S_market + 0.5 × S_fin; hòa điểm → liquidity_21 cao hơn → ticker A→Z.
- **Quy tắc chọn danh mục & giảm đảo danh mục (`Hysteresis Buffer`):** Mua mới trong **Top 30%** (`N_min = 10` cho `Combined`); với các mã đang nắm giữ từ kỳ trước, nếu vẫn nằm trong vùng giao `COMBINED` và giữ thứ hạng **Top 50%** thì ưu tiên giữ lại trước khi lấp đầy chỗ trống bằng các mã Top 30% mới.
- **Phí giao dịch thực tế TTCK Việt Nam (Áp dụng chính thức):** Chiều mua **`0.15%` (`15 bps`)**, chiều bán **`0.25%` (`25 bps` = `0.15%` phí môi giới + `0.10%` thuế bán)**, tính trên phần tỷ trọng thực sự mua mới hoặc bán ra tại mỗi kỳ tái cân bằng.
- Financial runtime PIT (DATE_ONLY): lọc `publication_date < decision_date` (tương đương `usable_from_date <= decision_date`, chỉ dùng từ phiên đầu tiên sau ngày công bố), sau đó chọn kỳ báo cáo mới nhất (`max(year, quarter)`).
- FY >= 2022 dùng disclosure date CafeF đã audit; FY < 2022 dùng lag rule phiên đầu tiên sau 30/06 năm t+1; mốc 30/04 chỉ là sensitivity check.
- Financial staleness: FY t hết hiệu lực khi FY t+1 usable hoặc vượt hard cap 18 tháng sau period_end, điều kiện nào đến trước.
- Execution sử dụng phiên giao dịch hợp lệ kế tiếp; volume 0 chặn hai chiều; close = ceiling chặn BUY; close = floor chặn SELL.
- Q17 dùng derived adjusted-price repair cho one-session glitch, không sửa source data.
- Main return basis = adj_close; VNINDEX là price index và phải disclosure basis mismatch.
- Secondary price-only = NOT_READY do chưa có corporate-action readiness; không block main adj_close backtest.
- Main transaction cost = 0, slippage = 0. Cost sensitivity 15/30 bps chuyển sang PHẦN MỞ RỘNG.
- Segment boundary dùng strict isolation: Target vẫn tạo/lưu nếu decision_date nằm trong segment; nếu execution_date > segment_end thì không execution và không dùng giá ngoài segment.
- Missing valuation price dùng PRICE_STALE. DELISTED_EXIT là PHẦN MỞ RỘNG, chưa implement.
- Development (Tập Train / In-Sample) = 96 snapshots 2016-01-29 → 2023-12-29 (8 năm); Holdout (Tập Test / Out-of-Sample) = 24 snapshots 2024-01-31 → 2025-12-31 (2 năm); Tổng cộng = 120 snapshots 10 năm..
- Holdout chỉ được coi là sạch đối với portfolio-rule/return-based evaluation; không tuyên bố hoàn toàn unseen đối với toàn bộ upstream model-selection history.
- VNINDEX là benchmark chính thức.
- Final Evaluation bắt đầu từ snapshot cuối tháng 01/2026; exact end date phải được khóa sau readiness audit và trước khi xem Final performance. Sharpe chỉ báo cáo ở Final.

Các decision trên phải được sync vào docs/DECISIONS.md, config và code tương ứng trước official run. Chi tiết trạng thái xem Mục 36 — Trạng thái hiện tại.

---

# 0. CÁCH ĐỌC TÀI LIỆU

Tài liệu dùng các trạng thái sau:

- **ĐÃ KHÓA / KẾ THỪA:** đã có căn cứ từ M1, M2, kho mã nguồn hoặc quyết định trước đó; không được tự đổi.
- **ĐÃ ĐƯỢC CHỦ DỰ ÁN DUYỆT:** quyết định đã được chốt cho M3.
- **ĐỀ XUẤT:** phương án triển khai hợp lý nhưng chưa được coi là quyết định cuối.
- **CẦN QUYẾT ĐỊNH CỦA CHỦ DỰ ÁN / MENTOR:** chưa đủ căn cứ để tự chọn; nhiệm vụ liên quan phải dừng nếu quyết định này ảnh hưởng trực tiếp đến kết quả.

Mỗi nhiệm vụ đều có:

1. Mục tiêu;
2. Trạng thái / căn cứ quyết định;
3. Đầu vào bắt buộc;
4. Đầu ra mong đợi;
5. Công cụ / tệp liên quan;
6. Các bước thực hiện theo thứ tự;
7. Kiểm tra / xác nhận;
8. Điều kiện chuyển bước;
9. Bàn giao sang nhiệm vụ tiếp theo.

Không được bỏ qua điều kiện chuyển bước chỉ vì mã nguồn “vẫn chạy được”.

---

# 1. TÀI LIỆU NGUỒN BẮT BUỘC

M3 ưu tiên các tài liệu và decision được cập nhật gần nhất trên nhánh M3 hiện hành.

Khi các tài liệu có nội dung khác nhau, áp dụng thứ tự ưu tiên:

```text
Owner decision / DECISIONS.md
        ↓
M3_PLAN.md
        ↓
M3_MENTOR_QUESTIONS.md
        ↓
config đã LOCKED
        ↓
tài liệu kế hoạch tổng hợp này
```

Tài liệu kế hoạch tổng hợp này không được tự ghi đè owner decision hoặc M3 decision mới hơn trên Git.

## 1.1. `docs/DECISIONS.md`

Đây là nơi ghi các quyết định đã được owner phê duyệt.

Các decision M3 mới hơn phải được ưu tiên hơn proposal cũ trong plan.

Hiện đã có:

```text
D-DIR-01 — 26/10/2026
```

Theo D-DIR-01 hiện đang có trên Git:
- A v4 là Market clustering model chính thức cho M2/M3;
- B v4 được ghi là Financial clustering model hiện hành tại thời điểm 26/10/2026;
- M2 K=2 được giữ làm legacy/research control;
- historical artifacts cũ không bị xóa;
- các giới hạn của model phải được báo cáo minh bạch.

Owner decision ngày 02/11/2026 đã chọn B-PIT cho official M3 để xử lý timing leakage. Decision mới này phải được ghi thành ADR/decision mới trên Git, và đây là bước đầu tiên của Giai đoạn 0 (Mục 31) vì theo thứ tự precedence ở trên, `DECISIONS.md` có ưu tiên cao nhất; cho tới khi Git sync, D-DIR-01 vẫn là historical Git record nhưng không được dùng để phủ quyết owner decision mới hơn.

Một nội dung đã được ghi thành owner decision trong `DECISIONS.md` không được tiếp tục trình bày như một câu hỏi chưa chốt trong kế hoạch M3.

## 1.2. `M3/M3_PLAN.md`

Đây là tài liệu M3 chính để xác định:

- phạm vi M3, M3-B, M3-C;
- Development / Holdout / Final Evaluation;
- strategy definitions;
- Candidate Universe;
- portfolio construction;
- execution assumptions;
- benchmark;
- decision queue Q1–Q17;
- trình tự triển khai M3.

Các nội dung trong `M3_PLAN.md` có trạng thái proposal/open không được tự coi là đã khóa.

## 1.3. `M3/M3_MENTOR_QUESTIONS.md`

Tài liệu này là nguồn của các proposal Q1–Q17/Q-date trước khi owner chốt.

Từ decision ngày 02/11/2026, các proposal được chọn trong decision queue đã trở thành methodology đã khóa theo kế hoạch này. Các câu trả lời/decision vẫn phải được ghi đồng bộ vào `docs/DECISIONS.md`/ADR và config trên Git để repository trở thành authority thực thi.

Phải phân biệt:

```text
owner decision đã chốt
≠
config/code đã sync
≠
runtime/input đã READY
```

Official backtest chỉ được chạy khi cả decision, implementation/config và readiness gate tương ứng đều PASS.

## 1.4. `configs/experiments/m3_strategy_v1.json`

Đây là config thực thi của strategy M3.

Config đã được sync theo các quyết định đã khóa (03/11/2026) và đang ở:

```text
status = READY_TO_LOCK_AFTER_BPIT
```

Nghĩa là mọi rule đã đúng methodology; chỉ còn thiếu B-PIT artifact được build, audit và pin vào `financial_pit` (artifact + labels_sha256). Chừng nào status chưa là `LOCKED`, `run_m3.py` chỉ cho chạy `--targets-only`.

Trước official Development/Holdout run, config phải tối thiểu phản ánh:

```text
market_model = A v4, k=3
financial_model = B-PIT đã pin (Model B v4, k=2)
market_rule = leading
financial_rule = leading
n_min = 10
stale_months = 18
combined_weight_market = 0.5
top_share = 0.3
main price basis = adj_close
main transaction cost = 0
main slippage = 0
segment boundary = strict isolation
```

Các scenario 15/30 bps không thuộc main config/run hiện tại; chuyển sang phần mở rộng.

Chỉ khi config đã sync, chuyển sang:

```text
status = LOCKED
```

và config hash đã được pin thì mới được sử dụng cho official Development/Holdout run.

## 1.5. Tài liệu M3-B hiện hành

M3-B phải bám kiến trúc product/web hiện hành của repository:

```text
web/frontend
→ Next.js

web/backend
→ FastAPI
```

M3-B là read-only product/presentation layer.

Không dùng tài liệu hoặc implementation dashboard legacy để ghi đè kiến trúc M3-B hiện hành.

## 1.6. Nguyên tắc precedence

Nếu phát hiện khác biệt giữa:

```text
kế hoạch tổng hợp hiện tại
vs
Git M3 mới hơn
```

thì:

1. xác định trạng thái của nội dung trên Git;
2. nếu là owner-approved decision → cập nhật kế hoạch theo decision đó;
3. nếu chỉ là proposal → giữ trạng thái OPEN/PROPOSED;
4. không tự biến proposal thành decision;
5. không dùng tài liệu Git cũ hơn để ghi đè decision M3 mới hơn.

---

# 2. KIẾN TRÚC NGHIÊN CỨU M3

## 2.1. Hai hệ phân cụm độc lập

```text
DỮ LIỆU THỊ TRƯỜNG
    ↓
Tiền xử lý dữ liệu thị trường
    ↓
Phân cụm thị trường
    ↓
K_market
    ↓
Nhãn phân cụm thị trường
```

và:

```text
DỮ LIỆU TÀI CHÍNH
    ↓
Tiền xử lý dữ liệu tài chính
    ↓
Phân cụm tài chính
    ↓
K_financial
    ↓
Nhãn phân cụm tài chính
```

M3 không được làm:

```text
Đặc trưng thị trường thô
+
Đặc trưng tài chính thô
→ gộp thành một bộ đặc trưng
→ phân cụm lại
→ chọn một K chung
```

## 2.2. Phần kết hợp nằm ở bước ra quyết định danh mục

```text
Nhãn phân cụm thị trường tại ngày t
        +
Nhãn phân cụm tài chính mới nhất đã thực sự có tại ngày t
        ↓
Căn chỉnh theo thời gian và PIT
        ↓
Chọn Market leading cluster theo profile (Cụm Dẫn dắt Thị trường)
        +
Chọn Financial leading cluster theo profile (Cụm Dẫn dắt Tài chính / Cụm Lành mạnh)
        ↓
Market Eligible Pool (Leading) ∩ Financial Eligible Pool (Leading)
        ↓
CANDIDATE UNIVERSE
        ↓
Tính 3 tiêu chí thị trường + 3 tiêu chí tài chính
        ↓
Áp dụng quy tắc xếp hạng kết hợp đã được khóa
        ↓
Chọn 30% số mã đứng đầu, làm tròn lên
        ↓
Phân bổ trọng số bằng nhau
        ↓
Mô phỏng giao dịch ở giá đóng cửa của phiên hợp lệ kế tiếp
        ↓
Backtest danh mục
```

Candidate Universe phải được tạo **trước** khi tính MC1–MC3 và FC1–FC3. Sáu tiêu chí dùng để xếp hạng các mã đã đủ điều kiện, không dùng để tự định nghĩa eligibility.

## 2.3. Vai trò của năm chiến lược

### Chiến lược chính — Kết hợp thị trường và tài chính

Combined kết hợp Market và Financial theo PIT, eligibility, scoring và ranking đã khóa.

Candidate Universe:

```text
Market Eligible Pool
∩
Financial Eligible Pool

```

### Đối chứng 1 — Equal-weight

Equal-weight sử dụng toàn bộ universe có giao dịch theo contract của strategy.

Không sử dụng Market/Financial ranking và không chọn top 30%.

Toàn bộ mã hợp lệ được phân bổ equal weight.

### Đối chứng 2 — Momentum-only

Momentum-only sử dụng universe có giao dịch và mom_126 hợp lệ.

Các mã được xếp hạng theo mom_126, chọn top 30% và phân bổ equal weight.

Financial signal/ranking không tham gia tạo Target Portfolio.

### Đối chuẩn chính thức

M3 hiện chỉ sử dụng **VNINDEX** làm benchmark chính thức để so sánh với kết quả backtest của chiến lược Combined.

VNINDEX là benchmark, không phải strategy thứ tư.

Ba strategy M3 hiện tại gồm (đã lược bỏ `market_only` và `financial_only` để tập trung vào đối chứng thị trường & động lượng):
```
combined
equal_weight
momentum_only
```
---

## BẢNG THUẬT NGỮ VÀ BIẾN CỐT LÕI M3-A

Bảng này giải thích các khái niệm xuất hiện xuyên suốt M3. Các công thức và biến kỹ thuật chi tiết của backtest được trình bày tại **Bảng các biến tính toán trong 4 bước M3** sau Mục 7.

| Thuật ngữ / biến | Ý nghĩa | Dạng |
| :--- | :--- | :--- |
| `ticker` | Mã cổ phiếu. | Chuỗi |
| `decision_date` | Ngày strategy sử dụng thông tin đã hợp lệ tại thời điểm đó để lựa chọn cổ phiếu và tạo Target Portfolio. | Ngày |
| `execution_date` | Phiên giao dịch hợp lệ đầu tiên sau `decision_date`, dùng để thực hiện rebalance theo execution contract. | Ngày |
| `market_cluster` | Cụm thị trường của ticker tại `decision_date`, do Market clustering upstream tạo. | Nhãn cụm |
| `fiscal_year` | Năm tài chính mà Financial state tương ứng đại diện. | Năm |
| `usable_from_date` | Ngày sớm nhất Financial state của một `fiscal_year` được phép sử dụng trong M3 theo PIT. | Ngày |
| `selected_fiscal_year` | Năm tài chính được M3 chọn trong số các năm đã thỏa `usable_from_date <= decision_date`; theo implementation hiện tại là `max(usable_financial_years)`. | Năm |
| `financial_cluster` | Cụm tài chính của ticker tương ứng với `selected_fiscal_year`. | Nhãn cụm |
| `ILLIQUID` | Trạng thái upstream gắn cho mã có thanh khoản thấp. Rule Git hiện mô tả mã là kém thanh khoản khi trong cửa sổ 63 phiên có hơn 50% phiên không khớp lệnh hoặc giá trị giao dịch dưới 10 triệu đồng/ngày. Theo decision Q2 đã khóa, ILLIQUID bị loại khỏi traded universe của M3. | Trạng thái thanh khoản |
| `traded universe` | Tập ticker cơ sở được phép tham gia bước selection tại `decision_date`. Theo decision Q2 đã khóa, tập này được tạo từ Market snapshot và loại các ticker `ILLIQUID`. Đây là selection-time universe, không có nghĩa một lệnh BUY/SELL chắc chắn thực hiện được tại `execution_date`. | Tập ticker |
| `Market Eligible Pool` | Tập ticker thỏa các điều kiện của nhánh Market, gồm liquidity/eligibility và Market cluster rule tương ứng. | Tập ticker |
| `Financial Eligible Pool` | Tập ticker có Financial state hợp lệ theo PIT và thỏa các điều kiện Financial eligibility/cluster rule tương ứng. | Tập ticker |
| `Candidate Universe` | Tập ticker thực tế được một strategy đưa vào bước ranking/selection. Universe này phụ thuộc strategy; ví dụ Combined dùng `Market Eligible Pool ∩ Financial Eligible Pool`. | Tập ticker |
| `N_candidates` / `candidates` | Số ticker trong Candidate Universe của strategy tại kỳ tương ứng. | Số nguyên |
| `Target Portfolio` / `target` | Danh mục mà strategy muốn nắm giữ sau rebalance, biểu diễn bằng mapping `ticker → target_weight`. | Mapping |
| `Current Portfolio` | Danh mục thực tế đang được engine nắm giữ trước rebalance của kỳ hiện tại, gồm `cash`, `values[ticker]` và `marks[ticker]`. | State |
| `Actual Holdings` | Trạng thái danh mục thực tế sau khi các BUY/SELL executable đã được xử lý; có thể khác Target Portfolio do failed trade hoặc scaling. | State / output weight |
| `tradable(ticker, date, side)` | Kiểm tra tại `execution_date` xem một lệnh BUY hoặc SELL cụ thể có thực hiện được hay không theo price, volume và ceiling/floor rule. Khác với `traded universe`, vốn được dùng ở bước selection tại `decision_date`. | Boolean |

Cần phân biệt:

```text
traded universe
→ Bước 1
→ decision_date
→ ticker có được phép tham gia selection universe hay không

tradable(...)
→ Bước 2
→ execution_date
→ một lệnh BUY/SELL cụ thể có thực hiện được hay không
```
---

# 3. CÁC QUY TẮC

Phần này tập hợp và chuẩn hóa các quy tắc vận hành của M3 thành một hệ thống thống nhất, bao gồm: tính toàn vẹn thời gian và dữ liệu tài chính (PIT, Staleness), điều kiện thanh khoản, eligibility theo từng strategy, tiêu chí chấm điểm, quy tắc chọn top 30%, ngưỡng quy mô tối thiểu, quy tắc khớp lệnh thực thi và quy tắc kết thúc segment/run.

Các giá trị thuộc decision queue vẫn ở trạng thái OPEN/PROPOSED phải được phân biệt với rule đã được owner/mentor khóa. Việc một proposal đã được hiện thực trong code hoặc có mặt trong config không tự làm proposal đó trở thành official methodology.

---

## 3.1. Quy tắc thời gian và Point-in-Time (PIT)

### 3.1.1. Lịch ra quyết định hàng tháng

M3 dùng lịch ra quyết định hàng tháng dựa trên các mốc dữ liệu thị trường hợp lệ.

### 3.1.2. Dữ liệu tài chính có lịch công bố riêng

Dữ liệu tài chính có thể cập nhật theo quý, nửa năm hoặc năm và luôn có độ trễ công bố. Vì vậy không được ép mốc tài chính phải trùng ngày với mốc thị trường.

### 3.1.3. Ghép theo Financial state hợp lệ tại thời điểm quyết định

`decision_date` là ngày ra quyết định của M3.

Tại mỗi `decision_date = t`:

```text
market_cluster
= nhãn phân cụm thị trường tại t

usable_financial_years
= mọi fiscal_year có usable_from_date <= decision_date

selected_fiscal_year
= max(usable_financial_years)

financial_cluster
= Financial state tương ứng với selected_fiscal_year
```

Nếu không có `fiscal_year` nào thỏa:

```text
usable_from_date <= decision_date
```

thì:

```text
FINANCIAL_NOT_AVAILABLE
```

Financial PIT của M3 thực hiện theo thứ tự:

```text
usable_from_date <= decision_date
↓
lọc các fiscal_year đã usable
↓
selected_fiscal_year = max(fiscal_year)
↓
lấy Financial state tương ứng
```

Ý nghĩa của hai trường thời gian:

```text
usable_from_date
→ xác định record tài chính của từng fiscal_year
  đã hợp lệ để sử dụng tại decision_date hay chưa

fiscal_year
→ xác định năm tài chính mới nhất
   trong số các năm đã được phép sử dụng
```

Ví dụ:

```text
FY2022
usable_from_date = 2023-03-13

FY2023
usable_from_date = 2024-03-11
```

Tại:

```text
decision_date = 2024-03-08
```

thì:

```text
usable_financial_years = {2022}
selected_fiscal_year = 2022
```

Tại:

```text
decision_date = 2024-03-11
```

thì:

```text
usable_financial_years = {2022, 2023}
selected_fiscal_year = 2023
```

Không dùng `period_end` thay cho `usable_from_date` để xác định Financial data đã được phép sử dụng tại `decision_date` hay chưa.

### 3.1.4. Quy tắc xác định usable_from_date của BCTC năm — Q-date

Canonical rule:
- FY >= 2022: dùng disclosure date CafeF đã audit; usable_from_date là phiên giao dịch hợp lệ đầu tiên sau ngày công bố hợp lệ.
- FY < 2022: không dùng historical CafeF disclosure date làm canonical; BCTC năm t usable từ phiên giao dịch hợp lệ đầu tiên sau 30/06 năm t+1.
- Mốc 30/04 chỉ dùng cho sensitivity/robustness check riêng, không thay canonical rule 30/06.

M3 chính thức lọc `date_source` khi đọc availability. FY trước 2022 nhận `LAG_RULE`. FY từ 2022 nhận
`CAFEF_DISCLOSURE`. Nếu artifact nguồn có dòng `LAG_RULE` từ FY2022, dòng đó không tạo ngày usable cho build B-PIT,
feasibility hoặc runtime B-PIT. Giữ nguyên artifact để tái lập đối chứng B v4 lịch sử.

Rule này ưu tiên tránh look-ahead. Với doanh nghiệp có fiscal year khác 31/12, lag rule có thể conservative hơn thực tế nhưng không được tự rút ngắn nếu chưa có authority dataset tốt hơn.

### 3.1.5. Financial clustering PIT — Q3

Official M3 sử dụng B-PIT thay cho việc dùng trực tiếp Financial B centers đã fit bằng toàn bộ báo cáo của fiscal year.

Với fiscal year t:

```text
cutoff(t) = max(30/04/(t+1), usable_date_QDATE(t))
```

Trong đó `usable_date_QDATE(t)` là ngày usable chung theo Q-date (Mục 3.1.4):

```text
FY >= 2022
→ cutoff(t) = 30/04/(t+1)
→ báo cáo nộp sau 30/04 (khoảng 9–15% mã-năm theo dữ liệu 2022–2025) được gán vào centers đã đóng băng

FY < 2022
→ mọi báo cáo usable từ phiên đầu tiên sau 30/06/(t+1)
→ cutoff(t) = phiên đầu tiên sau 30/06/(t+1)
→ B-PIT fit trên toàn bộ báo cáo FY t
```

Lý do: nếu giữ cutoff cố định 30/04, FY2017–FY2021 không có báo cáo nào có `usable_from_date <= cutoff`, nên B-PIT không fit được và Combined/Financial-only của Development bị chặn hoàn toàn. Với FY < 2022, fit tại phiên đầu sau 30/06 không tạo leakage vì trước ngày đó không decision nào được dùng FY t. Hệ quả cần ghi trong báo cáo: B-PIT chỉ khác B v4 ở FY >= 2022.

**Trạng thái:** làm rõ Q3 — ĐÃ KHÓA (Nguyenex chốt 03/11/2026 theo đề xuất rà soát, ADR D-M3-01). Implementation: `src/delta_t1/m3/bpit.py` + `scripts/build_financial_pit_clusters.py`. Mốc 30/04 cho FY < 2022 có thể giữ làm sensitivity cùng kịch bản Q-date 30/04.

Tại cutoff:

```text
chỉ dùng report có usable_from_date <= cutoff(t)
↓
fit preprocessing/scaling + clustering
↓
đóng băng model/centers
```

Report của cùng fiscal year xuất hiện sau cutoff:

```text
KHÔNG refit centers
↓
transform bằng frozen preprocessing/model
↓
assign vào frozen centers
```

B-PIT giữ cùng feature space, thuật toán, k và scaling methodology của Financial model đã chọn; thay đổi nhằm loại timing leakage ở cấp cluster centers.

Thứ tự cluster dùng cho Financial allowed rule (Mục 3.4.1) cũng được tính tại cutoff, trên đúng tập fit, rồi lưu trong artifact B-PIT cùng centers:

```text
cluster_order(t)
= sắp xếp cluster theo median(ROE) giảm dần, tie: median(debt_to_equity) tăng dần
= tính trên tập report dùng để fit tại cutoff(t)
→ đóng băng cùng centers
→ runtime chỉ đọc, không tính lại trên toàn bộ ticker của fiscal year
```

B-PIT hiện là **ĐÃ KHÓA — CHỜ BUILD + AUDIT + PIN**. Official Combined/Financial-only backtest phụ thuộc Financial clustering bị **BLOCKED** cho tới khi B-PIT artifact/version/hash và PIT audit PASS.

Financial runtime PIT ở mỗi decision_date vẫn là:

```text
usable_from_date <= decision_date
↓
lọc fiscal_year đã usable
↓
selected_fiscal_year = max(fiscal_year)
```

B-PIT quyết định cluster state được xây như thế nào; runtime PIT quyết định fiscal year nào được phép sử dụng tại decision_date.

#### Thời điểm được phép sử dụng mô hình B-PIT tại runtime

**Trạng thái — được duyệt tạm thời ngày 04/11/2026, gate cutoff đã triển khai và kiểm thử PASS.**
Phạm vi chấp nhận nguồn và revision Indicators v1 thực hiện theo quyết định owner ngày 04/11/2026 ở Mục 5.2.B.

Tại mỗi `decision_date`, chọn FY mới nhất có báo cáo đáp ứng `usable_from_date <= decision_date` theo Q-date. Sau đó,
chỉ dùng nhãn và thứ tự cụm của FY đã chọn khi có mô hình B-PIT hợp lệ cho FY đó và `decision_date >= cutoff(FY)`.

Nếu FY đã chọn chưa đến cutoff hoặc chưa có mô hình hợp lệ, tạm loại mã khỏi Candidate Universe của **Combined** và
**Financial-only** tại snapshot đó. Ghi lý do loại vào universe audit và đánh giá lại mã tại snapshot kế tiếp.
FY trước vẫn hết hiệu lực khi báo cáo FY mới đã dùng được, theo Mục 3.2.

Runtime đọc cutoff từ `models.json` của artifact B-PIT. FY mới nhất được chọn theo availability kể cả khi FY đó
thiếu model hoặc label. `FINANCIAL_MODEL_BEFORE_CUTOFF` ghi việc ngày quyết định sớm hơn cutoff.
`FINANCIAL_MODEL_NOT_READY` ghi FY thiếu cutoff hoặc thứ tự đủ ba cụm hợp lệ. Feasibility và targets dùng chung
gate qua `candidate_universe`. Các lượt đối chứng B v4 tiếp tục dùng quy tắc lịch sử.

**Ví dụ.** Báo cáo FY2023 của mã ABC đã dùng được tại `2024-03-29`, còn cutoff của mô hình FY2023 là `2024-04-30`.
ABC bị loại khỏi hai strategy trên tại snapshot `2024-03-29`. Từ cutoff trở đi, ABC có thể được xét nếu có mô hình
hợp lệ và mã đáp ứng các điều kiện còn lại.

---

## 3.2. Quy tắc về độ cũ của dữ liệu tài chính (Financial Staleness — Q10)

Canonical parameter:

```text
stale_months = 18
```

Financial state của fiscal year t hết hiệu lực khi xảy ra điều kiện nào đến trước:
1. fiscal year t+1 đã trở nên usable tại `decision_date`; hoặc
2. Financial state của FY t đã vượt hard cap 18 tháng kể từ `period_end`.

Nếu vượt hard cap:

```text
FINANCIAL_STALE
→ Financial ineligible
```

Official runtime phải đọc `stale_months = 18` từ config đã khóa; không giữ một giá trị hard-code khác config trong implementation.

---

## 3.3. Quy tắc thanh khoản / ILLIQUID — Q2

Một mã được upstream gắn trạng thái `ILLIQUID` theo liquidity rule hiện hành khi trong cửa sổ 63 phiên có hơn 50% phiên không khớp lệnh hoặc giá trị giao dịch dưới 10 triệu đồng/ngày.

Decision Q2 đã khóa:

```text
ILLIQUID
→ loại khỏi traded universe của M3
→ reason = MARKET_ILLIQUID
```

Do traded universe là universe cơ sở của các strategy, `ILLIQUID` không tham gia selection của:
- Combined
- Market-only
- Financial-only
- Equal-weight
- Momentum-only

Cần phân biệt:

```text
ILLIQUID
≠
không có cluster label
```

Ticker có thể vẫn có label kỹ thuật từ upstream nhưng không đủ điều kiện tham gia M3 traded universe.

Market Eligible Pool và traded universe vẫn là hai khái niệm khác nhau: Market Eligible còn áp thêm Market cluster rule; traded universe là universe cơ sở đã loại `ILLIQUID`.

---

## 3.4. Quy tắc eligibility theo từng strategy

Các strategy M3 không bắt buộc sử dụng cùng một eligibility universe. Mỗi strategy dùng đúng universe của strategy contract.

### 3.4.1. Allowed-cluster rule chính thức — Q5

**Market branch**
Market chỉ chấp nhận leading cluster tại snapshot tương ứng.

Selector:
- primary: `median(mom_126)` cao nhất
- nếu hòa: `median(mdd_126)` cao hơn → drawdown nông hơn

Không suy leading cluster từ numeric label. Nếu selector không xác định được duy nhất theo profile/tie rule đã khóa:

```text
CLUSTER_PROFILE_AMBIGUOUS
→ fail closed
```

**Financial branch**
Financial clusters được order theo:
- primary: `median(ROE)` cao hơn
- nếu hòa: `median(debt_to_equity)` thấp hơn

Median được tính trên tập fit của B-PIT tại `cutoff(t)` và đóng băng trong artifact B-PIT (Mục 3.1.5). Không tính lại profile tại decision_date bằng toàn bộ ticker của fiscal year, vì tập đó có thể gồm báo cáo chưa usable tại decision_date.

Canonical Q5 dùng Va:

```text
Market
→ chỉ leading cluster (Cụm Dẫn dắt Thị trường)

Financial
→ chỉ leading cluster (Cụm Dẫn dắt Tài chính / Cụm Lành mạnh)
```

Tức:

```text
market_rule = leading
financial_rule = leading
```

Combined rule chính thức là Market leading ∩ Financial leading (Cụm Dẫn dắt Thị trường giao với Cụm Dẫn dắt Tài chính).

### 3.4.2. Combined

```text
Market Eligible Pool
=
traded universe
∩ Market leading cluster

Financial Eligible Pool
=
Financial PIT-safe state
∩ not stale
∩ B-PIT supported
∩ Financial cluster == leading cluster (Cụm Dẫn dắt / Lành mạnh tài chính)
∩ Financial data-quality/coverage requirements
```

Candidate Universe:

```text
Combined Candidate Universe
=
Market Eligible Pool
∩
Financial Eligible Pool
```

Candidate Universe được tạo trước khi tính MC/FC ranking.

### 3.4.3. Market-only

Market-only sử dụng: `Market Eligible Pool` và không yêu cầu Financial B-PIT label, Financial PIT state, Financial staleness, Financial sector coverage hoặc Financial indicators.

Luồng:

```text
traded universe
↓
Market leading cluster
↓
Market ranking
↓
Top 30%
↓
Equal weight
```

### 3.4.4. Financial-only

Financial-only sử dụng:

```text
Financial Eligible Pool
∩
traded universe
```

Không yêu cầu ticker nằm trong Market leading cluster và không dùng MC1–MC3 để ranking.

Luồng:

```text
traded universe
+
Financial PIT-safe/B-PIT state
↓
Financial leading eligibility (Cụm Dẫn dắt Tài chính)
↓
Financial ranking
↓
Top 30%
↓
Equal weight
```

### 3.4.5. Equal-weight

Equal-weight sử dụng toàn bộ: `traded universe`.

Không dùng Market/Financial cluster eligibility, Financial PIT hoặc ranking; không chọn top 30%.

### 3.4.6. Momentum-only

Momentum-only sử dụng:

```text
traded universe
∩ mom_126 hợp lệ
```

Rank `mom_126` giảm dần, chọn top 30%, equal weight. Không dùng Financial branch.

### 3.4.7. Nguyên tắc sector coverage — Q4

Do Financial B/B-PIT hiện không có coverage phù hợp cho:
- Bank
- Securities
- Insurance

Xử lý canonical:

```text
Combined
→ loại nếu không có Financial B-PIT state
→ reason = FINANCIAL_SECTOR_NO_B

Financial-only
→ không thể sử dụng nếu Financial state bắt buộc không tồn tại

Market-only
→ không bị loại chỉ vì thiếu Financial B-PIT

Equal-weight
→ không bị loại chỉ vì thiếu Financial B-PIT

Momentum-only
→ không bị loại chỉ vì thiếu Financial B-PIT
```

Lý do loại trừ `FINANCIAL_SECTOR_NO_B` (và mọi lý do loại khác) được ghi vào `universe_audit_<strategy>.csv` (Mục 16.10). Báo cáo M3 phải nêu tỷ lệ ticker bị loại bởi `FINANCIAL_SECTOR_NO_B` theo kỳ cho Combined, tính trực tiếp từ file này.

Implementation: `strategies.py` tạo audit, `run_m3.py` ghi `universe_audit_<strategy>.csv` cho mọi run (kể cả targets-only).

### 3.4.8. Nguyên tắc tổng quát

```text
decision_date
      │
      ├── Combined
      │   → Market Eligible ∩ Financial Eligible
      │
      ├── Market-only
      │   → Market Eligible Pool
      │
      ├── Financial-only
      │   → Financial Eligible Pool ∩ traded universe
      │
      ├── Equal-weight
      │   → traded universe
      │
      └── Momentum-only
          → traded universe ∩ mom_126 available
```

Financial coverage không được dùng để thu hẹp Market-only, Equal-weight hoặc Momentum-only.

---

## 3.5. Sáu tiêu chí chọn mã và xếp hạng kết hợp

Q7–Q9 đã được owner khóa. Các criterion dưới đây là official methodology.

### 3.5.1. Ba tiêu chí thị trường — Q7

```text
MC1 = mom_126
→ Động lượng giá khoảng 126 phiên, higher is better

MC2 = downside_vol_63
→ Biến động giảm 63 phiên, lower is better

MC3 = liquidity_21
→ Thanh khoản / giá trị giao dịch 21 phiên (dùng giá trị thô, xếp hạng bằng hàm phân vị percentile là phép biến đổi đơn điệu nên không cần lấy log; tránh lỗi toán học khi thanh khoản bằng 0), higher is better
```

Các giá trị được lấy từ Market snapshot tại `decision_date`.

### 3.5.2. Ba tiêu chí tài chính — Q8

```text
FC1 = ROE
→ Khả năng sinh lời trên vốn chủ sở hữu, higher is better

FC2 = F-score
→ Điểm sức khỏe tài chính 0–9, higher is better

FC3 = Z-score
→ Chỉ báo an toàn/rủi ro tài chính, higher is better
```

Financial criteria của ticker được lấy theo:

```text
selected_fiscal_year
```

đã xác định bằng Financial PIT.

### 3.5.3. Missing Financial criterion — Q8

Nếu thiếu một hoặc một phần FC1–FC3:

```text
missing criterion
→ percentile trung tính = 0.5
→ flag = FC_MISSING
```
Không biến missing thành 0.

Nếu cả ba đều thiếu:

```text
ROE missing
AND F-score missing
AND Z-score missing
→ FINANCIAL_CRITERIA_MISSING
→ loại khỏi Financial scoring
```

Ticker này không thể đi tiếp ở strategy cần Financial scoring tại kỳ đó.

`FINANCIAL_CRITERIA_MISSING` là một lý do loại khỏi Candidate Universe của strategy cần Financial scoring, giống các lý do eligibility khác:

```text
Candidate Universe
= các ticker đã qua eligibility
  VÀ không bị FINANCIAL_CRITERIA_MISSING (với strategy cần Financial scoring)

N_candidates
= số ticker của Candidate Universe SAU bước loại này
```

`N_candidates` này được dùng chung cho kiểm tra `N_min` (Mục 3.7) và cho `n_select = ceil(0.30 × N_candidates)` (Mục 3.6.1).

Cờ `FC_MISSING` và lý do `FINANCIAL_CRITERIA_MISSING` được ghi vào `universe_audit_<strategy>.csv` (Mục 16.10).

Implementation: `Strategies._finish` loại `FINANCIAL_CRITERIA_MISSING` (ghi lý do vào audit) rồi mới kiểm tra `N_min` và tính `n_select` trên cùng N.

### 3.5.4. Hai kết quả xếp hạng riêng

Market score:

```text
S_market
=
mean(
  percentile(MC1),
  percentile(MC2),
  percentile(MC3)
)
```

Financial score:

```text
S_fin
=
mean(
  percentile(FC1),
  percentile(FC2),
  percentile(FC3)
)
```

sau khi áp missing rule 0.5.

One-sided strategy:

```text
Market-only    → score = S_market
Financial-only → score = S_fin
```

### 3.5.5. Quy tắc xếp hạng Combined — Q9

```text
Combined Score
=
0.5 × S_market
+
0.5 × S_fin
```

Tie-break:

```text
Combined Score cao hơn
↓
liquidity_21 cao hơn
↓
ticker A → Z
```

Sau ranking:

```text
n_select = ceil(0.30 × N_candidates)
```

Chọn đúng `n_select`; không mở rộng số lượng chỉ vì score ở cutoff bằng nhau. Các ticker được chọn nhận equal weight theo Mục 3.6.

---

## 3.6. Quy tắc selection và phân bổ tỷ trọng

**Đã được chủ dự án duyệt.**

### 3.6.1. Quy tắc chọn top 30%

Rule này áp dụng cho các strategy có `top-selection`:

```text
Combined
Market-only
Financial-only
Momentum-only
```

Sau khi strategy đã tạo Candidate Universe và ranking theo rule riêng:

```text
Candidate Universe của strategy
↓
ranking của strategy
↓
n_select = ceil(0.30 × N_candidates)
↓
chọn top n_select
↓
Equal weight
```

Không áp dụng top 30% cho:

```text
Equal-weight
```

vì Equal-weight sử dụng toàn bộ universe hợp lệ của chính strategy.

### 3.6.2. Phân bổ trọng số Equal Weight

Sau khi strategy đã xác định danh sách ticker cần nắm:

```text
N_selected
=
số ticker được chọn
```

mỗi ticker có:

```text
target_weight
=
1 / N_selected
```

Trong đó:

```text
Combined / Market-only / Financial-only / Momentum-only
→ N_selected = n_select

Equal-weight
→ N_selected = toàn bộ số ticker hợp lệ trong traded universe
```

---

## 3.7. Quy tắc ngưỡng quy mô danh mục tối thiểu (`UNIVERSE_TOO_SMALL` — Q6)

Q6 đã khóa:

```text
n_min = 10
```

Áp dụng cho:
- Combined
- Market-only
- Financial-only

Không áp dụng cho:
- Equal-weight
- Momentum-only

`N_candidates` ở mục này là số ticker của Candidate Universe sau khi đã loại `FINANCIAL_CRITERIA_MISSING` (Mục 3.5.3), tức đúng số ticker được đưa vào ranking.

### 3.7.1. Khi Candidate Universe quá nhỏ

Nếu:

```text
N_candidates < 10
```

thì strategy không mở vị thế mới.

```text
mã đang nắm + vẫn còn trong Candidate Universe
→ HOLD

mã đang nắm + đã rời Candidate Universe
→ SELL

candidate mới + chưa nắm giữ
→ không BUY
```

Tiền thu được từ SELL thành công giữ ở CASH, không phân bổ cho candidate mới.

### 3.7.2. Trường hợp kỳ đầu tiên

Nếu ngay kỳ đầu:

```text
N_candidates < 10
```

thì giữ:

```text
100% CASH
```

cho tới kỳ đầu tiên `N_candidates >= 10`.

Status audit:

```text
UNIVERSE_TOO_SMALL
```

Lý do: tránh danh mục bị chi phối bởi một số lượng ticker quá nhỏ và duy trì minimum diversification gate đã khóa.

---

## 3.8. Quy tắc khớp lệnh và xử lý giao dịch thất bại

Các quy tắc sau điều khiển cách thức danh mục thực thi chuyển đổi từ Current Holdings sang Target Portfolio:

### 3.8.1. Lịch thực thi
Giao dịch được thực hiện ở giá đóng cửa của phiên hợp lệ kế tiếp:

```text
execution_date = phiên giao dịch hợp lệ đầu tiên sau decision_date (T+1)
```

### 3.8.2. Thứ tự thực thi lệnh
- **SELL luôn được thực hiện trước**: Nhằm giải phóng sức mua và xác định số dư Cash thực tế.
- **BUY được thực hiện sau**: Dựa trên lượng tiền mặt thực tế thu được sau khi hoàn tất các lệnh SELL.

### 3.8.3. Xử lý lệnh mua thất bại (BUY_FAILED)
Phần vốn dự kiến mua mã đó tiếp tục giữ ở Cash; không chọn mã khác thay thế và không chia lại phần vốn của chính `BUY_FAILED` cho mã khác.

### 3.8.4. Xử lý lệnh bán thất bại (SELL_FAILED)
Mã vẫn nằm trong holdings và không tạo Cash.

### 3.8.5. Cơ chế bù trừ vốn tự động (Proportional Scaling khi thiếu Cash do SELL_FAILED)
Nếu vì `SELL_FAILED` mà Cash thực có không đủ cho các lệnh BUY còn lại:
- Áp dụng **proportional scaling** cho toàn bộ các BUY còn lại theo tỷ lệ:
  ```text
  execution_scale = available_cash / total_required_buy_cash
  ```
- Không dùng margin, không thay mã, không đổi ranking.

### 3.8.6. Tradability / ceiling-floor — Q12

Tại `execution_date`, một lệnh chỉ executable khi có execution price hợp lệ, volume > 0 và không vi phạm ceiling/floor rule.

```text
volume = 0
→ BUY_FAILED
→ SELL_FAILED

raw_close = ceiling
→ BUY_FAILED

raw_close = floor
→ SELL_FAILED
```

Không có đủ order-book/dư mua-dư bán nên M3 không giả định lệnh vẫn khớp khi đóng cửa ở giá trần/sàn.

Ceiling/floor được kiểm tra trên raw market price của đúng phiên; portfolio valuation/return basis vẫn theo Q11.

Nếu không có dữ liệu ceiling/floor/raw_close cho ticker tại `execution_date`, lệnh **không** được coi là executable (fail-closed):

```text
ceiling/floor data missing
→ BUY_FAILED hoặc SELL_FAILED
→ flag = LIMIT_DATA_MISSING
→ đếm trong metrics.json (limit_data_missing)
```

Implementation: `PriceBook.tradable` trả `False` và ghi nhận cặp (ticker, date) khi thiếu dữ liệu trần/sàn; `trade_ledger` có cột `flag`. Readiness audit (Giai đoạn 1) phải báo số cặp (ticker, execution_date) thiếu dữ liệu trần/sàn trước official run.

---

## 3.9. Quy tắc kết thúc segment/run

Quy tắc này xác định cách M3 xử lý điểm cuối của một segment/run và tránh sử dụng execution, valuation hoặc dữ liệu giá ngoài phạm vi segment.

### A. Target tại boundary

`segment_end_date` là **ngày biên kết thúc theo lịch của một segment backtest**, dùng để giới hạn phạm vi thời gian mà segment đó được phép sử dụng cho execution, valuation và dữ liệu giá.

`segment_end_date` không phải là decision_date cuối cùng; decision cuối cùng có thể xảy ra trước ngày này.

Cần phân biệt:

```text
last_decision_date
= decision_date cuối cùng của segment
= ngày cuối cùng strategy được phép tạo Target Portfolio

segment_end_date
= ngày biên kết thúc của toàn segment
= giới hạn thời gian tối đa mà execution, valuation
  và dữ liệu giá được phép thuộc về segment đó
```

Do đó:

```text
last_decision_date
không mặc định bằng
segment_end_date
```

Decision snapshot cuối cùng có thể xảy ra trước `segment_end_date`.

Ví dụ, nếu một segment có:

```text
last_decision_date = 29/12
segment_end_date   = 31/12
```

thì Target Portfolio vẫn được tạo tại decision ngày 29/12. Tuy nhiên, nếu phiên giao dịch hợp lệ kế tiếp để thực hiện Target đó nằm sau ngày 31/12 thì execution đã vượt ra ngoài segment và không được phép thực hiện.

Về mặt runtime, nếu:

```text
decision_date <= segment_end_date
```

thì Bước 1 vẫn được chạy đầy đủ:

```text
Candidate Universe
→ score/ranking
→ Target Portfolio
→ lưu targets_<strategy>.csv
```

Việc một Target được tạo trong segment không có nghĩa Target đó chắc chắn được thực thi trong cùng segment.

Sau khi Target được tạo, engine phải kiểm tra `execution_date`.

Nếu:

```text
execution_date > segment_end_date
```

thì Target vẫn được lưu để phục vụ audit và reproducibility, nhưng không được thực thi:

```text
status = NOT_EXECUTED_SEGMENT_END

→ không đưa vào execution schedule
→ không chạy Bước 2
→ không BUY
→ không SELL
→ không tạo turnover
→ không thay đổi Actual Holdings
→ không sử dụng price nằm sau segment_end_date
```

Quy tắc này nhằm bảo đảm một decision được tạo sát cuối segment không khiến backtest sử dụng execution price hoặc dữ liệu giá thuộc segment kế tiếp.

### B. Segment/run hữu hạn

Một segment hữu hạn phải có `segment_end_date` xác định trước.

```text
end_date
= phiên giao dịch hợp lệ cuối cùng
  không vượt segment_end_date
```

Actual Holdings đang tồn tại được giữ tới `end_date`, revalue tại `end_date`, dùng `PRICE_STALE` nếu thiếu giá và chốt NAV cuối segment.

Tại `end_date`:
- không mở rebalance mới
- không BUY
- không SELL
- không sử dụng dữ liệu giá sau `segment_end_date`

### Giá trị canonical và hệ quả

```text
segment_end_dates
development = 2023-12-29
holdout     = 2025-12-31
```

Hệ quả phải ghi trong báo cáo:

```text
Development
→ last_decision_date = segment_end_date = 2023-12-29
→ execution_date của decision 29/12/2023 là 02/01/2024 > segment_end_date
→ decision này luôn NOT_EXECUTED_SEGMENT_END
→ end_date = 2023-12-29; NAV cuối Development chốt tại phiên này

Khoảng 30/12/2023 → 01/02/2024
→ không thuộc NAV của segment nào
→ Holdout bắt đầu từ 100% CASH và giao dịch lần đầu ngày 01/02/2024
```

Đây là chủ ý của strict isolation, không phải lỗi dữ liệu. Không nối NAV Development và Holdout thành một chuỗi liên tục khi báo cáo.

### C. Rolling/live update chưa có ngày kết thúc

Nếu chưa có `segment_end_date`, snapshot mới nhất hiện tại không tự động được coi là snapshot cuối. Target vẫn được tạo/lưu và chờ execution theo chu trình bình thường.

---

# 4. CÁC QUYẾT ĐỊNH ĐÃ KHÓA VÀ DEPENDENCY CÒN MỞ

| Hạng mục | Trạng thái |
| :--- | :--- |
| Chỉ mua, không bán khống | ĐÃ KHÓA |
| Không dùng đòn bẩy | ĐÃ KHÓA |
| Thị trường và tài chính phân cụm riêng | ĐÃ KHÓA |
| Kết hợp ở tầng strategy/portfolio, không phân cụm lại đặc trưng thô | ĐÃ KHÓA |
| Q1: Market model = A v4, k=3; M2 K=2 giữ legacy/research control | ĐÃ KHÓA |
| Q2: ILLIQUID loại khỏi traded universe | ĐÃ KHÓA |
| Q3: Financial clustering chính thức = B-PIT | ĐÃ KHÓA — CHỜ BUILD/AUDIT/PIN |
| Q3 làm rõ: cutoff B-PIT = max(30/04/(t+1), ngày usable theo Q-date); cluster order đóng băng tại cutoff | ĐÃ KHÓA (Nguyenex chốt 03/11/2026 theo đề xuất rà soát, ADR D-M3-01) |
| Q4: Bank/CK/Bảo hiểm không vào Combined nếu không có Financial B-PIT state; vẫn có thể vào Market-only/Equal-weight/Momentum-only | ĐÃ KHÓA |
| Q5: Market = leading cluster; Financial = leading cluster (Cụm Dẫn dắt Thị trường ∩ Cụm Dẫn dắt Tài chính) | ĐÃ KHÓA |
| Q6: N_min = 10 cho Combined/Market-only/Financial-only | ĐÃ KHÓA |
| Q7: MC1 = mom_126; MC2 = downside_vol_63; MC3 = liquidity_21 | ĐÃ KHÓA |
| Q8: FC1 = ROE; FC2 = F-score; FC3 = Z-score; partial missing → 0.5 + flag; all missing → loại | ĐÃ KHÓA |
| Q9: 0.5 × S_market + 0.5 × S_fin; tie → liquidity cao hơn → ticker A→Z | ĐÃ KHÓA |
| Financial PIT runtime: usable_from_date <= decision_date rồi chọn max(fiscal_year) | ĐÃ KHÓA |
| Q-date: FY>=2022 dùng CafeF disclosure; FY<2022 dùng lag sau 30/06 t+1; 30/04 sensitivity | ĐÃ KHÓA |
| Q10: Financial staleness = FY kế tiếp usable hoặc hard cap 18 tháng sau period_end | ĐÃ KHÓA |
| Chọn top 30%, làm tròn lên, equal weight | ĐÃ KHÓA |
| Tái cân bằng hàng tháng | ĐÃ KHÓA |
| Giao dịch ở giá đóng cửa phiên hợp lệ kế tiếp | ĐÃ KHÓA |
| Q12: volume 0 chặn hai chiều; close=ceiling chặn BUY; close=floor chặn SELL | ĐÃ KHÓA |
| BUY_FAILED giữ vốn ở Cash; không thay mã/không chia lại | ĐÃ KHÓA |
| SELL_FAILED giữ position và không tạo Cash | ĐÃ KHÓA |
| SELL_FAILED gây thiếu Cash → proportional scaling toàn bộ BUY còn lại | ĐÃ KHÓA |
| Segment boundary: Target vẫn tạo/lưu; execution_date > segment_end → NOT_EXECUTED_SEGMENT_END, không execution; Development segment_end = 2023-12-29 | ĐÃ KHÓA — CODE PHẢI SYNC |
| Missing valuation price → PRICE_STALE stale mark semantics | ĐÃ KHÓA |
| DELISTED_EXIT | PHẦN MỞ RỘNG — CHƯA IMPLEMENT |
| Q11 main return basis = adj_close adjusted-return proxy | ĐÃ KHÓA |
| Secondary price-only | NOT_READY — CHƯA CÓ CORPORATE-ACTION READINESS — KHÔNG BLOCK MAIN |
| Lợi suất tiền mặt = 0 | ĐÃ KHÓA |
| Main transaction cost = 0 | ĐÃ KHÓA |
| Main slippage = 0 | ĐÃ KHÓA |
| Cost sensitivity 15/30 bps | PHẦN MỞ RỘNG |
| Q13 one-way turnover = (executed BUY + executed SELL)/(2 × pre_trade_NAV) | ĐÃ KHÓA — CHỜ GIT SYNC NẾU CẦN |
| Q14 benchmark = VNINDEX; controls = Market-only, Financial-only, Equal-weight, Momentum-only | ĐÃ KHÓA |
| M2 K=2: chỉ báo cáo số ứng viên theo kỳ làm bằng chứng so sánh, không chạy backtest | ĐÃ KHÓA (Nguyenex chốt 03/11/2026 theo đề xuất rà soát, ADR D-M3-01) |
| Thiếu dữ liệu trần/sàn → fail-closed, flag LIMIT_DATA_MISSING | ĐÃ KHÓA (Nguyenex chốt 03/11/2026 theo đề xuất rà soát, ADR D-M3-01) |
| Q15 Holdout sạch về portfolio-rule/return-based evaluation nhưng không tuyên bố hoàn toàn unseen về upstream model selection | ĐÃ KHÓA |
| Q16 Final bắt đầu từ snapshot cuối 01/2026; exact end khóa sau readiness audit trước khi xem performance | ĐÃ KHÓA NGUYÊN TẮC — EXACT END CHỜ READINESS |
| Q17 adjusted-price one-session glitch → derived repair + flag, source immutable | ĐÃ KHÓA / IMPLEMENTED — GIỮ TEST |
| Historical schedule = Development (Train) 2016–2023 (96 snapshots), Holdout (Test) 2024–2025 (24 snapshots) | ĐÃ KHÓA |
| Sharpe chỉ báo cáo ở Final Evaluation | ĐÃ KHÓA |
| Canonical outputs = targets/ledger/holdings/turnover/nav/benchmark/metrics/manifest | ĐÃ KHÓA |
| Bổ sung canonical output `universe_audit_<strategy>.csv` | ĐÃ KHÓA (Nguyenex chốt 03/11/2026 theo đề xuất rà soát, ADR D-M3-01) |

Các mục CHỜ còn lại sau bảng này chỉ được phép là readiness/implementation dependency, không phải methodology decision chưa chốt.

---

# 5. KHUNG DỮ LIỆU CHUNG

Mục này là nơi duy nhất trong tài liệu mô tả chi tiết **runtime input contract của M3**.

Các mục khác chỉ dẫn chiếu về Mục 5, không lặp lại toàn bộ path/schema.

## 5.1. Đầu vào từ hệ Market

M3 sử dụng hai nhóm input Market/execution.

### A. `terminal.sqlite`

```text
data/web/delta-intelligence-v4/terminal.sqlite
```

Cung cấp:

```text
Market observations → các snapshot thị trường theo từng decision_date và ticker
Financial observations → các quan sát tài chính theo từng fiscal_year và ticker
price table → bảng giá giao dịch theo ngày của từng ticker
```

Đối với Market observations, M3 cần các thông tin tương ứng với:

```text
date
ticker
cluster
features
liquidity
```

Các Market criteria cần cho strategy như:

```text
mom_126
downside_vol_63
liquidity_21
mdd_126
```

được đọc từ Market state đã được upstream tạo.

M3 không fit lại Market clustering trong quá trình backtest.

Price data trong `terminal.sqlite` cung cấp tối thiểu:

```text
ticker
date
adj_close
raw_close
volume
```

Vai trò cụ thể của raw/adjusted price đối với return phải tuân theo return-basis decision đã khóa.

### Adjusted-price one-session glitch handling — Q17

Trước khi `adj_close` được sử dụng trong `PriceBook`/runtime, M3 áp dụng detector/repair Q17 cho lỗi giá điều chỉnh lệch đúng một phiên.

Với mỗi ticker, xét tỷ lệ:

```text
adj_close / raw_close
```

của ba phiên liên tiếp: phiên trước, phiên hiện tại và phiên kế tiếp.

Phiên hiện tại được coi là **one-session adjusted-price glitch** khi đồng thời thỏa:

```text
| ratio_current / ratio_previous - 1 | > 3%
```

và:

```text
| ratio_next / ratio_previous - 1 | < 0.5%
```

Trong đó:

```text
ratio
=
adj_close / raw_close
```

Nếu thỏa điều kiện trên, `adj_close` của phiên hiện tại không được dùng trực tiếp. Thay vào đó, runtime tạo giá điều chỉnh đã repair:

```text
repaired_adj_close
=
raw_close_current
×
(adj_close_next / raw_close_next)
```

và gắn cờ:

```text
ADJ_GLITCH_REPAIRED
```

Nguyên tắc xử lý:

```text
source artifact
→ không sửa

raw_close nguồn
→ không sửa

adj_close nguồn
→ không overwrite

repair
→ chỉ tạo derived/runtime adjusted price
```

`PriceBook` sử dụng `repaired_adj_close` thay cho `adj_close` gốc tại đúng phiên bị phát hiện glitch.

Runtime giới hạn cả các phiên lân cận phục vụ Q17 trong `segment_start` đến `segment_end_date`
theo strict isolation tại Mục 3.9. Nếu thiếu phiên trước hoặc phiên kế tiếp trong đoạn, Q17 không repair
phiên đó; không mượn giá ngoài đoạn để hoàn tất detector. Runner truyền hai ranh giới vào `PriceBook`
trước khi query giá. Kiểm thử phải giữ trường hợp sửa giá tương lai ngoài đoạn không đổi giá runtime trong đoạn.

Detector/repair phải deterministic và auditable; cùng một input và cùng version code phải tạo cùng kết quả repair.

Q17 không được dùng để tùy ý làm mượt giá hoặc sửa các biến động lớn thông thường. Chỉ những phiên thỏa chính xác detector nêu trên mới được gắn:

```text
ADJ_GLITCH_REPAIRED
```

### B. C8 canonical Market artifacts

```text
artifacts/cafef_primary/cafef-c8-complete-only-v2/canonical/
├── prices_daily.jsonl
├── trading_calendar.jsonl
└── benchmark_daily.jsonl
```

Vai trò:

```text
prices_daily.jsonl
→ raw market information
→ ceiling/floor information
→ tradability support

trading_calendar.jsonl
→ trading calendar
→ xác định phiên hợp lệ kế tiếp

benchmark_daily.jsonl
→ VNINDEX benchmark
```

Các file này không được tự dùng thay thế lẫn nhau nếu semantic khác nhau.

## 5.2. Đầu vào từ hệ Financial

M3 sử dụng ba thành phần Financial chính.

### A. Financial B-PIT state

Official Combined/Financial-only backtest sử dụng Financial clustering state từ B-PIT đã build/audit/version/hash/pin.

Current B v4 state có thể làm source/reference để xây B-PIT nhưng không đủ để chạy official Financial-dependent backtest nếu B-PIT chưa READY.

B-PIT phải bảo đảm:

```text
cutoff FY t = max(30/04/(t+1), ngày usable theo Q-date)   (Mục 3.1.5)
chỉ các báo cáo đã đủ điều kiện sử dụng tại cutoff
→ được dùng để khớp mô hình và xác định tâm cụm cố định
→ cùng tập này dùng để tính và đóng băng cluster_order

các báo cáo của cùng FY xuất hiện sau cutoff
→ chỉ được gán vào các tâm cụm đã đóng băng

báo cáo xuất hiện trong tương lai
→ không được dùng để khớp lại hoặc làm thay đổi
   các tâm cụm lịch sử
```

Artifact B-PIT tối thiểu phải chứa, theo từng fiscal year:

```text
fiscal_year
cutoff_date
n_fit (số report dùng để fit)
n_assigned_after_cutoff
preprocessing params + centers
cluster_order (best → worst)
labels: ticker, fiscal_year, cluster, fitted_or_assigned
sha256
```

Audit bắt buộc: không report nào có `usable_from_date > cutoff_date` nằm trong tập fit; báo cáo ARI giữa B-PIT và B v4 theo từng năm.

Trạng thái hiện tại:

```text
B-PIT = NOT_READY
```

cho tới khi build + PIT audit + pin PASS.

M3 không refit B-PIT trong backtest; nó đọc upstream B-PIT state đã pin và sau đó áp Financial runtime PIT tại `decision_date`.

### B. Financial indicators

```text
data/financial/indicators_v1/results/
indicators-2c4a24e3830d325f/indicators.sqlite
```

**Owner chấp nhận ngày 04/11/2026.** B-PIT dùng bộ Indicators v1 đã pin theo cùng cách B v4, gồm VCG FY2023 và
SBT FY2024. Công ty phi tài chính có đủ chín biến `status=OK` và giá trị hữu hạn được xét theo recipe B v4,
sau đó áp Q-date và cutoff để chọn tập fit. Audit PDF/revision là bằng chứng về giới hạn của snapshot dữ liệu
đã được chấp nhận. Các chênh lệch VCG/SBT và giới hạn truy vết vintage được disclosure trong báo cáo M3.
Các gate kiểm tra hash, ngày usable, cutoff, fit-leak, cluster order và ARI tiếp tục áp dụng.
[Quyết định và giới hạn đã ghi nhận](../docs/DECISIONS.md).

M3 hiện sử dụng Financial criteria:

```text
ROE
F-score
Z-score
```

và metadata:

```text
sector_group
```

khi strategy/eligibility rule yêu cầu.

Theo Q8 đã khóa:

```text
missing một hoặc một phần Financial criteria
→ percentile = 0.5
→ missing flag

missing toàn bộ Financial criteria
→ loại khỏi Financial scoring
```

### C. Financial availability

```text
data/financial/disclosure_dates_v1/
availability-4f0f83108e761dae/availability.csv
```

Tối thiểu cần:

```text
ticker
fiscal_year
usable_from_date
```

Tại:

```text
decision_date = t
```

các fiscal year hợp lệ là:

```text
usable_from_date <= decision_date
```

Sau đó:

```text
selected_fiscal_year
=
max(usable_financial_years)
```

Nếu không có fiscal year hợp lệ:

```text
FINANCIAL_NOT_AVAILABLE
```

Không dùng `period_end` để thay thế thời điểm dữ liệu được phép sử dụng.

## 5.3. Các phép xử lý bắt buộc sau khi đọc input

M3 vẫn phải thực hiện:

```text
Market state
        +
Financial state PIT-safe
        ↓
Eligibility
        ↓
Strategy-specific Candidate Universe
        ↓
Strategy-specific ranking
        ↓
Target Portfolio
```

Không bắt buộc persist riêng toàn bộ bảng intermediate nếu canonical implementation không yêu cầu.

Kết quả persist của portfolio-selection stage là:

```text
universe_audit_<strategy>.csv   (eligibility + lý do loại, Mục 16.10)
targets_<strategy>.csv
```

Các phép PIT/eligibility/ranking phải có thể tái lập từ:

```text
manifest.json
+
config đã hash
+
version/hash của runtime inputs
+
code commit
```

## 5.4. Historical backtest segments

Historical M3 sử dụng:

| Segment | Khoảng thời gian | Decision snapshots | Vai trò |
|---|---|---:|---|
| Development (Train / In-Sample) | 2016-01-29 → 2023-12-29 | 96 | Historical development & strategy in-sample evaluation |
| Holdout (Test / Out-of-Sample) | 2024-01-31 → 2025-12-31 | 24 | Chạy kiểm định độc lập với cùng frozen strategy/config |

Tổng:

```text
120 decision snapshots (Chuỗi thời gian 10 năm đầy đủ)
```

Development và Holdout phải được chạy/seal riêng.

Không dùng kết quả Development để thay strategy trước khi mở Holdout.

Dữ liệu sau:

```text
2025-12-31
```

thuộc vùng ứng viên Final Evaluation.

Exact Final Evaluation window chỉ được khóa sau khi data readiness và evaluation-status audit đạt yêu cầu.

# PHẦN A — M3-A: BACKTEST THEO 4 BƯỚC, BẮT ĐẦU TỪ CÁC M3-A RUNTIME INPUT ĐÃ PIN

# 6. ĐIỂM BẮT ĐẦU CỦA M3-A

Mục này không định nghĩa lại input contract.

Chi tiết sáu logical runtime inputs được giữ duy nhất tại Mục 5 — Khung dữ liệu chung.

M3 chỉ bắt đầu khi toàn bộ runtime inputs bắt buộc đã:

```text
đặt đúng logical path/version
        +
pass schema audit
        +
pass coverage audit cho segment cần chạy
        +
version/hash được xác minh
        +
được pin vào manifest
```

Nếu một runtime input bắt buộc chưa đạt:

```text
INPUT_NOT_READY
```

thì official backtest phụ thuộc input đó không được chạy.

M3 không chạy lại:

```text
Market A clustering
Financial B-PIT clustering
```

trong backtest.

Hai hệ clustering là upstream state của M3.

M2 K=2 cũ chỉ được dùng khi một research/control strategy hoặc config đã khóa yêu cầu; nó không phải runtime prerequisite của main M3.

Sau khi input readiness PASS:

```text
Runtime inputs ready
        ↓
Strategy rules/config ready
        ↓
Target Portfolio
        ↓
Execution
        ↓
Holding / valuation
        ↓
Rebalance
        ↓
Canonical outputs
```

Nếu config chưa `LOCKED` (ví dụ `PROPOSED` hoặc `READY_TO_LOCK_AFTER_BPIT`) thì chỉ được thực hiện các bước readiness/targets-only được protocol cho phép.

Official backtest có return chỉ chạy sau khi:

```text
config = LOCKED
```

---

# 7. LUỒNG HOẠT ĐỘNG DUY NHẤT CỦA BACKTEST

Từ lúc sáu GitHub M3 runtime inputs đã audit/pin đầy đủ, toàn bộ M3 được tổ chức theo đúng 4 bước:

```text
ĐIỂM BẮT ĐẦU
Có đủ GitHub M3 runtime inputs đã audit/pin
        ↓
1. CHỌN CỔ PHIẾU
        ↓
2. GIẢ LẬP MUA/BÁN
        ↓
3. GIỮ VÀ TÍNH LỜI/LỖ
        ↓
4. THÁNG SAU TÁI CÂN BẰNG
        ↓
   quay lại Bước 1
```

Bốn bước này được lặp lại cho đến hết Development hoặc Holdout theo 84 Market snapshots hiện hành trong `terminal.sqlite`, với các input phụ trợ đã pin cùng run.

Sau khi đã chạy xong 4 bước trên cho toàn bộ lịch sử mới tính các performance metrics và so sánh benchmark.

---

## BẢNG CÁC BIẾN TÍNH TOÁN TRONG 4 BƯỚC M3-A

Ghi chú:

- Các thuật ngữ cốt lõi như `decision_date`, `execution_date`, `ILLIQUID`, `traded universe`, `Market Eligible Pool`, `Financial Eligible Pool`, `Candidate Universe`, `Target Portfolio` và `Current Portfolio` đã được định nghĩa tại **Bảng thuật ngữ và biến cốt lõi M3**.
- Bảng này chỉ giữ các biến phục vụ trực tiếp cho tính toán, state của engine hoặc canonical output trong 4 bước.
- `values[ticker]` là state thực tế trong engine, lưu giá trị phần vốn đang nắm giữ ở ticker.
- `marks[ticker]` là giá gần nhất được engine dùng để định giá ticker.
- `holdings_<strategy>.csv` không persist `values[ticker]`; output holdings theo Git hiện hành chỉ ghi `date`, `ticker`, `weight`.

| Bước | Biến / trường | Ý nghĩa | Đơn vị / dạng |
| :---: | :--- | :--- | :--- |
| 1 | `usable_financial_years` | Tập các năm tài chính thỏa usable_from_date <= decision_date. | Tập năm |
| 1 | `MC1 / mom_126` | Động lượng 6 tháng; higher is better. | Feature / percentile |
| 1 | `MC2 / downside_vol_63` | Biến động giảm 63 phiên; lower is better. | Feature / percentile |
| 1 | `MC3 / liquidity_21` | Thanh khoản/GTGD 21 phiên; higher is better. | Feature / percentile |
| 1 | `FC1 / ROE` | Return on Equity; higher is better. | Indicator / percentile |
| 1 | `FC2 / F-score` | Piotroski F-score 0–9; higher is better. | Indicator / percentile |
| 1 | `FC3 / Z-score` | Chỉ báo an toàn/rủi ro tài chính; higher is better. | Indicator / percentile |
| 1 | `S_market` | Trung bình percentile của MC1–MC3. | 0–1 |
| 1 | `S_fin` | Trung bình percentile của FC1–FC3 sau missing rule. | 0–1 |
| 1 | `combined_score` | 0.5 × S_market + 0.5 × S_fin. | 0–1 |
| 1 | `n_min` | Minimum candidate gate = 10 cho Combined/Market-only/Financial-only. | Số nguyên |
| 1 | `rank` | Thứ hạng ticker theo ranking rule của strategy. | Số nguyên |
| 1 | `n_select` | Số mã được chọn đối với strategy có top-selection: ceil(0.30 × N_candidates). | Số nguyên |
| 1 | `target_weight` | Tỷ trọng mục tiêu của ticker trong Target Portfolio. | Tỷ lệ 0–1 |
| 1 | `status trong targets` | Trạng thái Target, gồm normal/`UNIVERSE_TOO_SMALL`/`NOT_EXECUTED_SEGMENT_END` khi phù hợp. | Chuỗi |
| 1–4 | `segment_end_date` | Ngày biên kết thúc theo lịch của một evaluation segment/run; được xác định độc lập với decision_date và decision snapshot cuối cùng, đồng thời là giới hạn thời gian tối đa được phép dùng cho execution, valuation và dữ liệu giá. Không mặc định bằng decision snapshot cuối cùng. | Ngày |
| 2–4 | `pf / Portfolio` | Object danh mục được engine giữ xuyên suốt các kỳ. | Object |
| 2–4 | `cash` | Giá trị tiền mặt hiện có trong Portfolio. | Value space |
| 2–4 | `values[ticker]` | Giá trị phần vốn hiện đang nắm giữ ở ticker trong internal Portfolio state. | Value space |
| 2–4 | `marks[ticker]` | Giá gần nhất được dùng để định giá ticker. | Giá |
| 2 | `current_price` | Giá ticker tại thời điểm revalue/execution theo price basis được sử dụng. | Giá |
| 2 | `price(ticker, date)` | Hàm trả price được sử dụng cho valuation/execution tại một ngày. | Giá hoặc None |
| 2 | `PRICE_STALE` | Trạng thái khi thiếu giá mới để revalue; engine giữ values[ticker] và marks[ticker] theo stale-mark semantics. | Cờ |
| 2 | `pre_trade_NAV / nav` | NAV sau khi revalue Current Portfolio nhưng trước rebalance. | Value space |
| 2 | `pre_weight` | Tỷ trọng ticker trước giao dịch; đối với cổ phiếu: values[ticker] / pre_trade_NAV. | Tỷ lệ 0–1 |
| 2 | `delta_weight / d` | Chênh lệch giữa tỷ trọng mục tiêu và tỷ trọng trước giao dịch: target_weight - pre_weight. | Tỷ lệ |
| 2 | `side` | Hướng hành động được sinh từ delta_weight: BUY, SELL hoặc HOLD. | Chuỗi |
| 2 | `intended` | Giá trị giao dịch mà engine dự kiến thực hiện trước khi xét failed trade/scaling. | Value space |
| 2 | `available_cash` | Cash thực tế có thể sử dụng cho BUY sau khi xử lý SELL. | Value space |
| 2 | `required_buy_cash / required` | Tổng giá trị intended của các BUY có khả năng thực thi trước scaling. | Value space |
| 2 | `execution_scale / scale` | Hệ số thu nhỏ đồng đều các BUY khi Cash không đủ; tối đa bằng 1. | Tỷ lệ 0–1 |
| 2 | `executed` | Giá trị giao dịch thực tế được thực hiện sau tradability check và scaling. | Value space |
| 2 | `status trong ledger` | Trạng thái execution của row, gồm EXECUTED, BUY_FAILED, SELL_FAILED, SCALED, HOLD. | Chuỗi |
| 2 | `traded` | Tổng giá trị BUY và SELL thực sự được executed tại kỳ. | Value space |
| 2 | `turnover` | One-way turnover theo contract hiện tại: traded / (2 × pre_trade_NAV). | Tỷ lệ |
| 2 | `weight` | Tỷ trọng output từ pf.weights(); cổ phiếu = values[ticker] / NAV, CASH = cash / NAV. | Tỷ lệ 0–1 |
| 3 | `nav` | Giá trị toàn bộ Portfolio tại các valuation date được engine ghi nhận. | Value space |
| 3 | `stale` | Danh sách các cặp (date, ticker) gặp PRICE_STALE. | Danh sách |
| 3 | `end_date` | Ngày dùng để chốt valuation/NAV cuối segment theo segment-end rule đã khóa. | Ngày |
| 4 | `schedule` | Chuỗi các kỳ (decision_date, execution_date, target) mà engine xử lý lần lượt. | Danh sách |
| 4 | `goal` | Target Portfolio thực tế được engine sử dụng cho kỳ rebalance hiện tại. | Dict |
| 4 | `Target Portfolio mới` | Target được Bước 1 tính lại tại decision_date của kỳ kế tiếp; không carry Target cũ sang kỳ mới. | State |
---

# 8. TỔNG QUAN NHIỆM VỤ NẰM TRONG 4 BƯỚC

## 8.1. BƯỚC 1 — CHỌN CỔ PHIẾU

```text
1.1  Xác minh dữ liệu Market
1.2  Xác minh dữ liệu Financial clustering
1.3  Căn PIT Market–Financial
1.4  Tạo Candidate Universe
1.5  Tính MC1–MC3 và FC1–FC3
1.6  Xếp hạng Combined
1.7  Chọn top 30% và tạo Target Portfolio
```

Các bước 1.1–1.6 là internal computation/validation. Output persist chính:

```text
targets_<strategy>.csv
```

## 8.2. BƯỚC 2 — GIẢ LẬP MUA/BÁN

```text
2.1  Map decision_date → execution_date
2.2  Revalue Current Portfolio tại execution_date
2.3  So Current-vs-Target
2.4  Sinh SELL trước, BUY sau, HOLD khi delta≈0
2.5  Kiểm tra price/tradability theo engine GitHub
2.6  Xử lý BUY_FAILED / SELL_FAILED / proportional scaling
2.7  Chốt ledger, holdings và turnover
```

Output persist:

```text
trade_ledger_<strategy>.csv
holdings_<strategy>.csv
turnover_<strategy>.csv
```

## 8.3. BƯỚC 3 — GIỮ VÀ TÍNH LỜI/LỖ

Portfolio state được giữ trong engine. Tại execution date kế tiếp hoặc `end_date`, engine revalue holdings bằng price basis đã được khóa. Missing price dùng last valid mark và ghi `PRICE_STALE`.

Output persist:

```text
nav_<strategy>.csv
```

Các security return/contribution và pre-rebalance-weight có thể được tính nội bộ hoặc suy từ state nhưng không còn là canonical file riêng.

## 8.4. BƯỚC 4 — THÁNG SAU TÁI CÂN BẰNG

Không tạo handoff CSV riêng. Portfolio state được carry trực tiếp trong engine:

```text
Actual Holdings kỳ t
→ revalue tại execution_date kỳ t+1
→ Target mới
→ Current-vs-Target
→ rebalance mới
```

Sau khi chạy hết segment mới tính/report metrics và benchmark.

# 9. BƯỚC 1 — CHỌN CỔ PHIẾU VÀ TẠO TARGET PORTFOLIO CHO 5 STRATEGY

Mục tiêu của Bước 1 là tạo **Target Portfolio riêng cho từng strategy tại mỗi `decision_date`**, không sử dụng thông tin tương lai.

Config hiện tại khai báo 5 strategy:

```text
1. combined
2. market_only
3. financial_only
4. equal_weight
5. momentum_only
```

Mỗi strategy:

```text
cùng decision_date
↓
đọc đúng dữ liệu được phép sử dụng tại decision_date
↓
áp dụng các eligibility rule tương ứng
↓
tạo danh sách mã riêng
↓
tạo Target Portfolio riêng
↓
sau đó mới được đưa sang cùng backtest engine ở Bước 2
```

Do đó Bước 1 không tạo một Target Portfolio chung cho toàn bộ M3.

Nó tạo riêng:

```text
Target Combined
Target Market-only
Target Financial-only
Target Equal-weight
Target Momentum-only
```

Điểm quan trọng:

không tồn tại một Financial eligibility gate chung
áp trước cả 5 strategy

Financial eligibility chỉ là prerequisite của strategy thực sự sử dụng Financial state theo contract tương ứng.

Cụ thể:
```
Combined
→ Market Eligible Pool ∩ Financial Eligible Pool

Market-only
→ Market Eligible Pool

Financial-only
→ Financial Eligible Pool ∩ traded universe

Equal-weight
→ traded universe

Momentum-only
→ traded universe ∩ mom_126 hợp lệ
```
Do đó, việc một ticker thiếu một hoặc nhiều thông tin tài chính sau:

```text id="n2vm5x"
Financial B label
→ nhãn cụm tài chính B

Financial PIT state
→ trạng thái dữ liệu tài chính hợp lệ theo nguyên tắc PIT tại decision_date

Financial indicator
→ các chỉ số tài chính cần thiết cho strategy

Financial sector coverage
→ ticker/ngành có được mô hình tài chính B hỗ trợ hay không
```

**không đồng nghĩa với việc ticker đó bị loại khỏi tất cả strategy.**

Cụ thể, việc thiếu các thông tin tài chính trên **không tự động loại ticker khỏi**:

```text id="4cw9u9"
Market-only
Equal-weight
Momentum-only
```

vì ba strategy này không yêu cầu Financial state làm điều kiện đầu vào.

Ví dụ, các doanh nghiệp thuộc:

```text id="lgn6dd"
Ngân hàng
Chứng khoán
Bảo hiểm
```

có thể không nằm trong phạm vi của mô hình Financial B, nhưng vẫn có thể tham gia:

```text id="aiv2mi"
Market-only
Equal-weight
Momentum-only
```

nếu ticker thỏa điều kiện universe riêng của strategy tương ứng.

Ngược lại:

```text id="zx0no5"
Combined
Financial-only
```

có sử dụng Financial state, nên ticker phải đáp ứng các yêu cầu tài chính được quy định cho từng strategy.

---

### Tổng quan cách chọn của 5 strategy (5 danh mục)

| STT | Strategy (Danh mục) | Universe | Financial eligibility | Signal / Ranking | Top 30% | Trọng số |
|:---:|---|---|:---:|---|:---:|---|
| 1 | Combined | Market Eligible ∩ Financial Eligible | Có | Market criteria + Financial criteria | Có | Equal weight |
| 2 | Equal-weight | traded universe | Không | Không ranking | Không | Equal weight toàn universe |
| 3 | Momentum-only | traded universe ∩ mom_126 hợp lệ | Không | mom_126 | Có | Equal weight top 30% |

---

## 9.1. STRATEGY 1 — Combined

`Combined` là strategy chính kết hợp Market và Financial.

### Rule được sử dụng

```text
Universe / eligibility
→ Mục 3.4.2 — Combined

Market criteria
→ Mục 3.5.1

Financial criteria
→ Mục 3.5.2

Missing Financial criteria
→ Mục 3.5.3

S_market / S_fin
→ Mục 3.5.4

Combined ranking / tie-break
→ Mục 3.5.5

Top-selection + equal weight
→ Mục 3.6

UNIVERSE_TOO_SMALL
→ Mục 3.7
```

Luồng riêng của Combined:

```text
Market Eligible Pool
∩
Financial Eligible Pool
↓
Combined Candidate Universe
↓
Combined ranking
↓
Mục 3.6
↓
Target Portfolio
```

Combined là strategy sử dụng đồng thời cả Market và Financial branch.

Mọi rule còn ở trạng thái `PROPOSED/OPEN` tại Mục 3 vẫn giữ nguyên trạng thái đó; Mục 9 không tự nâng chúng thành methodology đã khóa.

---

## 9.2. STRATEGY 2 — Equal-weight

`Equal-weight` là research control sử dụng toàn bộ `traded universe` hợp lệ.

### Rule được sử dụng

```text
Universe / eligibility
→ Mục 3.4.5 — Equal-weight

Equal-weight allocation
→ Mục 3.6.2
```

Luồng riêng:

```text
traded universe
↓
lấy toàn bộ ticker hợp lệ
↓
Equal weight
↓
Target Portfolio
```

Equal-weight không sử dụng:

```text
Market ranking
Financial ranking
Financial PIT
Financial eligibility
top 30%
```

và theo implementation hiện tại không áp dụng:

```text
n_min
UNIVERSE_TOO_SMALL
```

Rank trong output, nếu có, chỉ phục vụ deterministic output ordering; không biểu thị chất lượng hoặc mức độ ưu tiên đầu tư.

---

## 9.5. STRATEGY 5 — Momentum-only

`Momentum-only` chỉ sử dụng `mom_126` để lựa chọn/xếp hạng cổ phiếu.

### Rule được sử dụng

```text
Universe + momentum ranking
→ Mục 3.4.5 — Momentum-only

Top-selection + equal weight
→ Mục 3.6
```

Luồng riêng:

```text
traded universe
∩
mom_126 hợp lệ
↓
rank mom_126 giảm dần
↓
Mục 3.6
↓
Target Portfolio
```

Momentum-only không sử dụng:

```text
Financial eligibility
Financial PIT
Financial criteria
Combined ranking
MC2 = downside_vol_63
MC3 = liquidity_21
```

để tính ranking.

Theo implementation hiện tại, Momentum-only không áp dụng:

```text
n_min
UNIVERSE_TOO_SMALL
```

trừ khi strategy contract/config sau này được thay đổi bằng decision mới.

---

## 9.6. Điểm mà 5 strategy bắt đầu dùng chung logic

Sau khi Bước 1 tạo được:

```text
Target Portfolio
```

thì cách lựa chọn cổ phiếu kết thúc.

Từ thời điểm này:

```text
Combined
Market-only
Financial-only
Equal-weight
Momentum-only
```

đều được đưa vào:

```text
cùng engine
```

ở Bước 2.

---

# 10. BƯỚC 2 — GIẢ LẬP MUA/BÁN THEO ENGINE GITHUB

## 10.1. Map `decision_date` sang `execution_date`

Rule đã khóa:

```text
execution_date = phiên giao dịch hợp lệ đầu tiên sau decision_date
```

Runner dùng trading calendar và `bisect_right`, do đó bắt buộc:

```text
execution_date > decision_date
```

## 10.2. Revalue Current Portfolio trước rebalance

Portfolio state gồm:

```text
cash
values[ticker]
marks[ticker]
```

Trong đó:

```text
cash
= số tiền mặt hiện đang có trong danh mục

values[ticker]
= giá trị hiện tại của phần vốn đang nắm giữ ở từng mã cổ phiếu

marks[ticker]
= mức giá gần nhất đã được dùng để định giá mã cổ phiếu đó
```

Tại `execution_date`, cập nhật lại giá trị của từng mã đang nắm giữ trước khi thực hiện giao dịch:

```text
nếu current_price hợp lệ:
    values[ticker] *= current_price / marks[ticker]
    marks[ticker] = current_price

nếu current_price is None:
    values[ticker] giữ nguyên
    marks[ticker] giữ nguyên
    ghi nhận PRICE_STALE
```

Như vậy missing price không tự biến return thành 0; engine giữ nguyên giá trị đang được mark bằng giá hợp lệ gần nhất cho tới khi có giá mới hợp lệ.

Tính `pre_trade_NAV` sau khi revalue:

```text
pre_trade_NAV
=
cash
+
Σ values[ticker]
```

NAV này là giá trị danh mục ngay trước rebalance.

`pre_weight` của từng ticker được tính:

```text
pre_weight_i
=
values[ticker_i] / pre_trade_NAV
```

Đối với Cash:

```text
cash_weight
=
cash / pre_trade_NAV
```

## 10.3. Current-vs-Target

Với union của mã đang nắm và mã trong target:

```text
delta_weight_i = target_weight_i - pre_weight_i
```

- `delta < -EPS` → SELL;
- `delta > EPS` → BUY;
- `|delta| <= EPS` và mã còn trong target → HOLD.

Với EPS = 1e-12, là một ngưỡng kỹ thuật cực nhỏ
để tránh giao dịch do sai số tính toán.

## 10.4. Tính delta_weight và xác định SELL / BUY / HOLD

Với mỗi ticker:
```
delta_weight_i
=
target_weight_i - pre_weight_i
```
SELL nếu:
```
delta_weight_i < -EPS
```
thì:
```
side = SELL
```
Giá trị SELL dự kiến:
```
intended_sell_value_i
=
-delta_weight_i × pre_trade_NAV
```
Ví dụ:
```
pre_weight_FPT = 40%

target_weight_FPT = 30%

delta_weight_FPT = -10%

pre_trade_NAV = 100 triệu đồng
```
thì:
```
intended_sell_value_FPT
= 10 triệu đồng
```

BUY nếu:
```
delta_weight_i > EPS
```
thì:
```
side = BUY
```
Giá trị BUY dự kiến:
```
intended_buy_value_i
=
delta_weight_i × pre_trade_NAV
```

HOLD nếu:
```
|delta_weight_i| <= EPS
và ticker vẫn nằm trong Target:
```
thì:
```
side = HOLD
intended = 0
executed = 0
status = HOLD
```
Cần phân biệt:
```
pre_weight
target_weight
delta_weight
→ đơn vị tỷ trọng
```
và:
```
intended
executed
→ giá trị trong value space của Portfolio
```

## 10.5. Kiểm tra executability và thực hiện rebalance

### 10.5.1. Điều kiện executable — Q12

Một BUY hoặc SELL chỉ executable khi:

```text
price(ticker, execution_date) is not None
AND
volume > 0
AND
ceiling/floor data tồn tại
AND
ceiling/floor rule PASS
```

Thiếu ceiling/floor data → không executable, flag `LIMIT_DATA_MISSING` (Mục 3.8.6).

Canonical tradability:

```text
volume = 0
→ BUY_FAILED và SELL_FAILED

raw_close = ceiling
→ BUY_FAILED

raw_close = floor
→ SELL_FAILED
```

Không có đủ order-book/dư mua-dư bán nên không giả định lệnh vẫn khớp tại giá trần/sàn.

Ceiling/floor được xác định từ C8 raw market information của đúng ticker/phiên. Execution/valuation price basis của portfolio vẫn theo Q11 adj_close.

### 10.5.2. Thực hiện SELL trước

Engine xử lý toàn bộ SELL trước BUY.

Với mỗi SELL:

```text
intended_sell_value
=
-delta_weight × pre_trade_NAV
```

Nếu executable:

```text
values[ticker] -= intended_sell_value

cash += intended_sell_value

executed = intended_sell_value

status = EXECUTED
```

Nếu sau SELL:

```text
values[ticker] <= EPS × pre_trade_NAV
```

thì:

```text
xóa ticker khỏi values
xóa marks[ticker]
```

Nếu SELL không executable:

```text
values[ticker] giữ nguyên
cash không tăng
executed = 0
status = SELL_FAILED
```

SELL_FAILED không giải phóng vốn.

### 10.5.3. Xác định Cash thực tế sau SELL

Sau khi xử lý hết SELL:

```text
available_cash
=
Cash thực tế trong Portfolio
```

Nếu có SELL_FAILED:

```text
available_cash
<
Cash dự kiến nếu mọi SELL thành công
```

Engine không dùng margin và không giả định vốn từ SELL_FAILED đã được giải phóng.

### 10.5.4. Kiểm tra BUY

Với mỗi BUY:

```text
intended_buy_value
=
delta_weight × pre_trade_NAV
```

Nếu BUY không executable:
- executed = 0
- status = BUY_FAILED

BUY_FAILED:
- không làm giảm Cash
- không tạo position mới
- không chọn ticker khác thay thế

Chỉ BUY executable mới được tính vào:

```text
required_buy_cash = Σ intended_buy_value của các BUY executable
```

### 10.5.5. Proportional scaling

Nếu:

```text
required_buy_cash <= available_cash
```

thì:

```text
execution_scale = 1
```

Nếu:

```text
required_buy_cash > available_cash
```

thì:

```text
execution_scale = available_cash / required_buy_cash
```

Tổng quát:

```text
execution_scale = min(1, available_cash / required_buy_cash)
```

Tất cả BUY executable dùng cùng một execution_scale.

### 10.5.6. Thực hiện BUY

Với mỗi BUY executable:

```text
executed_buy_value
=
intended_buy_value × execution_scale
```

Sau execution:

```text
cash
-=
executed_buy_value
```

Nếu ticker chưa tồn tại:

```text
values[ticker]
=
executed_buy_value

marks[ticker]
=
price(ticker, execution_date)
```

Nếu ticker đã tồn tại:

```text
values[ticker]
+=
executed_buy_value
```

Nếu:

```text
execution_scale = 1
```

thì:

```text
status = EXECUTED
```

Nếu:

```text
execution_scale < 1
```

thì:

```text
status = SCALED
```

### 10.5.7. HOLD

HOLD không phát sinh giao dịch:

```text
intended = 0
executed = 0
status = HOLD
```

Do đó:
- không thay đổi position
- không thay đổi Cash
- không tạo turnover

### 10.5.8. Missing price theo từng ngữ cảnh

Cần phân biệt:

**VALUATION tại 12.2:**
```text
price is None
→ PRICE_STALE
→ giữ last valid valuation
```

**SELL tại 12.5:**
```text
price is None / non-tradable
→ SELL_FAILED
```

**BUY tại 12.5:**
```text
price is None / non-tradable
→ BUY_FAILED
```

## 10.6. SELL_FAILED và proportional scaling

SELL_FAILED không làm Cash giảm trực tiếp, nhưng ngăn vốn trong vị thế được chuyển thành Cash.

Với các BUY còn lại có thể thực hiện:

```text
required_buy_cash = Σ intended_buy_value của BUY hợp lệ
execution_scale = min(1, available_cash / required_buy_cash)
```

Mỗi BUY hợp lệ:

```text
executed_buy_value = intended_buy_value × execution_scale
```

Nếu `execution_scale < 1`, status của BUY là `SCALED`.

Một SELL_FAILED có thể tồn tại nhiều kỳ nếu mỗi kỳ Target vẫn muốn giảm/bỏ mã đó nhưng mỗi lệnh SELL mới tiếp tục thất bại. **Không carry lệnh SELL cũ**; mỗi kỳ sinh action mới từ Current-vs-Target.

## 10.7. Output canonical Bước 2

### A. `trade_ledger_<strategy>.csv`

Schema canonical theo engine GitHub:

```text
date
ticker
side
pre_weight
target_weight
intended
executed
scale
status
```

Trong đó `date` là `execution_date`.

Status tối thiểu:

```text
EXECUTED
BUY_FAILED
SELL_FAILED
SCALED
HOLD
```

Không tạo `failed_executions.csv`; failed trade được lọc trực tiếp từ `status`.

### B. `holdings_<strategy>.csv`

Schema theo implementation GitHub hiện hành:

```text
date
ticker
weight
```

Ý nghĩa:

- mỗi row phản ánh tỷ trọng Actual Holdings ngay sau rebalance;
- `CASH` là một row;
- đối với cổ phiếu, `weight` được tính từ `values[ticker] / NAV`;
- đối với `CASH`, `weight = cash / NAV`;
- tổng weight phải xấp xỉ 1 theo tolerance;
- giá trị tuyệt đối của vị thế vẫn tồn tại trong internal Portfolio state thông qua `pf.values` và `pf.cash`, nhưng không được persist thành field `position_value` trong `holdings_<strategy>.csv` theo Git hiện hành.

### C. `turnover_<strategy>.csv`

Schema theo GitHub:

```text
date
turnover
```

Công thức:

```text
traded = executed_buy_value + executed_sell_value

turnover = traded / (2 × pre_trade_NAV)
```

Đây là one-way turnover theo owner decision hiện hành.

Failed/HOLD có:

```text
executed = 0
```

nên không đóng góp turnover.

---

# 11. BƯỚC 3 — HOLDING PERIOD

Sau khi Bước 2 của kỳ t hoàn tất, Portfolio thực tế được giữ trong engine cho tới `execution_date` của kỳ kế tiếp.

Bước 3 không phải một hàm xử lý độc lập trong code.

Luồng:

```text
Actual Holdings sau rebalance kỳ t
↓
giữ Portfolio state
↓
không rebalance giữa kỳ
↓
execution_date kỳ t+1
↓
revalue Current Portfolio theo Mục 10.2
↓
tiếp tục rebalance kỳ t+1
```

## 11.1. Portfolio state được carry sang kỳ tiếp theo

Sau rebalance, engine tiếp tục giữ:

```text
cash
values[ticker]
marks[ticker]
```

Portfolio không được reset về Cash và không tạo Portfolio mới ở kỳ kế tiếp.

Không tạo file handoff riêng giữa hai kỳ; Portfolio state trong engine chính là trạng thái được carry forward.

## 11.2. Trong holding period

Từ `execution_date` kỳ t đến `execution_date` kỳ t+1, engine hiện tại:

- không revalue từng ngày;
- không tính NAV từng ngày;
- không tính weight từng ngày;
- không rebalance giữa kỳ;
- không kiểm tra missing valuation price từng ngày.

Do giá thị trường thay đổi, tỷ trọng kinh tế của các vị thế có thể drift so với tỷ trọng ngay sau rebalance.

Weight drift chỉ được phản ánh khi engine thực hiện `revalue()` tại kỳ kế tiếp.

## 11.3. Kết thúc holding period tại kỳ kế tiếp

Tại `execution_date` kỳ t+1, engine thực hiện lại Mục 10.2:

```text
Current Portfolio
↓
revalue
↓
cập nhật values[ticker]
↓
cập nhật marks[ticker] khi có giá hợp lệ
↓
PRICE_STALE nếu thiếu giá
↓
pre_trade_NAV
```

Sau đó:

```text
pre_weight
=
values[ticker] / pre_trade_NAV
```

và Current Portfolio mới được so sánh với Target Portfolio của kỳ t+1 để thực hiện rebalance.

Do đó:

```text
NAV cuối holding period kỳ t
=
pre_trade_NAV trước rebalance kỳ t+1
```

Đây là cùng một NAV tại cùng một thời điểm, không phải hai phép tính riêng.

## 11.4. Kỳ cuối của segment

Nếu không còn kỳ rebalance tiếp theo, engine sử dụng `end_date` theo Quy tắc 3.9 để chốt valuation cuối segment.

```text
Current Portfolio
↓
revalue tại end_date
↓
PRICE_STALE nếu thiếu giá
↓
NAV cuối segment
```

Tại `end_date`:

```text
không rebalance
không tính delta_weight mới
không BUY
không SELL
```

`end_date` chỉ dùng để chốt giá trị cuối danh mục.

## 11.5. Delisting — phần mở rộng

Main M3 không suy `missing price → delisted`. Runtime hiện dùng `PRICE_STALE` khi không có valuation price mới.

```text
DELISTED_EXIT
= FUTURE EXTENSION
= CHƯA IMPLEMENT
```

Chỉ xem xét `DELISTED_EXIT` sau khi có PIT-safe historical security-status/delisting contract tối thiểu gồm:
- `event_type`
- `available_at`
- `announcement_date`
- `last_trading_date`
- `effective_date`
- `source` / provenance

Không được retroactively giả định đã biết phiên cuối chỉ vì ticker biến mất khỏi dữ liệu giá.

---

# 12. BƯỚC 4 — CHUYỂN SANG KỲ TIẾP THEO

Bước 4 biểu diễn việc engine chuyển sang phần tử tiếp theo của `schedule`; không phải một hàm xử lý độc lập.

Portfolio state được carry sang kỳ tiếp theo theo Mục 11.

Mục này chỉ bổ sung hai nguyên tắc khi bắt đầu kỳ mới.

## 12.1. Target Portfolio phải được tính lại

Tại `decision_date` của kỳ t+1, strategy quay lại Bước 1 và tạo Target Portfolio mới từ thông tin hợp lệ tại thời điểm đó.

```text
decision_date t+1
↓
Candidate Universe mới
↓
ranking / selection mới
↓
Target Portfolio mới
```

Không carry Target Portfolio của kỳ trước sang làm Target của kỳ mới.

Actual Holdings kỳ trước chỉ trở thành Current Portfolio để so sánh với Target mới tại Bước 2.

## 12.2. Không carry lệnh giao dịch cũ

Các action:

```text
BUY
SELL
HOLD
BUY_FAILED
SELL_FAILED
SCALED
```

chỉ thuộc rebalance đã sinh ra chúng.

Sang kỳ mới:

```text
Current Portfolio
+
Target Portfolio mới
↓
tính lại delta_weight
↓
sinh action mới
```

Không carry BUY/SELL cũ và không tự retry một failed order cũ.

Ví dụ:

kỳ t:
```text
VCB → SELL_FAILED
→ VCB vẫn còn trong Current Portfolio
```

Nếu ở kỳ t+1 Target mới vẫn yêu cầu:

```text
VCB = 0%
```

thì Current Portfolio và Target mới tạo ra một SELL mới. Đây không phải lệnh SELL cũ được carry sang.

Chu trình tiếp tục theo Mục 7 cho tới hết segment; xử lý kỳ cuối tuân theo Mục 11.4 và Quy tắc 3.9.

---

# 13. CHẠY 4 BƯỚC TRÊN DEVELOPMENT VÀ HOLDOUT HIỆN HÀNH (TRAIN / TEST SPLIT 2016–2025)

## 13.1. Development (Tập Train / In-Sample 2016–2023)

```text
2016-01-29 → 2023-12-29
96 decision snapshots (8 năm)
```

- Chạy cùng frozen config/engine cho toàn bộ 96 chu kỳ tái cân bằng hàng tháng.
- Khảo sát các quy tắc thực thi (execution protocol), quy tắc cắt lỗ/chốt lời, tỷ trọng phân bổ đều (equal-weight) trên danh mục giao cắt: **Cụm Dẫn dắt Thị trường (Cluster 2) ∩ Cụm Lành mạnh Tài chính (Cluster 1)**.
- Đánh giá hiệu năng in-sample so với VN-Index và các danh mục phân hệ đơn lẻ (Market-only, Financial-only).
- **Tuân thủ ADR D-M3-01 / Decision Q16:** Tuyệt đối KHÔNG báo cáo chỉ số Sharpe Ratio ở giai đoạn Development nhằm ngăn chặn tối ưu hóa quá mức (Overfitting) hoặc Data Snooping. Báo cáo các chỉ số khách quan: Total Return, CAGR, Max Drawdown (MDD), Win Rate, Annualized Volatility, Calmar Ratio, Turnover.

## 13.2. Holdout (Tập Test / Out-of-Sample 2024–2025)

```text
2024-01-31 → 2025-12-31
24 decision snapshots (2 năm)
```

- Chạy kiểm định ngoài mẫu hoàn toàn độc lập với cùng bộ tham số, quy tắc giao dịch đã đóng băng từ tập Development.
- Đo lường độ suy giảm hiệu năng (Generalization Gap / Strategy Decay) giữa In-sample và Out-of-sample.
- Khẳng định tính khả thi và năng lực sinh lời thực tế của chiến lược đa nhân tố trước các biến động thị trường ngoài mẫu mới.

## 13.3. Quy Tắc Thực Thi Độc Lập (Strict Segment Isolation) & Chuẩn DATE_ONLY Tài Chính
- **Tách biệt hoàn toàn Train / Test (Bước 6A & 6B):** Backtest được chạy làm hai phiên độc lập hoàn toàn (`run_backtest_segment`): Tập Train (2016–2023, 95 chu kỳ nắm giữ) và Tập Test (2024–2025, 22 chu kỳ nắm giữ, reset vốn khởi điểm `NAV = 1.0`). Kỳ cuối của Train tuyệt đối không nối lệnh sang Test.
- **Chuẩn DATE_ONLY khi nạp dữ liệu Tài chính tại mỗi `decision_date` (`d_date`):**
  1. Lọc chống Look-Ahead Bias: `publication_date < d_date` (báo cáo công bố trong ngày `d_date` không được dùng ngay trong ngày đó, chỉ có hiệu lực từ kỳ giao dịch sau).
  2. Lấy báo cáo mới nhất đã công bố của từng doanh nghiệp (`sort_values(['year', 'quarter']).groupby('symbol').last()`).
  3. Kiểm tra hạn sử dụng báo cáo (Staleness Filter: `year >= d_year - 2`).

Chỉ chạy bằng đúng rule đã khóa trước khi mở Holdout. Sharpe không được báo cáo.

Tuy nhiên, upstream clustering model A/B đã từng được đánh giá
trên dữ liệu bao gồm giai đoạn 2024–2025 trước khi M3 chạy.

Vì vậy Holdout phải được mô tả là:
- tách biệt đối với portfolio-rule evaluation;
- không dùng để tune strategy dựa trên return;
- nhưng không được mô tả là hoàn toàn unseen đối với toàn bộ
  quá trình lựa chọn upstream clustering model.

Final Evaluation sau 31/12/2025 là lớp đánh giá tiếp theo
sau khi strategy đã được freeze.

Mỗi segment có run directory độc lập:

```text
data/experiments/m3/<segment>/<run_id>/
```
60 và 24 là decision snapshot count, không đồng nghĩa mọi target đều có execution trong segment:
```
decision_count = số decision snapshots
execution_count = số decision có execution_date hợp lệ trong cùng segment
valuation_end_date = phiên giao dịch cuối cùng của segment
```
---

# 14. CÁC STRATEGY ĐƯỢC CHẠY TRONG CÙNG OUTPUT CONTRACT

## 14.1. Combined — chiến lược chính

Universe:

```text
Market Eligible Pool
∩
Financial Eligible Pool
```

Sử dụng Market + Financial signal/ranking theo config đã khóa.

Nếu đủ điều kiện, chọn top 30% và phân bổ equal weight.

## 14.2. Equal-weight — đối chứng

Universe:

```text
traded universe
```

Không sử dụng Market/Financial ranking.

Không chọn top 30%.

Toàn bộ universe được phân bổ equal weight.

## 14.5. Momentum-only — đối chứng

Universe:

```text
traded universe
∩
mom_126 hợp lệ
```

Ranking:

```text
mom_126
```

Chọn top 30% và phân bổ equal weight.

Không yêu cầu Financial eligibility hoặc Financial B coverage.

Tên strategy từ config được dùng trực tiếp trong output suffix.

VNINDEX là benchmark chính thức, không phải strategy.

---

# 15. VÍ DỤ MINH HỌA CHI TIẾT QUA 3 KỲ

Ví dụ này chỉ minh họa mechanics của backtest, không phải kết quả nghiên cứu thật.

Đơn vị của:

```text
cash
values[ticker]
intended
executed
NAV
```

trong ví dụ là:

```text
triệu đồng
```

Để dễ tính toán, giả sử danh mục ban đầu có:

```text
cash = 100 triệu đồng
```

Trong code thật, engine khởi tạo:

```text
cash = 1.0
```

Việc dùng `100 triệu đồng` chỉ giúp minh họa dễ đọc hơn; tỷ trọng và logic không thay đổi.

---

## 15.1. Lịch 3 kỳ

```text
Kỳ 1:
decision_date  = 31/01/2024
execution_date = 01/02/2024

Kỳ 2:
decision_date  = 29/02/2024
execution_date = 01/03/2024

Kỳ 3:
decision_date  = 29/03/2024
execution_date = 01/04/2024

end_date = 29/04/2024
```

Trong cả ba kỳ, giả sử sau khi thực hiện Market–Financial PIT và eligibility:

```text
N_candidates = 11
```

Do đó:

```text
n_select
=
ceil(0.30 × 11)
=
4
```

Vì danh mục phân bổ equal-weight:

```text
target_weight
=
1 / 4
=
25%
```

Mỗi kỳ Target Portfolio chính thức gồm đúng:

```text
4 mã
×
25%
```

---

# KỲ 1

# BƯỚC 1 — CHỌN CỔ PHIẾU

## 1.1. Financial PIT

Ví dụ FPT có:

```text
FY2022:
usable_from_date = 15/03/2023

FY2023:
usable_from_date = 20/02/2024
```

Tại:

```text
decision_date = 31/01/2024
```

ta có:

```text
15/03/2023 <= 31/01/2024

20/02/2024 > 31/01/2024
```

Vì vậy:

```text
usable_financial_years
=
{2022}
```

và:

```text
selected_fiscal_year
=
2022
```

FY2023 chưa được sử dụng vì tại `decision_date` nó chưa đạt `usable_from_date`.

Giả sử CTG không có bất kỳ fiscal year nào thỏa:

```text
usable_from_date <= decision_date
```

thì:

```text
CTG
→ FINANCIAL_NOT_AVAILABLE
```

và CTG không thể đi vào Financial Eligible Pool ở kỳ này.

---

## 1.2. Candidate Universe

Giả sử:

```text
Market Eligible Pool
=
{
 FPT, HPG, MWG, VNM, VCB, SSI,
 GAS, VIC, STB, MSN, VRE,
 CTG, DGC
}
```

Financial Eligible Pool:

```text
{
 FPT, HPG, MWG, VNM, VCB, SSI,
 GAS, VIC, STB, MSN, VRE,
 SAB
}
```

Candidate Universe:

```text
Candidate Universe
=
Market Eligible Pool
∩
Financial Eligible Pool
```

suy ra:

```text
{
 FPT,
 HPG,
 MWG,
 VNM,
 VCB,
 SSI,
 GAS,
 VIC,
 STB,
 MSN,
 VRE
}
```

Do đó:

```text
N_candidates = 11
```

---

## 1.3. Combined Ranking

Ví dụ sau sử dụng công thức MC1–MC3, FC1–FC3
và Combined Ranking đã khóa tại Mục 3.

Giả sử sau khi chạy rule chính thức, kết quả ranking là:

| rank | ticker |
|---:|---|
| 1 | FPT |
| 2 | HPG |
| 3 | MWG |
| 4 | VCB |
| 5 | VNM |
| 6 | SSI |
| 7 | GAS |
| 8 | VIC |
| 9 | STB |
| 10 | MSN |
| 11 | VRE |

Số mã chọn:

```text
n_select
=
ceil(0.30 × 11)
=
4
```

Mỗi mã:

```text
target_weight
=
1 / 4
=
0.25
=
25%
```

Target Portfolio kỳ 1:

| decision_date | ticker | rank | target_weight | candidates | status |
|---|---|---:|---:|---:|---|
| 31/01/2024 | FPT | 1 | 0.25 | 11 | OK |
| 31/01/2024 | HPG | 2 | 0.25 | 11 | OK |
| 31/01/2024 | MWG | 3 | 0.25 | 11 | OK |
| 31/01/2024 | VCB | 4 | 0.25 | 11 | OK |

---

# BƯỚC 2 — GIẢ LẬP MUA/BÁN KỲ 1

## 2.1. Portfolio ban đầu

Trước execution đầu tiên:

```text
cash = 100

values = {}

marks = {}
```

Do chưa có cổ phiếu:

```text
revalue()
→ không có ticker nào để cập nhật
```

Vì vậy:

```text
pre_trade_NAV = 100
```

Pre-weight:

```text
pre_weight_FPT = 0
pre_weight_HPG = 0
pre_weight_MWG = 0
pre_weight_VCB = 0
```

---

## 2.2. Giá tại 01/02/2024

Giả sử:

| ticker | current_price | volume | Trạng thái | BUY executable? |
|---|---:|---:|---|---|
| FPT | 100 | > 0 | bình thường | Có |
| HPG | 50 | > 0 | bình thường | Có |
| MWG | 40 | > 0 | đóng cửa tại giá trần | Không |
| VCB | 80 | > 0 | bình thường | Có |

MWG vẫn có price nhưng:

```text
BUY MWG
→ không executable do giá trần
→ BUY_FAILED
```

---

## 2.3. Current-vs-Target

### FPT

```text
target_weight_FPT
=
25%

pre_weight_FPT
=
0%
```

Do đó:

```text
delta_weight_FPT
=
25% - 0%
=
+25%
```

Vì:

```text
delta_weight_FPT > 0
```

nên:

```text
side = BUY
```

Giá trị BUY dự kiến:

```text
intended_buy_value_FPT
=
delta_weight_FPT × pre_trade_NAV
```

```text
=
25% × 100
=
25 triệu
```

Tương tự:

```text
intended_buy_value_HPG = 25
intended_buy_value_MWG = 25
intended_buy_value_VCB = 25
```

---

## 2.4. Kiểm tra BUY

MWG không executable.

Do đó chỉ các BUY executable được tính vào:

```text
required_buy_cash
=
25 FPT
+
25 HPG
+
25 VCB
=
75
```

Trong khi:

```text
available_cash = 100
```

Do đó:

```text
execution_scale
=
min(
    1,
    available_cash / required_buy_cash
)
```

```text
=
min(
    1,
    100 / 75
)
=
1
```

Không cần scaling.

---

## 2.5. Execution kỳ 1

| ticker | side | pre_weight | target_weight | intended | executed | scale | status |
|---|---|---:|---:|---:|---:|---:|---|
| FPT | BUY | 0 | 0.25 | 25 | 25 | 1 | EXECUTED |
| HPG | BUY | 0 | 0.25 | 25 | 25 | 1 | EXECUTED |
| MWG | BUY | 0 | 0.25 | 25 | 0 | 1 | BUY_FAILED |
| VCB | BUY | 0 | 0.25 | 25 | 25 | 1 | EXECUTED |

Portfolio sau giao dịch:

```text
values[FPT] = 25
marks[FPT]  = 100

values[HPG] = 25
marks[HPG]  = 50

values[VCB] = 25
marks[VCB]  = 80

cash = 25
```

MWG:

```text
không tạo values[MWG]
không tạo marks[MWG]
```

vì BUY thất bại.

---

## 2.6. Actual Holdings kỳ 1

Theo schema GitHub hiện hành, `holdings_<strategy>.csv` chỉ persist:

```text
date
ticker
weight
```

Output holdings tại `execution_date = 01/02/2024`:

| date | ticker | weight |
|---|---|---:|
| 01/02/2024 | FPT | 25% |
| 01/02/2024 | HPG | 25% |
| 01/02/2024 | VCB | 25% |
| 01/02/2024 | CASH | 25% |

Giá trị tuyệt đối của các vị thế vẫn được engine giữ trong internal Portfolio state qua `values[ticker]` và `cash`; chúng không được persist thành field riêng trong holdings output.

Mặc dù Target muốn MWG 25%, Actual Portfolio giữ:

```text
25% Cash
```

do:

```text
MWG BUY_FAILED
```

---

## 2.7. Turnover kỳ 1

Executed BUY:

```text
FPT = 25
HPG = 25
VCB = 25
```

Tổng:

```text
traded
=
75
```

Turnover:

```text
turnover
=
75 / (2 × 100)
=
0.375
=
37.5%
```

---

# BƯỚC 3 — HOLDING PERIOD KỲ 1

Sau rebalance:

```text
cash = 25

values:
FPT = 25
HPG = 25
VCB = 25

marks:
FPT = 100
HPG = 50
VCB = 80
```

Trong holding period:

```text
không revalue mỗi ngày
không tính NAV mỗi ngày
không tính weight mỗi ngày
không rebalance giữa kỳ
không kiểm tra missing price mỗi ngày
```

Portfolio state chỉ được giữ trong RAM.

---

# BƯỚC 4 — CHUYỂN SANG KỲ 2

Không tạo Portfolio mới.

Không reset:

```text
cash
values
marks
```

MWG từng:

```text
BUY_FAILED
```

nhưng lệnh BUY cũ không được carry sang kỳ 2.

Kỳ 2 quay lại Bước 1 và tạo Target mới.

---

# KỲ 2

# BƯỚC 1 — TARGET MỚI

Tại:

```text
decision_date = 29/02/2024
```

FY2023 của FPT đã đạt:

```text
usable_from_date = 20/02/2024
```

vì:

```text
20/02/2024 <= 29/02/2024
```

nên:

```text
usable_financial_years
=
{2022, 2023}
```

và:

```text
selected_fiscal_year
=
2023
```

Như vậy Financial state của cùng một mã có thể thay đổi giữa hai kỳ theo PIT.

---

## Ranking kỳ 2

Giả sử Candidate Universe vẫn có:

```text
11 mã
```

Ranking mới:

| rank | ticker |
|---:|---|
| 1 | FPT |
| 2 | MWG |
| 3 | VNM |
| 4 | SSI |
| 5 | HPG |
| 6 | VCB |
| 7 | GAS |
| 8 | VIC |
| 9 | STB |
| 10 | MSN |
| 11 | VRE |

Target kỳ 2:

```text
FPT = 25%
MWG = 25%
VNM = 25%
SSI = 25%
```

HPG và VCB không còn trong Target:

```text
target_weight_HPG = 0
target_weight_VCB = 0
```

---

# BƯỚC 2 — REVALUE KỲ 2

Ngày:

```text
execution_date = 01/03/2024
```

Giả sử:

```text
FPT current_price = 120
HPG current_price = None
VCB current_price = 88
```

---

## FPT

Trước đó:

```text
values[FPT] = 25
marks[FPT] = 100
```

Revalue:

```text
values[FPT]
=
25 × 120 / 100
=
30
```

Sau đó:

```text
marks[FPT] = 120
```

---

## HPG — missing price

```text
current_price = None
```

Do đó:

```text
values[HPG] giữ nguyên = 25

marks[HPG] giữ nguyên = 50

ghi nhận:
PRICE_STALE(01/03/2024, HPG)
```

Không đặt:

```text
values[HPG] = 0
```

---

## VCB

```text
values[VCB]
=
25 × 88 / 80
=
27.5
```

Sau đó:

```text
marks[VCB] = 88
```

---

## Cash

```text
cash = 25
```

---

## pre_trade_NAV kỳ 2

```text
pre_trade_NAV
=
30
+
25
+
27.5
+
25
=
107.5
```

Do đó:

```text
NAV = 107.5 triệu đồng
```

---

# PRE_WEIGHT KỲ 2

FPT:

```text
pre_weight_FPT
=
30 / 107.5
≈
27.9070%
```

HPG:

```text
pre_weight_HPG
=
25 / 107.5
≈
23.2558%
```

VCB:

```text
pre_weight_VCB
=
27.5 / 107.5
≈
25.5814%
```

Cash:

```text
25 / 107.5
≈
23.2558%
```

Đây là weight drift so với Actual Holdings ngay sau kỳ 1.

---

# CURRENT VS TARGET KỲ 2

Engine không cần tạo một biến trung gian chứa giá trị tiền mục tiêu tuyệt đối.

Mỗi action được xác định trực tiếp từ:

```text
delta_weight_i
=
target_weight_i - pre_weight_i
```

Sau đó:

```text
BUY:
intended_buy_value_i
=
delta_weight_i × pre_trade_NAV
```

hoặc:

```text
SELL:
intended_sell_value_i
=
-delta_weight_i × pre_trade_NAV
```

---

## FPT — SELL bớt

```text
target_weight_FPT
=
25%

pre_weight_FPT
≈
27.9070%
```

Do đó:

```text
delta_weight_FPT
=
25% - 27.9070%
≈
-2.9070%
```

Vì:

```text
delta_weight_FPT < 0
```

nên:

```text
side = SELL
```

Giá trị SELL dự kiến:

```text
intended_sell_value_FPT
=
-delta_weight_FPT × pre_trade_NAV
```

```text
≈
2.9070% × 107.5
=
3.125 triệu
```

---

## HPG — SELL toàn bộ

```text
target_weight_HPG = 0%

pre_weight_HPG
≈
23.2558%
```

Do đó:

```text
delta_weight_HPG
=
0% - 23.2558%
=
-23.2558%
```

```text
intended_sell_value_HPG
=
-delta_weight_HPG × pre_trade_NAV
```

```text
≈
23.2558% × 107.5
=
25 triệu
```

---

## VCB — SELL toàn bộ

```text
target_weight_VCB
=
0%

pre_weight_VCB
≈
25.5814%
```

```text
delta_weight_VCB
=
0% - 25.5814%
=
-25.5814%
```

Do đó:

```text
intended_sell_value_VCB
=
-delta_weight_VCB × pre_trade_NAV
```

```text
≈
25.5814% × 107.5
=
27.5 triệu
```

---

## MWG — BUY

```text
pre_weight_MWG = 0%

target_weight_MWG = 25%
```

```text
delta_weight_MWG
=
25% - 0%
=
+25%
```

Do đó:

```text
intended_buy_value_MWG
=
delta_weight_MWG × pre_trade_NAV
```

```text
=
25% × 107.5
=
26.875 triệu
```

---

## VNM — BUY

```text
pre_weight_VNM = 0%

target_weight_VNM = 25%
```

```text
delta_weight_VNM = +25%
```

Do đó:

```text
intended_buy_value_VNM
=
25% × 107.5
=
26.875 triệu
```

---

## SSI — BUY

```text
pre_weight_SSI = 0%

target_weight_SSI = 25%
```

```text
delta_weight_SSI = +25%
```

Do đó:

```text
intended_buy_value_SSI
=
25% × 107.5
=
26.875 triệu
```

---

# SELL ĐƯỢC THỰC HIỆN TRƯỚC

## FPT

Giả sử SELL executable:

```text
executed_sell_value_FPT
=
3.125
```

```text
status = EXECUTED
```

Sau SELL:

```text
values[FPT]
=
30 - 3.125
=
26.875
```

Cash:

```text
cash
=
25 + 3.125
=
28.125
```

---

## HPG

HPG không có valid price:

```text
price(HPG, 01/03/2024)
=
None
```

Do đó:

```text
SELL_FAILED
```

```text
executed = 0
```

HPG vẫn:

```text
values[HPG] = 25
marks[HPG] = 50
```

Cash không nhận được 25 triệu dự kiến.

---

## VCB

Giả sử SELL executable:

```text
executed_sell_value_VCB
=
27.5
```

```text
status = EXECUTED
```

VCB bị bán hết:

```text
xóa values[VCB]

xóa marks[VCB]
```

Cash trở thành:

```text
cash
=
28.125 + 27.5
=
55.625
```

---

# BUY VÀ PROPORTIONAL SCALING KỲ 2

Ba BUY đều executable:

```text
intended_buy_value_MWG = 26.875

intended_buy_value_VNM = 26.875

intended_buy_value_SSI = 26.875
```

Tổng:

```text
required_buy_cash
=
26.875
+
26.875
+
26.875
=
80.625
```

Nhưng:

```text
available_cash
=
55.625
```

Do:

```text
HPG SELL_FAILED
```

không giải phóng 25 triệu Cash.

Do đó:

```text
execution_scale
=
available_cash / required_buy_cash
```

```text
=
55.625 / 80.625
≈
0.689922
```

Mỗi BUY executable:

```text
executed_buy_value
=
intended_buy_value × execution_scale
```

MWG:

```text
executed_buy_value_MWG
=
26.875 × 0.689922
≈
18.541667
```

VNM:

```text
executed_buy_value_VNM
≈
18.541667
```

SSI:

```text
executed_buy_value_SSI
≈
18.541667
```

---

# LEDGER KỲ 2

| ticker | side | pre_weight | target_weight | intended | executed | scale | status |
|---|---|---:|---:|---:|---:|---:|---|
| FPT | SELL | 27.9070% | 25% | 3.125 | 3.125 | 1 | EXECUTED |
| HPG | SELL | 23.2558% | 0% | 25 | 0 | 1 | SELL_FAILED |
| VCB | SELL | 25.5814% | 0% | 27.5 | 27.5 | 1 | EXECUTED |
| MWG | BUY | 0% | 25% | 26.875 | 18.541667 | 0.689922 | SCALED |
| VNM | BUY | 0% | 25% | 26.875 | 18.541667 | 0.689922 | SCALED |
| SSI | BUY | 0% | 25% | 26.875 | 18.541667 | 0.689922 | SCALED |

---

# ACTUAL HOLDINGS KỲ 2

Theo schema GitHub hiện hành, output holdings tại `execution_date = 01/03/2024` là:

| date | ticker | weight |
|---|---|---:|
| 01/03/2024 | FPT | 25.0000% |
| 01/03/2024 | HPG | 23.2558% |
| 01/03/2024 | MWG | 17.2481% |
| 01/03/2024 | VNM | 17.2481% |
| 01/03/2024 | SSI | 17.2481% |
| 01/03/2024 | CASH | 0% |

Internal Portfolio state tương ứng vẫn giữ:

```text
values[FPT] = 26.875000
values[HPG] = 25.000000
values[MWG] = 18.541667
values[VNM] = 18.541667
values[SSI] = 18.541667
cash = 0
```

NAV tại thời điểm này:

```text
107.5 triệu
```

Actual Portfolio khác Target vì:

```text
HPG SELL_FAILED
+
BUY bị proportional scaling
```

---

# TURNOVER KỲ 2

Executed SELL:

```text
FPT = 3.125
VCB = 27.5
```

Tổng:

```text
executed_sell_value
=
30.625
```

Executed BUY:

```text
MWG = 18.541667
VNM = 18.541667
SSI = 18.541667
```

Tổng:

```text
executed_buy_value
=
55.625
```

Do đó:

```text
traded
=
30.625
+
55.625
=
86.25
```

Turnover:

```text
turnover
=
86.25 / (2 × 107.5)
≈
0.401163
=
40.1163%
```

HPG không đóng góp turnover vì:

```text
SELL_FAILED
executed = 0
```

---

# BƯỚC 3 — HOLDING PERIOD KỲ 2

State được carry:

```text
cash = 0

values:
FPT = 26.875
HPG = 25
MWG = 18.541667
VNM = 18.541667
SSI = 18.541667

marks:
FPT = 120
HPG = 50
MWG = 40
VNM = 80
SSI = 30
```

HPG vẫn:

```text
marks[HPG] = 50
```

vì tại kỳ 2 không có giá mới hợp lệ.

---

# BƯỚC 4 — CHUYỂN SANG KỲ 3

Kỳ 2:

```text
SELL HPG
→ SELL_FAILED
```

Nhưng engine không carry lệnh SELL cũ sang kỳ 3.

Kỳ 3 quay lại Bước 1 và tạo Target mới.

---

# KỲ 3

# BƯỚC 1 — TARGET MỚI

Giả sử Candidate Universe tiếp tục có:

```text
11 mã
```

Ranking:

| rank | ticker |
|---:|---|
| 1 | FPT |
| 2 | HPG |
| 3 | MWG |
| 4 | VCB |
| 5 | VNM |
| 6 | SSI |
| 7 | GAS |
| 8 | VIC |
| 9 | STB |
| 10 | MSN |
| 11 | VRE |

Target kỳ 3:

```text
FPT = 25%
HPG = 25%
MWG = 25%
VCB = 25%
```

Kỳ trước:

```text
HPG target = 0
→ SELL_FAILED
```

Nhưng kỳ này:

```text
HPG target = 25%
```

Do đó engine không tự retry SELL cũ.

Action mới phải được tính lại từ:

```text
Current Portfolio
vs
Target Portfolio mới
```

---

# BƯỚC 2 — REVALUE KỲ 3

Tại:

```text
execution_date = 01/04/2024
```

giả sử:

```text
FPT:
marks = 120
current_price = 120

HPG:
marks = 50
current_price = 55

MWG:
marks = 40
current_price = 40

VNM:
marks = 80
current_price = 80

SSI:
marks = 30
current_price = 30
```

---

## FPT

```text
values[FPT]
=
26.875 × 120 / 120
=
26.875
```

```text
marks[FPT] = 120
```

---

## HPG — giá xuất hiện trở lại sau PRICE_STALE

Trước đó:

```text
marks[HPG] = 50
```

Tại `execution_date` kỳ 3:

```text
current_price_HPG = 55
```

Do đó:

```text
values[HPG]
=
25 × 55 / 50
=
27.5
```

Sau đó:

```text
marks[HPG] = 55
```

Biến động từ last valid mark `50` đến giá mới `55` được phản ánh tại lần revalue này.

---

## MWG

```text
values[MWG]
=
18.541667 × 40 / 40
=
18.541667
```

```text
marks[MWG] = 40
```

---

## VNM

```text
values[VNM]
=
18.541667 × 80 / 80
=
18.541667
```

---

## SSI

```text
values[SSI]
=
18.541667 × 30 / 30
=
18.541667
```

---

# pre_trade_NAV KỲ 3

```text
pre_trade_NAV
=
26.875
+
27.5
+
18.541667
+
18.541667
+
18.541667
=
110
```

Do đó:

```text
NAV = 110 triệu
```

---

# PRE_WEIGHT KỲ 3

FPT:

```text
pre_weight_FPT
=
26.875 / 110
≈
24.4318%
```

HPG:

```text
pre_weight_HPG
=
27.5 / 110
=
25%
```

MWG:

```text
pre_weight_MWG
=
18.541667 / 110
≈
16.8561%
```

VNM:

```text
pre_weight_VNM
≈
16.8561%
```

SSI:

```text
pre_weight_SSI
≈
16.8561%
```

VCB:

```text
pre_weight_VCB
=
0%
```

---

# CURRENT VS TARGET KỲ 3

Target:

```text
FPT = 25%
HPG = 25%
MWG = 25%
VCB = 25%

VNM = 0%
SSI = 0%
```

Engine tiếp tục dùng:

```text
delta_weight_i
=
target_weight_i - pre_weight_i
```

---

## HPG — HOLD

```text
target_weight_HPG
=
25%

pre_weight_HPG
=
25%
```

Do đó:

```text
delta_weight_HPG
=
25% - 25%
=
0
```

Vì:

```text
|delta_weight_HPG| <= EPS
```

và HPG vẫn nằm trong Target:

```text
side = HOLD

intended = 0

executed = 0

status = HOLD
```

Điều này cũng minh họa:

```text
Kỳ 2:
HPG → SELL_FAILED

Kỳ 3:
HPG → HOLD
```

Lệnh SELL cũ không được carry sang.

---

## FPT — BUY thêm

```text
target_weight_FPT
=
25%

pre_weight_FPT
≈
24.4318%
```

Do đó:

```text
delta_weight_FPT
=
25% - 24.4318%
≈
+0.5682%
```

Vì:

```text
delta_weight_FPT > 0
```

nên:

```text
side = BUY
```

Giá trị BUY dự kiến:

```text
intended_buy_value_FPT
=
delta_weight_FPT × pre_trade_NAV
```

```text
≈
0.5682% × 110
=
0.625 triệu
```

---

## MWG — BUY thêm

```text
target_weight_MWG
=
25%

pre_weight_MWG
≈
16.8561%
```

Do đó:

```text
delta_weight_MWG
=
25% - 16.8561%
≈
+8.1439%
```

Giá trị BUY dự kiến:

```text
intended_buy_value_MWG
=
delta_weight_MWG × pre_trade_NAV
```

```text
≈
8.1439% × 110
=
8.958333 triệu
```

---

## VNM — SELL toàn bộ

```text
target_weight_VNM
=
0%

pre_weight_VNM
≈
16.8561%
```

Do đó:

```text
delta_weight_VNM
=
0% - 16.8561%
=
-16.8561%
```

Giá trị SELL dự kiến:

```text
intended_sell_value_VNM
=
-delta_weight_VNM × pre_trade_NAV
```

```text
≈
16.8561% × 110
=
18.541667 triệu
```

Giả sử SELL executable:

```text
executed
=
18.541667

status
=
EXECUTED
```

VNM bị bán hết:

```text
xóa values[VNM]

xóa marks[VNM]
```

---

## SSI — SELL nhưng không executable

```text
target_weight_SSI
=
0%

pre_weight_SSI
≈
16.8561%
```

```text
delta_weight_SSI
=
0% - 16.8561%
=
-16.8561%
```

Do đó:

```text
intended_sell_value_SSI
=
-delta_weight_SSI × pre_trade_NAV
```

```text
≈
16.8561% × 110
=
18.541667 triệu
```

Giả sử tại `execution_date`:

```text
price hợp lệ

volume > 0

raw_close = floor
```

SELL không executable:

```text
executed = 0

status = SELL_FAILED
```

SSI vẫn:

```text
values[SSI]
=
18.541667
```

---

## VCB — BUY mới

VCB hiện không nằm trong danh mục:

```text
pre_weight_VCB
=
0%
```

Target:

```text
target_weight_VCB
=
25%
```

Do đó:

```text
delta_weight_VCB
=
25% - 0%
=
+25%
```

Giá trị BUY dự kiến:

```text
intended_buy_value_VCB
=
delta_weight_VCB × pre_trade_NAV
```

```text
=
25% × 110
=
27.5 triệu
```

Giả sử VCB executable.

---

# SELL ĐƯỢC THỰC HIỆN TRƯỚC

VNM SELL thành công:

```text
cash
=
18.541667
```

SSI:

```text
SELL_FAILED
```

nên không tạo thêm Cash.

Do đó:

```text
available_cash
=
18.541667
```

---

# PROPORTIONAL SCALING KỲ 3

Các BUY executable:

```text
intended_buy_value_FPT
=
0.625

intended_buy_value_MWG
=
8.958333

intended_buy_value_VCB
=
27.5
```

Do đó:

```text
required_buy_cash
=
0.625
+
8.958333
+
27.5
=
37.083333
```

Trong khi:

```text
available_cash
=
18.541667
```

Nên:

```text
execution_scale
=
available_cash / required_buy_cash
```

```text
=
18.541667 / 37.083333
=
0.5
```

Tất cả BUY executable dùng chung:

```text
execution_scale = 0.5
```

---

## FPT

```text
executed_buy_value_FPT
=
intended_buy_value_FPT × execution_scale
```

```text
=
0.625 × 0.5
=
0.3125
```

Sau BUY:

```text
values[FPT]
=
26.875 + 0.3125
=
27.1875
```

---

## MWG

```text
executed_buy_value_MWG
=
8.958333 × 0.5
=
4.479167
```

Sau BUY:

```text
values[MWG]
=
18.541667 + 4.479167
=
23.020834
```

---

## VCB

```text
executed_buy_value_VCB
=
27.5 × 0.5
=
13.75
```

VCB chưa tồn tại trong Portfolio trước BUY này.

Giả sử tại:

```text
execution_date = 01/04/2024
```

giá VCB mà `price()` trả về là:

```text
current_price_VCB
=
price(VCB, 01/04/2024)
=
100
```

Do đó sau BUY:

```text
values[VCB]
=
13.75
```

và:

```text
marks[VCB]
=
current_price_VCB
=
100
```

`marks[VCB] = 100` trở thành giá gần nhất dùng để định giá VCB cho lần `revalue()` tiếp theo.

---

# LEDGER KỲ 3

| ticker | side | pre_weight | target_weight | intended | executed | scale | status |
|---|---|---:|---:|---:|---:|---:|---|
| VNM | SELL | 16.8561% | 0% | 18.541667 | 18.541667 | 1 | EXECUTED |
| SSI | SELL | 16.8561% | 0% | 18.541667 | 0 | 1 | SELL_FAILED |
| HPG | HOLD | 25% | 25% | 0 | 0 | 1 | HOLD |
| FPT | BUY | 24.4318% | 25% | 0.625 | 0.3125 | 0.5 | SCALED |
| MWG | BUY | 16.8561% | 25% | 8.958333 | 4.479167 | 0.5 | SCALED |
| VCB | BUY | 0% | 25% | 27.5 | 13.75 | 0.5 | SCALED |

---

# ACTUAL HOLDINGS SAU KỲ 3

Theo schema GitHub hiện hành, output holdings tại `execution_date = 01/04/2024` là:

| date | ticker | weight |
|---|---|---:|
| 01/04/2024 | FPT | 24.7159% |
| 01/04/2024 | HPG | 25.0000% |
| 01/04/2024 | MWG | 20.9280% |
| 01/04/2024 | SSI | 16.8561% |
| 01/04/2024 | VCB | 12.5000% |
| 01/04/2024 | CASH | 0% |

Internal Portfolio state tương ứng vẫn giữ:

```text
values[FPT] = 27.187500
values[HPG] = 27.500000
values[MWG] = 23.020833
values[SSI] = 18.541667
values[VCB] = 13.750000
cash = 0
```

NAV tại thời điểm này:

```text
110 triệu
```

Tổng weight:

```text
100%
```

Actual Holdings vẫn khác Target do:

```text
SSI SELL_FAILED
+
các BUY bị proportional scaling
```

---

# TURNOVER KỲ 3

Executed SELL:

```text
VNM
=
18.541667
```

SSI:

```text
SELL_FAILED

executed = 0
```

Executed BUY:

```text
FPT = 0.3125

MWG = 4.479167

VCB = 13.75
```

Tổng BUY:

```text
18.541667
```

Tổng:

```text
traded
=
18.541667
+
18.541667
=
37.083334
```

Turnover:

```text
turnover
=
37.083334 / (2 × 110)
≈
0.168561
=
16.8561%
```

---

# BƯỚC 3 — HOLDING PERIOD SAU KỲ 3

Portfolio state:

```text
cash = 0

values:
FPT = 27.1875
HPG = 27.5
MWG = 23.020833
SSI = 18.541667
VCB = 13.75

marks:
FPT = 120
HPG = 55
MWG = 40
SSI = 30
VCB = 100
```

Không còn kỳ rebalance thứ tư trong ví dụ.

Danh mục được giữ tới:

```text
end_date = 29/04/2024
```

---

# END_DATE — CHỐT NAV CUỐI

Giả sử tại:

```text
end_date = 29/04/2024
```

có:

| ticker | marks hiện tại | current_price |
|---|---:|---:|
| FPT | 120 | 132 |
| HPG | 55 | `None` |
| MWG | 40 | 44 |
| SSI | 30 | 27 |
| VCB | 100 | 105 |

---

## FPT

```text
values[FPT]
=
27.1875 × 132 / 120
=
29.90625
```

Sau đó:

```text
marks[FPT] = 132
```

---

## HPG — missing price tại end_date

```text
current_price
=
None
```

Do đó:

```text
values[HPG] giữ nguyên
=
27.5
```

```text
marks[HPG] giữ nguyên
=
55
```

Ghi nhận:

```text
PRICE_STALE(29/04/2024, HPG)
```

---

## MWG

```text
values[MWG]
=
23.020833 × 44 / 40
≈
25.322917
```

Sau đó:

```text
marks[MWG] = 44
```

---

## SSI

```text
values[SSI]
=
18.541667 × 27 / 30
=
16.6875
```

Sau đó:

```text
marks[SSI] = 27
```

---

## VCB

Lần BUY đầu tiên kỳ 3 đã lưu:

```text
marks[VCB] = 100
```

Tại `end_date`:

```text
current_price_VCB = 105
```

Do đó:

```text
values[VCB]
=
13.75 × 105 / 100
=
14.4375
```

Sau đó:

```text
marks[VCB] = 105
```

---

# NAV CUỐI

```text
NAV_end
=
29.90625
+
27.5
+
25.322917
+
16.6875
+
14.4375
```

suy ra:

```text
NAV_end
≈
113.854167 triệu đồng
```

Tại `end_date`:

```text
không tạo Target mới

không tính delta_weight

không BUY

không SELL

không rebalance

không tạo turnover mới

không tạo holdings sau rebalance mới
```

Chỉ thực hiện:

```text
revalue
↓
PRICE_STALE nếu thiếu giá
↓
tính NAV cuối
↓
append NAV
```

---

# NAV XUYÊN SUỐT 3 KỲ

`nav_<strategy>.csv`:

| date | nav |
|---|---:|
| 01/02/2024 | 100.000000 |
| 01/03/2024 | 107.500000 |
| 01/04/2024 | 110.000000 |
| 29/04/2024 | 113.854167 |

Lợi suất có thể được suy từ chuỗi NAV:

```text
01/02 → 01/03:

107.5 / 100 - 1
=
+7.50%
```

```text
01/03 → 01/04:

110 / 107.5 - 1
≈
+2.3256%
```

```text
01/04 → 29/04:

113.854167 / 110 - 1
≈
+3.5038%
```

Engine không tính return hằng ngày trong holding period.

---

# TỔNG HỢP CÁC TRƯỜNG HỢP ĐÃ MINH HỌA

| Trường hợp | Kỳ | Kết quả |
|---|---|---|
| `N_candidates = 11` | Cả 3 kỳ | `ceil(30% × 11) = 4` |
| Equal-weight allocation của Target minh họa | Cả 3 kỳ | 4 mã × 25% |
| Financial PIT | Kỳ 1 → 2 | FPT chuyển FY2022 → FY2023 khi `usable_from_date` cho phép |
| `FINANCIAL_NOT_AVAILABLE` | Kỳ 1 | CTG không vào Financial Eligible Pool |
| Portfolio ban đầu 100% Cash | Kỳ 1 | `revalue()` không có ticker để xử lý |
| BUY thành công | Kỳ 1 | FPT, HPG, VCB |
| BUY_FAILED do giá trần | Kỳ 1 | MWG |
| BUY_FAILED giữ Cash | Kỳ 1 | 25 triệu còn ở Cash |
| Weight drift | Kỳ 2 | FPT từ 25% → khoảng 27.907% |
| `PRICE_STALE` | Kỳ 2 | HPG thiếu giá |
| Giữ last valid mark | Kỳ 2 | `marks[HPG] = 50` |
| SELL một phần | Kỳ 2 | FPT có `intended_sell_value = 3.125` |
| SELL toàn bộ thành công | Kỳ 2 | VCB bị xóa khỏi `values/marks` |
| SELL_FAILED do thiếu price | Kỳ 2 | HPG |
| SELL_FAILED làm thiếu Cash | Kỳ 2 | Không nhận được 25 triệu từ HPG |
| Proportional scaling | Kỳ 2 | MWG/VNM/SSI cùng scale ≈ 0.689922 |
| Giá xuất hiện lại sau stale | Kỳ 3 | HPG được revalue từ mark 50 → 55 |
| Không carry action cũ | Kỳ 3 | HPG từ SELL_FAILED → HOLD |
| HOLD | Kỳ 3 | HPG có `delta_weight = 0` |
| SELL toàn bộ thành công | Kỳ 3 | VNM |
| SELL_FAILED do giá sàn | Kỳ 3 | SSI |
| Nhiều BUY cùng scale | Kỳ 3 | FPT/MWG/VCB cùng scale = 0.5 |
| Position mới | Kỳ 3 | `values[VCB]=13.75`, `marks[VCB]=current_price tại execution_date` |
| Portfolio không reset | Cả 3 kỳ | `cash`, `values`, `marks` được carry |
| Missing price tại `end_date` | Cuối kỳ 3 | HPG tiếp tục `PRICE_STALE` |
| `end_date` không rebalance | Cuối kỳ 3 | Chỉ revalue + append NAV |
| Failed/HOLD không tạo turnover | Cả 3 kỳ | `executed = 0` nên không đi vào `traded` |

---

# TÓM TẮT VÒNG LẶP

```text
KỲ 1

Bước 1
→ 11 candidates
→ top 4
→ FPT / HPG / MWG / VCB
→ mỗi mã 25%

Bước 2
→ BUY FPT
→ BUY HPG
→ MWG BUY_FAILED
→ BUY VCB

Bước 3
→ giữ FPT + HPG + VCB + Cash

Bước 4
→ sang kỳ 2
        ↓

KỲ 2

Bước 1
→ 11 candidates
→ FPT / MWG / VNM / SSI

Bước 2
→ revalue
→ FPT weight drift
→ HPG PRICE_STALE
→ FPT SELL một phần
→ HPG SELL_FAILED
→ VCB SELL toàn bộ
→ MWG / VNM / SSI BUY bị SCALED

Bước 3
→ giữ Actual Portfolio

Bước 4
→ sang kỳ 3
        ↓

KỲ 3

Bước 1
→ 11 candidates
→ FPT / HPG / MWG / VCB

Bước 2
→ revalue
→ HPG có giá trở lại
→ HPG HOLD
→ VNM SELL thành công
→ SSI SELL_FAILED
→ FPT / MWG / VCB BUY bị SCALED
→ VCB là position mới
→ marks[VCB] lấy current_price tại execution_date

Bước 3
→ giữ Actual Portfolio tới end_date

Bước 4
→ không còn kỳ tiếp theo
→ revalue tại end_date
→ HPG PRICE_STALE
→ append NAV cuối
→ kết thúc segment
```

---

# 16. SCHEMA CANONICAL M3-A THEO OUTPUT GITHUB

Mục này định nghĩa các canonical output của M3 theo implementation GitHub hiện hành.

Ý nghĩa của từng field được ghi trực tiếp trong schema để tránh tạo thêm bảng mô tả lặp lại.

---

## 16.1. `targets_<strategy>.csv`

Ý nghĩa:

> Strategy muốn nắm những mã nào tại mỗi `decision_date`.

Schema:

```text
decision_date
→ ngày strategy tạo Target Portfolio bằng thông tin hợp lệ tại thời điểm đó

execution_date
→ phiên giao dịch hợp lệ kế tiếp (có thể > segment_end_date; khi đó status = NOT_EXECUTED_SEGMENT_END)

ticker
→ mã cổ phiếu được chọn vào Target Portfolio
→ có thể để trống nếu kỳ đó chỉ ghi status và không có pick

rank
→ thứ tự ticker trong danh sách được chọn
→ bắt đầu từ 1

target_weight
→ tỷ trọng mục tiêu mà strategy muốn phân bổ cho ticker

candidates
→ tổng số ticker trong Candidate Universe trước bước chọn cuối cùng
→ không phải số ticker cuối cùng được chọn

status
→ trạng thái tạo target tại kỳ đó
→ ví dụ:
   OK
   UNIVERSE_TOO_SMALL
   NO_CANDIDATES (Equal-weight/Momentum-only không còn mã hợp lệ → giữ 100% CASH)
   NOT_EXECUTED_SEGMENT_END (Mục 3.9)

candidates
→ được đếm SAU khi loại FINANCIAL_CRITERIA_MISSING (Mục 3.5.3)
```

Ví dụ:

```text
candidates = 20
top_share = 30%
→ n_select = 6
```

nên:

```text
candidates
≠
số ticker cuối cùng được chọn
```

---

## 16.2. `trade_ledger_<strategy>.csv`

Ý nghĩa:

> Engine muốn BUY/SELL gì tại `execution_date` và thực tế đã thực hiện được bao nhiêu.

Schema:

```text
date
→ execution_date của kỳ rebalance

ticker
→ mã cổ phiếu mà action áp dụng

side
→ hướng action
→ BUY / SELL / HOLD

pre_weight
→ tỷ trọng thực tế của ticker
  sau khi Current Portfolio được revalue
  nhưng trước rebalance

target_weight
→ tỷ trọng Target Portfolio yêu cầu cho ticker
→ nếu ticker không còn trong target thì bằng 0

intended
→ giá trị giao dịch engine muốn thực hiện
  trước khi xét failed trade hoặc scaling

executed
→ giá trị giao dịch thực tế đã được thực hiện
→ failed trade thì bằng 0

scale
→ hệ số scaling của BUY executable khi Cash không đủ
→ tối đa bằng 1

status
→ kết quả thực thi action
→ EXECUTED
→ BUY_FAILED
→ SELL_FAILED
→ SCALED
→ HOLD

flag
→ LIMIT_DATA_MISSING khi lệnh FAILED vì thiếu dữ liệu trần/sàn (Mục 3.8.6); trống trong trường hợp khác
```

Quan hệ:

```text
pre_weight
+
target_weight
↓
xác định phần cần rebalance
↓
intended
↓
tradability + available Cash
↓
executed
```

Lưu ý:

```text
scale = 1.0
```

không tự động có nghĩa giao dịch thành công.

Ví dụ:

```text
side = BUY
executed = 0
scale = 1.0
status = BUY_FAILED
```

Do đó phải đọc:

```text
scale
+
executed
+
status
```

cùng nhau.

---

## 16.3. `holdings_<strategy>.csv`

Ý nghĩa:

> Sau rebalance, Portfolio thực tế đang nắm giữ những gì.

Schema:

```text
date
→ execution_date mà holdings được ghi lại
→ trạng thái sau khi rebalance kỳ đó hoàn tất

ticker
→ tài sản thực tế đang nằm trong Portfolio
→ có thể là cổ phiếu hoặc:
   CASH

weight
→ tỷ trọng thực tế của ticker hoặc Cash trong NAV
```

Đối với cổ phiếu:

```text
weight
=
values[ticker] / NAV
```

Đối với Cash:

```text
weight
=
cash / NAV
```

Cần phân biệt:

```text
targets_<strategy>.csv
→ strategy muốn nắm gì

holdings_<strategy>.csv
→ Portfolio thực tế đang nắm gì
```

Hai file có thể khác nhau do:

```text
BUY_FAILED
SELL_FAILED
SCALED
```

Canonical holdings hiện tại chỉ persist:

```text
date
ticker
weight
```

không persist:

```text
position_value
```

---

## 16.4. `turnover_<strategy>.csv`

Ý nghĩa:

> Mức độ giao dịch thực tế của Portfolio tại mỗi kỳ rebalance.

Schema:

```text
date
→ execution_date của kỳ rebalance

turnover
→ tỷ lệ giá trị BUY + SELL thực sự executed
  so với pre_trade_NAV
```

Theo contract hiện tại:

```text
traded
=
executed BUY
+
executed SELL
```

và:

```text
turnover
=
traded
/
(2 × pre_trade_NAV)
```

Do đó:

```text
BUY_FAILED
SELL_FAILED
```

có:

```text
executed = 0
```

nên không làm tăng turnover.

---

## 16.5. `nav_<strategy>.csv`

Ý nghĩa:

> Giá trị toàn bộ Portfolio của strategy theo thời gian.

Schema:

```text
date
→ ngày Portfolio được valuation
→ thường gồm:
   execution_date
   và valuation cuối tại end_date

nav
→ tổng giá trị Portfolio tại ngày đó
```

Trong engine:

```text
NAV
=
cash
+
Σ values[ticker]
```

Tại `execution_date`:

```text
Current Portfolio
↓
revalue
↓
ghi NAV
↓
rebalance
```

Nếu một ticker không có giá hợp lệ khi revalue:

```text
PRICE_STALE
```

thì engine giữ mark trước đó cho vị thế đó.

---

## 16.6. `benchmark_vnindex.csv`

Ý nghĩa:

> Đường NAV chuẩn hóa của VNINDEX dùng để so sánh với strategy.

Schema:

```text
date
→ valuation date dùng để so sánh với strategy

nav
→ VNINDEX close đã được chuẩn hóa về NAV
  với ngày đầu tiên bằng 1
```

Implementation:

```text
benchmark_nav(date)
=
VNINDEX_close(date)
/
VNINDEX_close(first_date)
```

Do đó:

```text
benchmark NAV tại ngày đầu
=
1
```

File này lưu normalized NAV, không phải trực tiếp giá trị điểm VNINDEX gốc.

---

## 16.7. `metrics.json`

Ý nghĩa:

> Tổng hợp performance/execution metrics của từng strategy và benchmark.

Schema chính cho mỗi strategy:

```text
periods
→ số khoảng return giữa các NAV liên tiếp
→ không nhất thiết bằng số decision_date

total_return
→ tổng lợi suất từ NAV đầu đến NAV cuối

cagr
→ tốc độ tăng trưởng kép năm hóa

volatility_annual
→ volatility của period return
  được annualize theo sqrt(12)

max_drawdown
→ mức sụt giảm NAV lớn nhất
  so với peak trước đó

avg_turnover
→ turnover trung bình của các kỳ rebalance

avg_cash_after_trading
→ tỷ trọng CASH trung bình
  sau các lần rebalance

failed_buys
→ số ledger row có:
   status = BUY_FAILED

failed_sells
→ số ledger row có:
   status = SELL_FAILED

scaled_buys
→ số BUY row có:
   status = SCALED

limit_data_missing
→ số cặp (ticker, execution_date) bị chặn vì thiếu dữ liệu trần/sàn

price_stale
→ số lần xuất hiện cặp:
   (date, ticker)
   mà engine không có giá mới hợp lệ khi revalue
```

Nếu segment cho phép Sharpe:

```text
sharpe_rf0
→ Sharpe ratio với risk-free rate = 0
```

Ngoài từng strategy, `metrics.json` còn có:

```text
vnindex
→ metrics tính trên benchmark VNINDEX

adj_glitches_repaired
→ số adjusted-price glitches
  được PriceBook repair trong run
```

---

## 16.8. `manifest.json`

Ý nghĩa:

> Metadata nhận diện, mô tả lần chạy M3 và ghim nguồn gốc (provenance) để bảo đảm khả năng tái lập (reproducibility) theo Mục 5.3 và Mục 6.

Schema:

```text
config
→ đường dẫn config được sử dụng cho run

config_sha256
→ SHA-256 của nội dung config
→ dùng để xác định chính xác config đã chạy

git_commit
→ mã băm SHA git commit tại thời điểm thực thi run
→ bảo đảm tính tái lập của thuật toán và mã nguồn

status
→ trạng thái config tại thời điểm run
→ ví dụ:
   PROPOSED
   LOCKED

segment
→ segment đang chạy
→ development
→ holdout
→ final

run_id
→ định danh duy nhất của lần chạy
→ gồm UTC timestamp + phần hash của config

targets_only
→ true:
   chỉ tạo Target Portfolio

→ false:
   chạy full backtest

counts
→ thống kê target-generation theo từng strategy

inputs_sha256
→ mã băm SHA-256 của toàn bộ runtime inputs bắt buộc để đảm bảo tính tái lập:
   terminal_sha256: hash của data/web/delta-intelligence-v4/terminal.sqlite
   indicators_sha256: hash của indicators.sqlite
   availability_sha256: hash của availability.csv
   b_pit_labels_sha256: hash của labels.csv trong B-PIT artifact (null nếu targets-only chạy bằng B v4 reference)
   c8_benchmark_sha256 / c8_calendar_sha256 / c8_prices_sha256: hash của từng file C8
   (c8_prices_sha256 = null với targets-only hoặc khi chạy --skip-c8-prices-hash)

financial_source
→ B_PIT (bắt buộc cho full run) hoặc B_V4_REFERENCE_NOT_PIT (chỉ targets-only readiness)

segment_start / segment_end_date / end_date
→ ranh giới segment và phiên định giá cuối (Mục 3.9)

git_dirty
→ true nếu src/scripts/configs có thay đổi chưa commit lúc chạy
```

Bên trong:

```text
counts
└── <strategy>
    ├── decisions
    │   → tổng số decision_date được xử lý
    │
    ├── executed
    │   → số decision có execution_date <= segment_end_date
    ├── too_small
    │   → số kỳ có status = UNIVERSE_TOO_SMALL
    └── not_executed_segment_end
        → số kỳ có status = NOT_EXECUTED_SEGMENT_END

inputs_sha256
├── terminal_sha256
├── indicators_sha256
├── availability_sha256
├── b_pit_labels_sha256
├── c8_benchmark_sha256
├── c8_calendar_sha256
└── c8_prices_sha256
```

Canonical manifest đầy đủ gồm:

```text
config
config_sha256
git_commit
git_dirty
status
segment
segment_start
segment_end_date
end_date
run_id
targets_only
financial_source
counts
inputs_sha256
```

Đồng bộ provenance: Theo yêu cầu của Mục 5.3 và Mục 6, manifest bắt buộc phải ghim provenance gồm commit hash và toàn bộ runtime inputs. `scripts/run_m3.py` ghi đầy đủ các trường trên (commit 03/11/2026).

---

## 16.9. Quan hệ giữa các canonical output

```text
Strategy
↓
targets_<strategy>.csv
→ strategy muốn nắm gì
↓
Execution Engine
↓
trade_ledger_<strategy>.csv
→ thực tế BUY/SELL gì
↓
holdings_<strategy>.csv
→ thực tế đang nắm gì
↓
turnover_<strategy>.csv
→ giao dịch nhiều hay ít
↓
nav_<strategy>.csv
→ danh mục có giá trị bao nhiêu
↓
metrics.json
→ kết quả tổng hợp

VNINDEX
↓
benchmark_vnindex.csv
↓
metrics.json

Run metadata
↓
manifest.json
```

---

## 16.10. `universe_audit_<strategy>.csv`

Ý nghĩa:

> Tại mỗi `decision_date`, ticker nào được xét, có vào Candidate Universe không, và nếu không thì vì sao.

Schema:

```text
decision_date
ticker
market_cluster
market_eligible          (true/false)
financial_year           (selected_fiscal_year hoặc trống)
financial_cluster
financial_eligible       (true/false hoặc trống với strategy không dùng Financial)
in_candidate_universe    (true/false)
reason                   (một primary reason, trống nếu được chọn vào Candidate Universe)
flags                    (ví dụ FC_MISSING:roe)
```

`reason` dùng đúng tập lý do của Mục 3: `MARKET_ILLIQUID`, `MARKET_NOT_IN_LEADING_CLUSTER`, `CLUSTER_PROFILE_AMBIGUOUS`, `FINANCIAL_SECTOR_NO_B`, `FINANCIAL_NOT_AVAILABLE`, `FINANCIAL_STALE`, `FINANCIAL_STATE_MISSING`, `FINANCIAL_MODEL_BEFORE_CUTOFF`, `FINANCIAL_MODEL_NOT_READY`, `FINANCIAL_NOT_IN_ALLOWED_CLUSTER`, `FINANCIAL_CRITERIA_MISSING`.

Kiểm tra: số dòng `in_candidate_universe = true` tại mỗi kỳ phải bằng `candidates` trong `targets_<strategy>.csv`.

Equal-weight và Momentum-only có thể chỉ ghi `MARKET_ILLIQUID` / thiếu `mom_126`.

---

# 17. BENCHMARK — VNINDEX

## 17.1. Vai trò

VNINDEX là benchmark chính thức hiện hành. Market-only, Financial-only, Equal-weight và Momentum-only là research controls, không phải benchmark.

## 17.2. Căn thời gian

VNINDEX phải được căn đúng các evaluation/execution dates của từng segment, không tạo gap legacy và không dùng ngày tương lai để thay cho quan sát thiếu.

## 17.3. Return basis — Q11

Main canonical M3 sử dụng:

```text
price basis = adj_close
transaction cost = 0
slippage = 0
cash return = 0
```

`adj_close` được mô tả là adjusted total-return proxy theo input hiện hành.

VNINDEX là price index. Do đó mọi bảng/biểu so sánh phải ghi rõ basis mismatch; không mô tả hai chuỗi là hoàn toàn tương đương về return basis.

### Secondary price-only

Secondary price-only scenario được giữ như một validation/sensitivity concept nhưng hiện:

```text
SECONDARY_PRICE_ONLY = NOT_READY
```

Lý do: project hiện chưa có corporate-action dataset/readiness đủ để tái dựng canonical price-only series một cách reproducible.

Do đó:
- không chạy price-only
- không tự coi `raw_close` là canonical price-only
- không block main `adj_close` backtest

Khi sau này có corporate-action readiness, price-only phải mở qua readiness gate riêng.

## 17.4. Metrics

Development/Holdout tối thiểu có thể báo cáo:

```text
Total/Cumulative Return
CAGR nếu hợp lệ
Annualized Volatility
Maximum Drawdown
Turnover (strategy only)
Cash ratio (strategy only)
failed execution counts (strategy only)
```

Các metric bổ sung chỉ dùng khi contract đủ điều kiện. Sharpe không dùng trong Development/Holdout; Final Evaluation mới được phép báo cáo Sharpe.

## 17.5. Final Evaluation

Chỉ mở khi dữ liệu sau `2025-12-31` pass readiness + unseen-status audit và exact window đã khóa trước khi xem performance.

# 18. SAU KHI CHẠY XONG 4 BƯỚC MỚI TÍNH PERFORMANCE

Đầu vào canonical:

```text
nav_<strategy>.csv
turnover_<strategy>.csv
holdings_<strategy>.csv
trade_ledger_<strategy>.csv
benchmark_vnindex.csv
```

Runner/reporting tạo `metrics.json` với tối thiểu:

```text
periods
total_return
cagr
volatility_annual
max_drawdown
avg_turnover
avg_cash_after_trading
failed_buys
failed_sells
scaled_buys
price_stale
```
Sharpe chỉ ở Final Evaluation.

Kịch bản chính có transaction cost = 0 và slippage = 0,
do đó gross return và net return của base scenario là tương đương.

---

# 19. CHECKLIST TOÀN BỘ M3-A THEO 4 BƯỚC

## 19.1. Bước 1 — Chọn cổ phiếu

```text
[ ] Market input/version/hash validated
[ ] B-PIT built + audited + pinned
[ ] Financial input/version/hash validated
[ ] Financial runtime PIT = usable filter → max(fiscal_year) frozen
[ ] Gate B-PIT tại Mục 3.1.5 có test trước, đúng và sau cutoff, cùng trường hợp FY đã chọn thiếu mô hình hợp lệ
[ ] Q-date availability rule frozen
[ ] Financial stale_months = 18 frozen
[ ] ILLIQUID exclusion frozen
[ ] Market leading selector = median mom_126; tie median mdd_126 frozen
[ ] Financial allowed clusters = leading (Cụm Dẫn dắt / Lành mạnh); order ROE then D/E frozen
[ ] MC1 = mom_126 / động lượng 6 tháng frozen
[ ] MC2 = downside_vol_63 / biến động giảm 63 phiên frozen
[ ] MC3 = liquidity_21 / thanh khoản 21 phiên frozen
[ ] FC1 = ROE frozen
[ ] FC2 = F-score frozen
[ ] FC3 = Z-score frozen
[ ] Financial missing rule 0.5 + all-missing exclusion frozen
[ ] S_market formula frozen
[ ] S_fin formula frozen
[ ] Combined = 0.5 × S_market + 0.5 × S_fin frozen
[ ] tie = liquidity_21 desc → ticker asc frozen
[ ] n_min = 10 frozen
[ ] targets_<strategy>.csv created
```

## 19.2. Bước 2 — Giả lập mua/bán

```text
[ ] execution_date > decision_date
[ ] execution_date phải nằm trong boundary của segment để được execution
[ ] Target boundary vẫn persist với NOT_EXECUTED_SEGMENT_END
[ ] Current Portfolio revalued
[ ] Current-vs-Target calculated
[ ] SELL executed before BUY
[ ] volume=0 blocks BUY+SELL
[ ] raw_close=ceiling blocks BUY
[ ] raw_close=floor blocks SELL
[ ] BUY_FAILED / SELL_FAILED / SCALED handled
[ ] Q17 adjusted-price repair test PASS
[ ] trade_ledger_<strategy>.csv created
[ ] holdings_<strategy>.csv đúng schema date + ticker + weight
[ ] CASH được biểu diễn như một row trong holdings
[ ] turnover_<strategy>.csv uses / (2 × pre_trade_NAV)
```

## 19.3. Bước 3 — Giữ và tính lời/lỗ

```text
[ ] portfolio state carried, not reset
[ ] missing valuation price uses PRICE_STALE / stale mark
[ ] không suy missing price thành delisting
[ ] price_stale counted
[ ] NAV revalued at next execution/end date
[ ] nav_<strategy>.csv created
[ ] valuation_end_date không vượt segment_end
```

## 19.4. Bước 4 — Tái cân bằng

```text
[ ] next Target recomputed with same frozen rules
[ ] no old action carried forward
[ ] weight drift enters next Current Portfolio
[ ] loop continues to segment end
```

## 19.5. Segment boundary validation

```text
[ ] decision_date trong segment vẫn tạo/lưu Target
[ ] execution_date > segment_end → NOT_EXECUTED_SEGMENT_END
[ ] boundary Target không tạo trade/turnover/holding change
[ ] Development không sử dụng execution/valuation price sau 31/12/2023
[ ] Holdout không sử dụng execution/valuation price sau 31/12/2025
[ ] segment trước không sử dụng dữ liệu giá của segment kế tiếp để hoàn tất return
```

## 19.6. Return/benchmark validation
```
[ ] main price basis = adj_close
[ ] VNINDEX documented as price index
[ ] basis mismatch disclosed
[ ] secondary price-only = NOT_READY và không block main
[ ] main transaction cost = 0
[ ] main slippage = 0
[ ] cost sensitivity không nằm trong main run
```

## 19.7. Reproducibility

```text
[ ] benchmark_vnindex.csv created
[ ] metrics.json created
[ ] manifest.json được tạo đúng schema GitHub hiện hành
[ ] config = LOCKED và hash pinned trước official run
```

---

# PHẦN B — M3-B: TRIỂN KHAI WEB FULLSTACK & TỰ ĐỘNG HÓA PIPELINE (DELTA M3-B)

> **Dự án:** DELTA — Phân cụm động lượng & Chiến lược đầu tư TTCK Việt Nam (2016–2025)  
> **Run chuẩn hóa:** `M3_10Y_CANONICAL_2016_2025`  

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

![Kiến trúc luồng dữ liệu M3-B](../Giao%20diện/Kiến%20trúc%20luồng%20dữ%20liệu%20M3-B.jpg)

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
