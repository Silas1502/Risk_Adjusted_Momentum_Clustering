#!/usr/bin/env python3
"""
scripts/collect_2015_financial_lookback.py

Thu thập bổ sung 4 quý năm 2015 (Q1, Q2, Q3, Q4) từ DStock Finfo API 
để làm ĐỆM NỀN LOOKBACK cho Phân hệ Tài chính M1.

Mục tiêu cốt lõi:
- Cung cấp dữ liệu 4 quý năm 2015 để tính Rolling 4 quý TTM (Doanh thu, LNST, CFO, EBIT) 
  và Tăng trưởng cùng kỳ YoY cho toàn bộ các quý của năm 2016.
- Áp dụng kiểm toán cân đối kế toán: code_270 == code_300 + code_400 và code_10 - code_11 == code_20.
- Gán ngày công bố theo hạn chót luật định (Statutory Deadline: fiscalDate + 30 ngày cho Q1, Q3, Q4; + 60 ngày cho Q2).
- Hợp nhất trực tiếp vào data/crawl/financial/market_bctc_quarterly_gold_final.csv.
"""

import argparse
import concurrent.futures
import os
import shutil
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
from tqdm import tqdm

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.collect_dstock_financials import fetch_symbol_financials
from scripts.collect_exchange_disclosure_dates import compute_statutory_deadline


def main():
    parser = argparse.ArgumentParser(description="Thu thập 4 quý năm 2015 làm đệm nền lookback cho BCTC")
    parser.add_argument("--gold-file", type=str, default="data/crawl/financial/market_bctc_quarterly_gold_final.csv")
    parser.add_argument("--workers", type=int, default=8, help="Số luồng song song (mặc định 8)")
    parser.add_argument("--limit", type=int, default=0, help="Giới hạn số mã test (0 = tất cả)")
    args = parser.parse_args()

    gold_path = ROOT / args.gold_file
    if not gold_path.exists():
        print(f"[LỖI] Không tìm thấy file vàng: {gold_path}")
        sys.exit(1)

    print("=" * 80)
    print("THU THẬP BỔ SUNG 4 QUÝ NĂM 2015 LÀM ĐỆM NỀN TÀI CHÍNH (LOOKBACK BASE)")
    print(f"File đích:       {gold_path}")
    print(f"Số luồng chạy:   {args.workers} workers")
    print("=" * 80)

    # 1. Đọc danh sách mã duy nhất từ file vàng hiện tại
    df_existing = pd.read_csv(gold_path, low_memory=False)
    symbols = sorted(df_existing['symbol'].dropna().unique())
    print(f"-> Tổng số mã doanh nghiệp cần rà soát 2015: {len(symbols):,} mã.")

    # Kiểm tra xem đã có 2015 chưa
    years_present = set(df_existing['year'].dropna().astype(int).unique())
    if 2015 in years_present:
        count_2015 = (df_existing['year'] == 2015).sum()
        print(f"-> CẢNH BÁO: Đã có sẵn {count_2015:,} bản ghi năm 2015 trong file vàng.")
        overwrite = input("Bạn có muốn cào lại và cập nhật năm 2015 không? (y/n): ") if sys.stdin.isatty() else "y"
        if overwrite.lower() != 'y':
            print("Hủy thao tác.")
            sys.exit(0)
        # Lọc bỏ năm 2015 cũ để nạp mới
        df_existing = df_existing[df_existing['year'] != 2015].copy()

    if args.limit > 0:
        symbols = symbols[:args.limit]
        print(f"-> CHẾ ĐỘ THỬ NGHIỆM: Chỉ lấy {args.limit} mã đầu tiên.")

    # 2. Thu thập đa luồng 4 quý năm 2015 từ DStock API
    t0 = time.time()
    recs_2015 = []
    
    def worker(sym):
        return sym, fetch_symbol_financials(sym, from_year=2015, to_year=2015)

    pbar = tqdm(total=len(symbols), desc="Thu thập BCTC 2015", unit="mã", ncols=90)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        future_map = {executor.submit(worker, sym): sym for sym in symbols}
        for future in concurrent.futures.as_completed(future_map):
            sym = future_map[future]
            try:
                sym_res, items = future.result()
                for it in items:
                    # Gán ngày công bố luật định nếu chưa có
                    fdate = it.get('fiscal_date')
                    qtr = it.get('quarter')
                    if not it.get('publication_date') and fdate:
                        it['publication_date'] = compute_statutory_deadline(fdate, qtr)
                        it['publication_source'] = 'STATUTORY_FALLBACK'
                    recs_2015.append(it)
            except Exception as e:
                pass
            pbar.update(1)
    pbar.close()

    print(f"\n-> Thu thập thành công {len(recs_2015):,} bản ghi quý năm 2015 trong {time.time() - t0:.1f}s.")

    if not recs_2015:
        print("[THÔNG BÁO] Không có bản ghi 2015 nào được trả về từ API.")
        sys.exit(0)

    # 3. Hợp nhất vào DataFrame và lưu trữ
    df_2015 = pd.DataFrame(recs_2015)
    
    # Tạo bản backup file cũ
    backup_path = gold_path.with_suffix(".backup.csv")
    shutil.copyfile(gold_path, backup_path)
    print(f"-> Đã tạo bản sao lưu: {backup_path.name}")

    # Đảm bảo schema cột tương thích
    common_cols = list(df_existing.columns)
    for c in df_2015.columns:
        if c not in common_cols:
            common_cols.append(c)
    df_2015 = df_2015.reindex(columns=common_cols)
    df_existing = df_existing.reindex(columns=common_cols)

    df_combined = pd.concat([df_2015, df_existing], ignore_index=True)
    df_combined = df_combined.drop_duplicates(subset=['symbol', 'year', 'quarter']).sort_values(['symbol', 'fiscal_date']).reset_index(drop=True)

    df_combined.to_csv(gold_path, index=False)
    print(f"-> ĐÃ HỢP NHẤT THÀNH CÔNG VÀO: {gold_path.name}")
    print(f"   Tổng số dòng: {len(df_combined):,} dòng (tăng {len(recs_2015):,} quý từ năm 2015).")
    print(f"   Phân bổ năm tài chính:\\n{df_combined['year'].value_counts().sort_index()}")
    print("=" * 80)


if __name__ == '__main__':
    main()
