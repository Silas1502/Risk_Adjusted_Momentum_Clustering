import requests
import pandas as pd
import numpy as np
import time

# 1. Đọc các quý đã đạt Chuẩn Vàng từ PDF trong dataset
df_gold = pd.read_csv('data/crawl/financial/hnx_bctc_quarterly_gold_final.csv')
gold_sample = df_gold[df_gold['status'] == 'VERIFIED_GOLD_QUARTER'].copy()

print("=" * 80)
print(f"KIỂM ĐỊNH ĐỐI SOÁT ĐỘC LẬP: DSTOCK (VNDIRECT) VS. SỐ LIỆU CHUẨN VÀNG TỪ PDF")
print("=" * 80)
print(f"Tổng số quý Chuẩn Vàng mang ra đối soát: {len(gold_sample)} quý")

# Map fiscalDate theo năm và quý
def get_fiscal_date(year, quarter):
    q_map = {'Q1': '03-31', 'Q2': '06-30', 'Q3': '09-30', 'Q4': '12-31'}
    return f"{year}-{q_map[quarter]}"

headers = {'User-Agent': 'Mozilla/5.0'}

# Lấy mẫu đại diện từ 6 công ty khác nhau qua các năm từ 2016 đến 2025
tested_records = []
symbols = ['CEO', 'IDC', 'PCE', 'PVS', 'TNG', 'VCS']

for sym in symbols:
    sub = gold_sample[gold_sample['symbol'] == sym].head(3) # lấy 3 quý mỗi mã
    for _, row in sub.iterrows():
        tested_records.append(row)

print(f"\nKiểm tra chi tiết mẫu {len(tested_records)} quý trên cả 6 mã CP:\n")

discrepancies = []
checked_count = 0

for row in tested_records:
    sym = row['symbol']
    yr = int(row['year'])
    q = row['quarter']
    fdate = get_fiscal_date(yr, q)
    
    url = f"https://api-finfo.vndirect.com.vn/v4/financial_statements?q=code:{sym}~reportType:QUARTER~fiscalDate:{fdate}&size=300"
    try:
        r = requests.get(url, headers=headers, timeout=10)
        if not r.ok:
            print(f"  [ERROR] {sym} {yr} {q} -> HTTP {r.status_code}")
            continue
        items = r.json().get('data', [])
        d = {int(float(it['itemCode'])): it['numericValue'] for it in items if it.get('itemCode') is not None}
        
        # Lấy ngày công bố (createdDate / modifiedDate)
        c_dates = [it.get('createdDate') for it in items if it.get('createdDate')]
        m_dates = [it.get('modifiedDate') for it in items if it.get('modifiedDate')]
        pub_date = c_dates[0] if c_dates else (m_dates[0] if m_dates else "KHÔNG CÓ")
        
        # Đối chiếu 8 chỉ tiêu cốt lõi
        # DStock mapping:
        # 14400 or 12700: Tổng tài sản / Nguồn vốn (270)
        # 13000: Nợ phải trả (300)
        # 14000: Vốn CSH (400)
        # 21001: Doanh thu thuần (10)
        # 22100: Giá vốn (11)
        # 23100: Lợi nhuận gộp (20)
        # 23800: LNTT (50)
        # 23003: LNST (60)
        
        ds_270 = d.get(14400) or d.get(12700)
        ds_300 = d.get(13000)
        ds_400 = d.get(14000)
        ds_10 = d.get(21001)
        ds_11 = d.get(22100)
        ds_20 = d.get(23100)
        ds_50 = d.get(23800)
        ds_60 = d.get(23003)
        
        pdf_270 = row.get('code_270')
        pdf_300 = row.get('code_300')
        pdf_400 = row.get('code_400')
        pdf_10 = row.get('code_10')
        pdf_11 = row.get('code_11')
        pdf_20 = row.get('code_20')
        pdf_50 = row.get('code_50')
        pdf_60 = row.get('code_60')
        
        # So sánh sai số tuyệt đối
        diffs = {}
        for name, ds_v, pdf_v in [
            ('Code 270 (TTS)', ds_270, pdf_270),
            ('Code 300 (Nợ)', ds_300, pdf_300),
            ('Code 400 (Vốn)', ds_400, pdf_400),
            ('Code 10 (DTT)', ds_10, pdf_10),
            ('Code 11 (Giá vốn)', ds_11, pdf_11),
            ('Code 20 (LNG)', ds_20, pdf_20),
            ('Code 50 (LNTT)', ds_50, pdf_50),
            ('Code 60 (LNST)', ds_60, pdf_60),
        ]:
            if pd.notna(pdf_v) and ds_v is not None:
                err = abs(float(ds_v) - float(pdf_v))
                diffs[name] = err
                
        all_exact = all(v == 0 for v in diffs.values())
        checked_count += 1
        
        status_icon = "KHỚP 100% (0 ĐỒNG)" if all_exact else "LỆCH SỐ"
        print(f"[{checked_count:02d}] {sym} {yr} {q} (Kỳ: {fdate}) -> Ngày tạo trên DStock: {pub_date}")
        print(f"     Trạng thái đối soát: {status_icon}")
        if not all_exact:
            for k, err in diffs.items():
                if err > 0:
                    print(f"        * {k}: Lệch {err:,.0f} đ")
        else:
            print(f"     Khớp tuyệt đối: DTT={ds_10:,.0f} | LNG={ds_20:,.0f} | TTS={ds_270:,.0f}")
            
    except Exception as e:
        print(f"  [LỖI] {sym} {yr} {q}: {e}")
    time.sleep(0.3)

print("\n" + "=" * 80)
print(f"KẾT THÚC ĐỐI SOÁT: {checked_count} quý đã được kiểm tra.")
print("=" * 80)
