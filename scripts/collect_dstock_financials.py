#!/usr/bin/env python3
"""
scripts/collect_dstock_financials.py

Thu thập dữ liệu Báo cáo Tài chính Quý chuẩn số học (Unrounded, Consolidated)
từ DStock (VNDirect Finfo API) cho TOÀN BỘ rổ cổ phiếu (HNX, HOSE, UPCoM hoặc cả 3 sàn).

Tính năng:
- Hỗ trợ chọn Universe: --universe hnx (299 mã), hose (400 mã), upcom (800 mã), all (1.499 mã 3 sàn).
- Tăng tốc Đa luồng (Multi-threading): --workers 6 (hoàn thành 299 mã chỉ trong ~1.5 phút).
- Tự động tiếp tục (Auto-Resume / Checkpoint): Không cào lại các mã đã có trong file CSV.
- Thẩm định 100% cân đối kế toán:
    + CĐKT (B01): Mã 270 == Mã 300 + Mã 400
    + KQKD (B02): Mã 10 - Mã 11 == Mã 20
"""

import argparse
import concurrent.futures
import json
import os
import sys
import time
import requests
import pandas as pd
import numpy as np

def fiscal_date_to_quarter(fdate_str):
    try:
        parts = fdate_str.split('-')
        year = int(parts[0])
        month = int(parts[1])
        if month in [1, 2, 3]:
            return year, 'Q1'
        elif month in [4, 5, 6]:
            return year, 'Q2'
        elif month in [7, 8, 9]:
            return year, 'Q3'
        else:
            return year, 'Q4'
    except Exception:
        return None, None

def fetch_symbol_financials(symbol, from_year=2015, to_year=2026):
    session = requests.Session()
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json',
    }
    all_items = []
    page = 1
    
    while True:
        url = f"https://api-finfo.vndirect.com.vn/v4/financial_statements?q=code:{symbol}~reportType:QUARTER&size=1000&page={page}"
        try:
            resp = session.get(url, headers=headers, timeout=20)
            if not resp.ok:
                break
            data = resp.json().get('data', [])
            if not data:
                break
            all_items.extend(data)
            page += 1
            time.sleep(0.08)
        except Exception:
            break
            
    if not all_items:
        return []
        
    grouped = {}
    for it in all_items:
        fdate = it.get('fiscalDate')
        if not fdate:
            continue
        if fdate not in grouped:
            grouped[fdate] = []
        grouped[fdate].append(it)
        
    records = []
    for fdate, items in sorted(grouped.items()):
        yr, q = fiscal_date_to_quarter(fdate)
        if yr is None or yr < from_year or yr > to_year:
            continue
            
        item_map = {}
        c_dates = []
        m_dates = []
        for it in items:
            c = it.get('itemCode')
            if c is not None:
                item_map[int(float(c))] = it.get('numericValue')
            if it.get('createdDate'):
                c_dates.append(it['createdDate'])
            if it.get('modifiedDate'):
                m_dates.append(it['modifiedDate'])
                
        c_100 = item_map.get(11000)
        c_110 = item_map.get(11100)
        c_131 = item_map.get(11310) or item_map.get(11300)
        c_140 = item_map.get(11400) or item_map.get(11410)
        c_270 = item_map.get(14400) or item_map.get(12700)
        c_300 = item_map.get(13000)
        c_310 = item_map.get(13100)
        c_400 = item_map.get(14000)
        c_411 = item_map.get(14110)
        
        c_10  = item_map.get(21001) or item_map.get(21000)
        c_11  = item_map.get(22100) or item_map.get(22000)
        c_20  = item_map.get(23100)
        c_50  = item_map.get(23800)
        c_60  = item_map.get(23003) or item_map.get(23000)
        c_70  = item_map.get(23001)
        c_cfo = item_map.get(31000) or item_map.get(31100)
        
        bs_diff = np.nan
        bs_balanced = False
        if pd.notna(c_270) and pd.notna(c_300) and pd.notna(c_400):
            bs_diff = float(c_270) - (float(c_300) + float(c_400))
            bs_balanced = (abs(bs_diff) < 1.0)
            
        is_diff = np.nan
        is_balanced = False
        if pd.notna(c_10) and pd.notna(c_11) and pd.notna(c_20):
            diff_raw = float(c_10) - float(c_11) - float(c_20)
            diff_abs = float(c_10) - abs(float(c_11)) - float(c_20)
            if abs(diff_raw) < 1.0:
                is_diff = diff_raw
                is_balanced = True
            elif abs(diff_abs) < 1.0:
                is_diff = diff_abs
                is_balanced = True
            else:
                is_diff = diff_raw
                is_balanced = False
                
        status = "VERIFIED_GOLD_QUARTER" if (bs_balanced and is_balanced) else "NEEDS_REVIEW"
        if not bs_balanced and is_balanced:
            status = "PARTIAL_IS_PASS"
        elif bs_balanced and not is_balanced:
            status = "PARTIAL_BS_PASS"
            
        records.append({
            'symbol': symbol,
            'year': yr,
            'quarter': q,
            'fiscal_date': fdate,
            'dstock_created_date': c_dates[0] if c_dates else None,
            'dstock_modified_date': m_dates[0] if m_dates else None,
            'code_100': c_100,
            'code_110': c_110,
            'code_131': c_131,
            'code_140': c_140,
            'code_270': c_270,
            'code_300': c_300,
            'code_310': c_310,
            'code_400': c_400,
            'code_411': c_411,
            'code_10': c_10,
            'code_11': c_11,
            'code_20': c_20,
            'code_50': c_50,
            'code_60': c_60,
            'code_70': c_70,
            'code_cfo': c_cfo,
            'bs_diff': bs_diff,
            'is_diff': is_diff,
            'bs_balanced': bs_balanced,
            'is_balanced': is_balanced,
            'status': status
        })
        
    return records

def load_universe_symbols(universe_type):
    plan_path = "data/crawl/financial/market_quarterly_acquisition_plan_2016_2025_v1/plan.json"
    if not os.path.exists(plan_path):
        raise FileNotFoundError(f"Không tìm thấy {plan_path}")
        
    with open(plan_path, 'r', encoding='utf-8') as f:
        plan = json.load(f)
        
    jobs = plan.get('jobs', {})
    u = universe_type.lower()
    
    if u == 'hnx':
        return sorted(set(x['symbol'] for x in jobs.get('HNX', [])))
    elif u == 'hose':
        return sorted(set(x['symbol'] for x in jobs.get('HOSE', [])))
    elif u == 'upcom':
        return sorted(set(x['symbol'] for x in jobs.get('UPCOM', [])))
    elif u in ['all', '3exchanges', 'market']:
        res = set()
        for k in ['HNX', 'HOSE', 'UPCOM']:
            res.update(x['symbol'] for x in jobs.get(k, []))
        return sorted(res)
    else:
        raise ValueError(f"Universe không hợp lệ: '{universe_type}'. Chọn trong ['hnx', 'hose', 'upcom', 'all']")

def main():
    parser = argparse.ArgumentParser(description="Thu thập BCTC Quý từ DStock (VNDirect Finfo)")
    parser.add_argument("--universe", type=str, default=None, choices=['hnx', 'hose', 'upcom', 'all'], help="Rổ cổ phiếu: hnx (299 mã), hose (400 mã), upcom (800 mã), all (1499 mã)")
    parser.add_argument("--symbols", type=str, default=None, help="Danh sách mã thủ công cách nhau bởi dấu phẩy")
    parser.add_argument("--from-year", type=int, default=2015, help="Năm bắt đầu (mặc định 2015 làm đệm lookback TTM & YoY)")
    parser.add_argument("--to-year", type=int, default=2025, help="Năm kết thúc (mặc định 2025)")
    parser.add_argument("--workers", type=int, default=6, help="Số luồng song song (mặc định 6)")
    parser.add_argument("--out", type=str, default="data/crawl/financial/dstock_quarterly_financials.csv", help="File CSV đầu ra")
    args = parser.parse_args()

    # Xác định danh sách symbols
    if args.universe:
        symbols = load_universe_symbols(args.universe)
        label = f"Universe: {args.universe.upper()} ({len(symbols)} mã)"
    elif args.symbols:
        symbols = [s.strip().upper() for s in args.symbols.split(",") if s.strip()]
        label = f"Tùy chọn ({len(symbols)} mã)"
    else:
        # Mặc định là toàn bộ rổ HNX (299 mã)
        symbols = load_universe_symbols('hnx')
        label = f"Mặc định HNX ({len(symbols)} mã)"

    print("=" * 80)
    print(f"BẮT ĐẦU THU THẬP BCTC DSTOCK ĐA LUỒNG")
    print(f"- Rổ thực thi:   {label}")
    print(f"- Giai đoạn:     {args.from_year} - {args.to_year}")
    print(f"- Số luồng chạy: {args.workers} workers")
    print(f"- Tệp kết quả:   {args.out}")
    print("=" * 80)

    # Đọc checkpoint nếu file đã tồn tại để Resume
    existing_records = []
    completed_symbols = set()
    if os.path.exists(args.out):
        try:
            df_old = pd.read_csv(args.out)
            if not df_old.empty and 'symbol' in df_old.columns:
                completed_symbols = set(df_old['symbol'].dropna().unique())
                existing_records = df_old.to_dict('records')
                print(f"-> Tìm thấy checkpoint: Đã có sẵn {len(completed_symbols)} mã ({len(existing_records)} dòng). Tự động tiếp tục...")
        except Exception:
            pass

    pending_symbols = [s for s in symbols if s not in completed_symbols]
    print(f"-> Còn lại {len(pending_symbols)} / {len(symbols)} mã cần thu thập.\n", flush=True)

    if not pending_symbols:
        print("[HOÀN TẤT] Toàn bộ mã đã có trong file dữ liệu!")
        sys.exit(0)

    start_time = time.time()
    new_records = []
    finished_count = len(completed_symbols)
    gold_count = sum(1 for r in existing_records if r.get('status') == 'VERIFIED_GOLD_QUARTER')

    def task_wrapper(sym):
        recs = fetch_symbol_financials(sym, from_year=args.from_year, to_year=args.to_year)
        return sym, recs

    # Chạy song song đa luồng
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(task_wrapper, sym): sym for sym in pending_symbols}
        for future in concurrent.futures.as_completed(futures):
            sym = futures[future]
            try:
                sym_ret, recs = future.result()
                new_records.extend(recs)
                finished_count += 1
                sym_gold = sum(1 for r in recs if r['status'] == 'VERIFIED_GOLD_QUARTER')
                gold_count += sym_gold
                
                print(f"[{finished_count:04d}/{len(symbols):04d}] {sym_ret:5} -> Thu được {len(recs):2} quý ({sym_gold:2} Chuẩn Vàng)", flush=True)
            except Exception as e:
                print(f"[{finished_count:04d}/{len(symbols):04d}] [LỖI] {sym}: {e}", flush=True)

            # Lưu checkpoint định kỳ mỗi 20 mã
            if finished_count % 20 == 0:
                combined = existing_records + new_records
                pd.DataFrame(combined).to_csv(args.out, index=False, encoding='utf-8')

    # Lưu kết quả cuối cùng
    all_final_records = existing_records + new_records
    df_final = pd.DataFrame(all_final_records)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    df_final.to_csv(args.out, index=False, encoding='utf-8')

    elapsed = time.time() - start_time
    print("\n" + "=" * 80)
    print("HOÀN TẤT THU THẬP BCTC DSTOCK:")
    print(f"- Thời gian chạy: {elapsed:.1f} giây")
    print(f"- Tổng số dòng quý: {len(df_final):,} dòng")
    print(f"- Số mã cổ phiếu: {df_final['symbol'].nunique():,} mã")
    print(f"\nPhân bố trạng thái kiểm toán:\n{df_final['status'].value_counts()}")
    print(f"\n-> Tệp xuất: {args.out}")
    print("=" * 80)

if __name__ == '__main__':
    main()
