#!/usr/bin/env python3
"""
scripts/build_quarterly_indicators.py

Tính toán 19 Chỉ số Tài chính Quý (15 chỉ số chuẩn + 4 điểm đánh giá sức khỏe F/M/Z-Score)
từ tập dữ liệu BCTC Chuẩn Vàng (market_bctc_quarterly_gold_final.csv).

Các nguyên tắc phương pháp luận:
1. Đơn vị tính: Hoàn toàn theo từng Quý BCTC (symbol, year, quarter, fiscal_date).
2. Khử mùa vụ TTM: Rolling 4 quý liên tiếp cho các chỉ tiêu Luân chuyển & KQKD (Doanh thu, LNST, CFO, EBIT).
   Nếu thiếu bất kỳ quý nào trong chuỗi 4 quý, đánh dấu None (MISSING_INPUT, không forward-fill).
3. Tăng trưởng cùng kỳ YoY: So sánh quý t với đúng cùng kỳ năm trước t-4.
4. Giá thị trường: Lấy raw_close tại phiên giao dịch cuối cùng của Quý BCTC (quarter_end_price <= fiscal_date).
5. Bảo toàn ngày công bố (publication_date): Giữ nguyên dấu vết Point-in-Time cho phân cụm M3.
"""

import argparse
import math
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd


def safe_div(a, b):
    """Chia an toàn, trả về None nếu mẫu số bằng 0 hoặc có phần tử None/NaN."""
    if a is None or b is None or pd.isna(a) or pd.isna(b) or b == 0:
        return None
    val = float(a) / float(b)
    return None if (math.isnan(val) or math.isinf(val)) else val


def safe_float(v):
    if v is None or pd.isna(v) or isinstance(v, bool):
        return None
    try:
        val = float(v)
        return None if (math.isnan(val) or math.isinf(val)) else val
    except (ValueError, TypeError):
        return None


def get_quarter_end_price(price_df, fiscal_date, max_gap_days=30):
    """
    Tìm giá đóng cửa cuối quý (raw_close) trong phiên giao dịch gần nhất
    trước hoặc đúng ngày fiscal_date, với độ lệch tối đa max_gap_days.
    """
    if price_df is None or price_df.empty:
        return None, None
    sub = price_df[(price_df['trade_date'] <= fiscal_date) & 
                   (price_df['trade_date'] >= fiscal_date - pd.Timedelta(days=max_gap_days))]
    if not sub.empty:
        last = sub.iloc[-1]
        return safe_float(last['raw_close']), last['trade_date'].strftime('%Y-%m-%d')
    return None, None


def quarter_to_idx(year, quarter_str):
    q_map = {'Q1': 1, 'Q2': 2, 'Q3': 3, 'Q4': 4}
    q_num = q_map.get(str(quarter_str).upper(), 0)
    return int(year) * 4 + q_num


def compute_symbol_indicators(sym_df, price_df):
    """
    Tính toán toàn bộ 19 chỉ số cho tất cả các quý của 1 mã cổ phiếu.
    """
    sym_df = sym_df.copy()
    sym_df['fiscal_date_dt'] = pd.to_datetime(sym_df['fiscal_date'])
    sym_df['q_idx'] = [quarter_to_idx(y, q) for y, q in zip(sym_df['year'], sym_df['quarter'])]
    sym_df = sym_df.sort_values('q_idx').reset_index(drop=True)

    # Dictionary lưu trữ nhanh dữ liệu từng quý theo q_idx
    q_data = {}
    for idx, row in sym_df.iterrows():
        q_data[row['q_idx']] = row

    results = []

    for idx, row in sym_df.iterrows():
        t = row['q_idx']
        res = {
            'symbol': row['symbol'],
            'year': row['year'],
            'quarter': row['quarter'],
            'fiscal_date': row['fiscal_date'],
            'publication_date': row['publication_date'],
            'publication_source': row['publication_source'],
        }

        # 1. Các khoản mục BCTC kỳ hiện tại (t)
        rev_t = safe_float(row.get('code_10'))
        cogs_t = safe_float(row.get('code_11'))
        gp_t = safe_float(row.get('code_20'))
        pbt_t = safe_float(row.get('code_50'))
        np_t = safe_float(row.get('code_60'))
        eps_rep = safe_float(row.get('code_70'))
        ca_t = safe_float(row.get('code_100'))
        cash_t = safe_float(row.get('code_110'))
        rec_t = safe_float(row.get('code_131'))
        inv_t = safe_float(row.get('code_140'))
        ta_t = safe_float(row.get('code_270'))
        tl_t = safe_float(row.get('code_300'))
        cl_t = safe_float(row.get('code_310'))
        eq_t = safe_float(row.get('code_400'))
        cap_t = safe_float(row.get('code_411'))
        cfo_t = safe_float(row.get('code_cfo'))

        # Lãi vay ước lượng & EBIT
        # Nếu không có lãi vay riêng biệt: EBIT = LNTT (code_50)
        ebit_t = pbt_t

        # 2. Số lượng cổ phiếu lưu hành & Giá cuối quý
        shares = safe_div(cap_t, 10000.0) if cap_t and cap_t > 0 else None
        res['shares'] = shares

        f_date = row['fiscal_date_dt']
        q_price, q_price_date = get_quarter_end_price(price_df, f_date)
        res['price'] = q_price
        res['price_date'] = q_price_date

        # Vốn hóa thị trường
        res['market_cap'] = (q_price * shares) if (q_price is not None and shares is not None) else None

        # BVPS & P/B
        bvps = safe_div(eq_t, shares) if (eq_t is not None and shares is not None) else None
        res['bvps'] = bvps

        if bvps is None or q_price is None:
            res['pb'] = None
        elif bvps <= 0:
            res['pb'] = None  # NEGATIVE_EQUITY
        else:
            res['pb'] = safe_div(q_price, bvps)

        # 3. Chuỗi trượt 4 quý TTM: t, t-1, t-2, t-3
        has_ttm = (t - 1 in q_data) and (t - 2 in q_data) and (t - 3 in q_data)
        if has_ttm:
            r1, r2, r3 = q_data[t - 1], q_data[t - 2], q_data[t - 3]
            rev_list = [rev_t, safe_float(r1.get('code_10')), safe_float(r2.get('code_10')), safe_float(r3.get('code_10'))]
            np_list = [np_t, safe_float(r1.get('code_60')), safe_float(r2.get('code_60')), safe_float(r3.get('code_60'))]
            cfo_list = [cfo_t, safe_float(r1.get('code_cfo')), safe_float(r2.get('code_cfo')), safe_float(r3.get('code_cfo'))]
            ebit_list = [ebit_t, safe_float(r1.get('code_50')), safe_float(r2.get('code_50')), safe_float(r3.get('code_50'))]

            rev_ttm = sum(rev_list) if all(x is not None for x in rev_list) else None
            np_ttm = sum(np_list) if all(x is not None for x in np_list) else None
            cfo_ttm = sum(cfo_list) if all(x is not None for x in cfo_list) else None
            ebit_ttm = sum(ebit_list) if all(x is not None for x in ebit_list) else None
        else:
            rev_ttm, np_ttm, cfo_ttm, ebit_ttm = None, None, None, None

        res['revenue_ttm'] = rev_ttm
        res['net_profit_ttm'] = np_ttm

        # EPS TTM & P/E
        eps_ttm = safe_div(np_ttm, shares) if (np_ttm is not None and shares is not None) else None
        res['eps'] = eps_ttm
        res['eps_ttm'] = eps_ttm

        if eps_ttm is None or q_price is None:
            res['pe'] = None
            res['pe_ttm'] = None
        elif eps_ttm <= 0:
            res['pe'] = None  # NEGATIVE_EARNINGS
            res['pe_ttm'] = None
        else:
            res['pe'] = safe_div(q_price, eps_ttm)
            res['pe_ttm'] = res['pe']

        # 4. Kỳ cùng kỳ năm trước: t - 4
        has_yoy = (t - 4 in q_data)
        if has_yoy:
            r_prior = q_data[t - 4]
            rev_p = safe_float(r_prior.get('code_10'))
            np_p = safe_float(r_prior.get('code_60'))
            eq_p = safe_float(r_prior.get('code_400'))
            ta_p = safe_float(r_prior.get('code_270'))
            cl_p = safe_float(r_prior.get('code_310'))
            tl_p = safe_float(r_prior.get('code_300'))
            ca_p = safe_float(r_prior.get('code_100'))
            cogs_p = safe_float(r_prior.get('code_11'))
            gp_p = safe_float(r_prior.get('code_20'))
            rec_p = safe_float(r_prior.get('code_131'))
            shares_p = safe_div(safe_float(r_prior.get('code_411')), 10000.0)
            cfo_p = safe_float(r_prior.get('code_cfo'))
        else:
            rev_p, np_p, eq_p, ta_p, cl_p, tl_p, ca_p, cogs_p, gp_p, rec_p, shares_p, cfo_p = [None] * 12

        # 5. Khả năng sinh lời: ROE, ROA, Biên lợi nhuận
        avg_eq = ((eq_t + eq_p) / 2.0) if (eq_t is not None and eq_p is not None) else eq_t
        avg_ta = ((ta_t + ta_p) / 2.0) if (ta_t is not None and ta_p is not None) else ta_t

        if avg_eq is not None and avg_eq > 0:
            res['roe'] = safe_div(np_ttm, avg_eq)
        else:
            res['roe'] = None
        res['roe_ttm'] = res['roe']

        if avg_ta is not None and avg_ta > 0:
            res['roa'] = safe_div(np_ttm, avg_ta)
            res['asset_turnover'] = safe_div(rev_ttm, avg_ta)
        else:
            res['roa'] = None
            res['asset_turnover'] = None
        res['roa_ttm'] = res['roa']

        res['gross_margin'] = safe_div(gp_t, rev_t)
        res['net_margin'] = safe_div(np_t, rev_t)

        # 6. Tăng trưởng cùng kỳ YoY
        if rev_p is not None and rev_p > 0:
            res['revenue_growth'] = safe_div(rev_t, rev_p) - 1.0 if safe_div(rev_t, rev_p) is not None else None
        else:
            res['revenue_growth'] = None

        # Tăng trưởng LNST YoY theo công thức đối xứng (hỗ trợ cả trường hợp cùng kỳ âm)
        if np_t is not None and np_p is not None and abs(np_p) > 0:
            res['profit_growth'] = safe_div(np_t - np_p, abs(np_p))
        else:
            res['profit_growth'] = None

        # 7. Đòn bẩy, Thanh khoản & Dòng tiền
        res['debt_to_equity'] = safe_div(tl_t, eq_t) if (eq_t is not None and eq_t > 0) else None
        res['current_ratio'] = safe_div(ca_t, cl_t)
        res['cfo_to_ni'] = safe_div(cfo_t, np_t) if (np_t is not None and np_t > 0) else None

        # 8. Piotroski F-Score (Thang điểm 0-9)
        f_signals = []
        # Tín hiệu 1: ROA dương
        f_signals.append(np_t > 0 if np_t is not None else None)
        # Tín hiệu 2: CFO dương
        f_signals.append(cfo_t > 0 if cfo_t is not None else None)
        # Tín hiệu 3: ROA cải thiện cùng kỳ
        roa_curr = safe_div(np_t, ta_p) if ta_p else None
        roa_prev = safe_div(np_p, ta_p) if ta_p else None
        f_signals.append((roa_curr > roa_prev) if (roa_curr is not None and roa_prev is not None) else None)
        # Tín hiệu 4: Accruals (CFO > Lợi nhuận)
        f_signals.append((safe_div(cfo_t, ta_p) > roa_curr) if (cfo_t is not None and ta_p and roa_curr is not None) else None)
        # Tín hiệu 5: Đòn bẩy dài hạn giảm
        ltd_t = (tl_t - cl_t) if (tl_t is not None and cl_t is not None) else None
        ltd_p = (tl_p - cl_p) if (tl_p is not None and cl_p is not None) else None
        if ltd_t is not None and ltd_p is not None and ta_t and ta_p:
            f_signals.append((ltd_t / ta_t) < (ltd_p / ta_p))
        else:
            f_signals.append(None)
        # Tín hiệu 6: Thanh khoản cải thiện
        cr_t = safe_div(ca_t, cl_t)
        cr_p = safe_div(ca_p, cl_p)
        f_signals.append((cr_t > cr_p) if (cr_t is not None and cr_p is not None) else None)
        # Tín hiệu 7: Không phát hành pha loãng cổ phiếu
        f_signals.append((shares <= shares_p) if (shares is not None and shares_p is not None) else None)
        # Tín hiệu 8: Biên lãi gộp cải thiện
        gm_t = safe_div(gp_t, rev_t)
        gm_p = safe_div(gp_p, rev_p)
        f_signals.append((gm_t > gm_p) if (gm_t is not None and gm_p is not None) else None)
        # Tín hiệu 9: Vòng quay tài sản cải thiện
        ato_t = safe_div(rev_t, avg_ta)
        ato_p = safe_div(rev_p, ta_p)
        f_signals.append((ato_t > ato_p) if (ato_t is not None and ato_p is not None) else None)

        valid_f = [s for s in f_signals if s is not None]
        res['f_score'] = float(sum(valid_f)) if len(valid_f) >= 6 else None

        # 9. Beneish M-Score (Mô hình 8 biến)
        m_score = None
        if has_yoy and rev_t and rev_p and ta_t and ta_p and rev_t > 0 and rev_p > 0 and ta_t > 0 and ta_p > 0:
            dsri = safe_div(safe_div(rec_t, rev_t), safe_div(rec_p, rev_p))
            gmi = safe_div(gm_p, gm_t)
            sgi = safe_div(rev_t, rev_p)
            lvgi = safe_div(safe_div(tl_t, ta_t), safe_div(tl_p, ta_p))
            tata = safe_div((np_t - (cfo_t or 0.0)), ta_t) if np_t is not None else None

            # 3 biến phụ: DEPI, SGAI, AQI (dùng giá trị mặc định chuẩn nếu thiếu số liệu chi tiết)
            depi = 1.0
            sgai = 1.0
            aqi = 1.0

            if all(v is not None for v in [dsri, gmi, sgi, lvgi, tata]):
                m_score = (-4.84 + 0.920 * dsri + 0.528 * gmi + 0.404 * aqi + 
                           0.892 * sgi + 0.115 * depi - 0.172 * sgai + 
                           4.679 * tata - 0.327 * lvgi)
        res['m_score'] = m_score

        # 10. Altman Z-Score & Z''-Score
        # Z-Score (1968): X1, X2, X3, X4 (Market), X5 (Asset turnover)
        z_score = None
        z_score_dp = None
        if ta_t and ta_t > 0:
            wc = (ca_t - cl_t) if (ca_t is not None and cl_t is not None) else None
            re = (eq_t - cap_t) if (eq_t is not None and cap_t is not None) else None
            x1 = safe_div(wc, ta_t)
            x2 = safe_div(re, ta_t)
            x3 = safe_div(ebit_t, ta_t)
            x5 = safe_div(rev_ttm or (rev_t * 4.0 if rev_t else None), ta_t)

            # Z''-Score (Double Prime cho Emerging Markets, không cần giá thị trường)
            if tl_t and tl_t > 0 and eq_t is not None and all(v is not None for v in [x1, x2, x3]):
                x4_book = safe_div(eq_t, tl_t)
                z_score_dp = 6.56 * x1 + 3.26 * x2 + 6.72 * x3 + 1.05 * x4_book

            # Z-Score gốc (cần Market Cap)
            mcap = res.get('market_cap')
            if mcap and tl_t and tl_t > 0 and all(v is not None for v in [x1, x2, x3, x5]):
                x4_mkt = safe_div(mcap, tl_t)
                z_score = 1.2 * x1 + 1.4 * x2 + 3.3 * x3 + 0.6 * x4_mkt + 1.0 * x5

        res['z_score'] = z_score
        res['z_score_dp'] = z_score_dp

        results.append(res)

    return results


def main():
    parser = argparse.ArgumentParser(description="Tính toán 19 Chỉ số Tài chính Quý (2016-2025)")
    parser.add_argument("--financials", type=str, default="data/crawl/financial/market_bctc_quarterly_gold_final.csv")
    parser.add_argument("--prices-dir", type=str, default="data/crawl/market")
    parser.add_argument("--out", type=str, default="data/clustering/financial/quarterly_indicators_2016_2025.parquet")
    parser.add_argument("--out-csv", type=str, default="")
    parser.add_argument("--limit", type=int, default=0, help="Giới hạn số mã để test nhanh (0 = tất cả)")
    args = parser.parse_args()

    print("=" * 80)
    print("BẮT ĐẦU TÍNH TOÁN 19 CHỈ SỐ TÀI CHÍNH QUÝ (ROLLING TTM & YOY)")
    print(f"File BCTC Chuẩn Vàng: {args.financials}")
    print(f"Thư mục Giá thị trường: {args.prices_dir}")
    print(f"File Parquet xuất:     {args.out}")
    print("=" * 80)

    t0 = time.time()
    df_fin = pd.read_csv(args.financials, low_memory=False)
    print(f"Đã đọc {len(df_fin):,} dòng BCTC cho {df_fin['symbol'].nunique():,} mã cổ phiếu.")

    symbols = df_fin['symbol'].unique()
    if args.limit > 0:
        symbols = symbols[:args.limit]
        print(f"-> CHẾ ĐỘ THỬ NGHIỆM: Chỉ tính cho {args.limit} mã đầu tiên.")

    all_results = []
    total_sym = len(symbols)

    try:
        from tqdm import tqdm
        sym_iterator = tqdm(symbols, desc="Tính 19 Chỉ số Tài chính", unit="mã", ncols=90)
    except ImportError:
        sym_iterator = symbols

    for i, sym in enumerate(sym_iterator, 1):
        sym_sub = df_fin[df_fin['symbol'] == sym]
        
        # Đọc dữ liệu giá của mã (ưu tiên Parquet tại prices-dir, sau đó CSV)
        price_df = None
        parquet_file = os.path.join(args.prices_dir, f"{sym}.parquet")
        csv_file = os.path.join(args.prices_dir, f"{sym}.csv")

        if os.path.exists(parquet_file) and os.path.getsize(parquet_file) > 100:
            try:
                price_df = pd.read_parquet(parquet_file)
                close_col = 'raw_close' if 'raw_close' in price_df.columns else 'close'
                price_df = price_df[['trade_date', close_col]].rename(columns={close_col: 'raw_close'}).dropna(subset=['raw_close'])
                price_df['trade_date'] = pd.to_datetime(price_df['trade_date'])
                price_df = price_df.sort_values('trade_date').reset_index(drop=True)
            except Exception:
                price_df = None
        elif os.path.exists(csv_file) and os.path.getsize(csv_file) > 100:
            try:
                price_df = pd.read_csv(csv_file, usecols=['trade_date', 'raw_close']).dropna(subset=['raw_close'])
                price_df['trade_date'] = pd.to_datetime(price_df['trade_date'])
                price_df = price_df.sort_values('trade_date').reset_index(drop=True)
            except Exception:
                price_df = None
        elif os.path.exists(fallback_csv) and os.path.getsize(fallback_csv) > 100:
            try:
                price_df = pd.read_csv(fallback_csv, usecols=['trade_date', 'raw_close']).dropna(subset=['raw_close'])
                price_df['trade_date'] = pd.to_datetime(price_df['trade_date'])
                price_df = price_df.sort_values('trade_date').reset_index(drop=True)
            except Exception:
                price_df = None

        sym_res = compute_symbol_indicators(sym_sub, price_df)
        all_results.extend(sym_res)

        if not hasattr(sym_iterator, 'update') and (i % 100 == 0 or i == total_sym):
            elapsed = time.time() - t0
            print(f"Đã xử lý [{i:4d}/{total_sym:4d}] mã cổ phiếu ({i/total_sym*100:.1f}%) - {elapsed:.1f}s")

    # Tạo DataFrame tổng hợp
    df_out = pd.DataFrame(all_results)
    
    # Sắp xếp các cột theo thứ tự chuẩn
    base_cols = ['symbol', 'year', 'quarter', 'fiscal_date', 'publication_date', 'publication_source',
                 'price', 'price_date', 'shares', 'market_cap']
    metric_cols = ['eps', 'eps_ttm', 'bvps', 'pe', 'pe_ttm', 'pb', 'roe', 'roe_ttm', 'roa', 'roa_ttm',
                   'gross_margin', 'net_margin', 'revenue_growth', 'profit_growth',
                   'debt_to_equity', 'current_ratio', 'asset_turnover', 'cfo_to_ni',
                   'f_score', 'm_score', 'z_score', 'z_score_dp']
    other_cols = [c for c in df_out.columns if c not in base_cols and c not in metric_cols]
    final_cols = base_cols + metric_cols + other_cols
    df_out = df_out[final_cols]

    # Lưu định dạng Parquet
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    df_out.to_parquet(args.out, index=False)
    print(f"\n-> ĐÃ XUẤT THÀNH CÔNG PARQUET: {args.out} ({os.path.getsize(args.out):,} bytes)")

    # Lưu bản sao CSV nếu yêu cầu
    if args.out_csv:
        df_out.to_csv(args.out_csv, index=False)
        print(f"-> ĐÃ XUẤT THÀNH CÔNG CSV:     {args.out_csv} ({os.path.getsize(args.out_csv):,} bytes)")

    t_total = time.time() - t0
    print("\n" + "=" * 80)
    print(f"HOÀN THÀNH TOÀN BỘ BƯỚC 5 TRONG {t_total:.2f} GIÂY")
    print(f"- Tổng số bản ghi chỉ số: {len(df_out):,} dòng")
    print(f"- Tỷ lệ bao phủ các chỉ số trọng tâm:")
    for m in ['shares', 'market_cap', 'eps', 'pe', 'pb', 'roe', 'roa', 'gross_margin', 'revenue_growth', 'f_score', 'z_score_dp']:
        non_null = df_out[m].notna().sum()
        pct = non_null / len(df_out) * 100
        print(f"  + {m:<15}: {non_null:6,d} / {len(df_out):,d} ({pct:5.1f}%)")
    print("=" * 80)


if __name__ == '__main__':
    main()
