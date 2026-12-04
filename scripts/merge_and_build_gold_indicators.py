#!/usr/bin/env python3
"""
scripts/merge_and_build_gold_indicators.py

Hợp nhất dữ liệu BCTC chuẩn số học từ DStock và Ngày công bố chính thức từ Sở (PIT),
xuất ra dataset Chuẩn Vàng BCTC Quý hoàn chỉnh cho mô hình phân cụm và tính 19 chỉ số.
"""

import argparse
import os
import pandas as pd
import numpy as np

def main():
    parser = argparse.ArgumentParser(description="Hợp nhất BCTC DStock và Ngày công bố Sở GDCK")
    parser.add_argument("--financials", type=str, default="data/crawl/financial/dstock_quarterly_financials.csv")
    parser.add_argument("--dates", type=str, default="data/crawl/financial/quarterly_disclosure_dates_3exchanges.csv")
    parser.add_argument("--out", type=str, default="data/crawl/financial/market_bctc_quarterly_gold_final.csv")
    args = parser.parse_args()

    print("=" * 80)
    print("BẮT ĐẦU HỢP NHẤT DỮ LIỆU TÀI CHÍNH DSTOCK VÀ NGÀY CÔNG BỐ SỞ GDCK")
    print(f"File tài chính: {args.financials}")
    print(f"File ngày CB:   {args.dates}")
    print(f"File xuất:      {args.out}")
    print("=" * 80)

    df_fin = pd.read_csv(args.financials)
    df_dates = pd.read_csv(args.dates)

    # Merge theo symbol, year, quarter
    merged = pd.merge(
        df_fin,
        df_dates[['symbol', 'year', 'quarter', 'publication_date', 'publication_source']],
        on=['symbol', 'year', 'quarter'],
        how='left'
    )

    # Đưa cột publication_date lên ngay sau quarter
    cols = list(merged.columns)
    for c in ['publication_source', 'publication_date']:
        cols.remove(c)
    insert_pos = cols.index('quarter') + 1
    cols.insert(insert_pos, 'publication_date')
    cols.insert(insert_pos + 1, 'publication_source')
    merged = merged[cols]

    # Kiểm định chất lượng
    print("\nTHỐNG KÊ KẾT QUẢ HỢP NHẤT:")
    print(f"- Tổng số quý: {len(merged)}")
    print(f"- Trạng thái kiểm toán BCTC:\n{merged['status'].value_counts()}")
    print(f"\n- Nguồn ngày công bố:\n{merged['publication_source'].value_counts()}")
    print(f"- Số quý có đầy đủ ngày công bố: {merged['publication_date'].notna().sum()} / {len(merged)}")

    # Lưu kết quả
    merged.to_csv(args.out, index=False, encoding='utf-8')
    print(f"\n-> ĐÃ XUẤT THÀNH CÔNG BỘ DỮ LIỆU CHUẨN VÀNG: {args.out}")
    print("=" * 80)

if __name__ == '__main__':
    main()
