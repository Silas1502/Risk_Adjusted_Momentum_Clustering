#!/usr/bin/env python3
"""
scripts/collect_exchange_disclosure_dates.py

Module THỐNG NHẤT: Thu thập, Cào trực tuyến và Chuẩn hóa Ngày công bố BCTC 
từ Cổng thông tin của 3 Sở Giao dịch Chứng khoán (HOSE, HNX, UPCoM).

Nguyên tắc Point-in-Time (PIT) 3 Cấp:
1. CẤP 1 (Tốc độ RAM cực nhanh): Nạp ~29.500 mốc công bố chính thức đã lưu trữ 
   từ Cổng thông tin 3 Sở trên ổ D và kho lưu trữ repo.
2. CẤP 2 (Cào trực tiếp qua Internet - Khi có cờ --live-crawl):
   Với các quý còn thiếu (ví dụ UPCoM 2023–2025 hoặc mã HOSE chưa có trong log cũ), 
   tự động gửi request lên Cổng thông tin của Sở:
     - Sở HOSE: https://api.hsx.vn
     - Sở HNX & UPCoM: https://www.hnx.vn / https://owa.hnx.vn
   Lưu checkpoint liên tục vào data/crawl/financial/live_crawled_exchange_dates.jsonl.
3. CẤP 3 (Hạn chót luật định động - Fallback):
   Đối với các quý lịch sử xa (trước 2017 khi Sở chưa vận hành hệ thống lưu trữ điện tử)
   hoặc mã UPCoM siêu nhỏ không phải nộp BCTC quý lên web:
     - Quý 1, Quý 3, Quý 4: fiscalDate + 30 ngày
     - Quý 2 (Bán niên soát xét): fiscalDate + 60 ngày
   (Theo Thông tư 155/2015/TT-BTC & Thông tư 96/2020/TT-BTC).

Tự động hợp nhất vào bộ dữ liệu Chuẩn Vàng hoàn chỉnh khi hoàn tất.
"""

import argparse
import concurrent.futures
import glob
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.request
import urllib.parse
from datetime import datetime, timedelta, timezone
import pandas as pd

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

# ==============================================================================
# 1. CÁC HÀM TIỆN ÍCH XỬ LÝ CHUỖI & NGÀY THÁNG
# ==============================================================================

def fold(text):
    if not text:
        return ""
    text = unicodedata.normalize('NFKD', str(text).lower()).replace('đ', 'd')
    return ''.join(c for c in text if not unicodedata.combining(c))

def add_days_to_date(date_str, days):
    try:
        dt = datetime.strptime(str(date_str).strip(), "%Y-%m-%d")
        new_dt = dt + timedelta(days=days)
        return new_dt.strftime("%Y-%m-%d")
    except Exception:
        return None

def compute_statutory_deadline(fiscal_date_str, quarter_str):
    if not fiscal_date_str or pd.isna(fiscal_date_str):
        return None
    days = 60 if str(quarter_str).upper() == 'Q2' else 30
    return add_days_to_date(str(fiscal_date_str), days)

def parse_display_date_to_iso(dt_str):
    if not dt_str or pd.isna(dt_str):
        return None
    dt_str = str(dt_str).strip()
    if re.match(r'^\d{4}-\d{2}-\d{2}$', dt_str):
        return dt_str
    if '/' in dt_str:
        date_part = dt_str.split()[0]
        parts = date_part.split('/')
        if len(parts) == 3:
            d, m, y = parts
            return f"{y}-{m.zfill(2)}-{d.zfill(2)}"
    m = re.match(r'^(\d{4})(\d{2})(\d{2})', dt_str)
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    return None

def parse_quarter_from_title(title, default_year=None):
    t = fold(title)
    if re.search(r'\b(giai trinh|bien dong|cv giai trinh|cv cbtt)\b', t):
        return None, None
    if not re.search(r'\b(bctc|bao cao tai chinh)\b', t):
        return None, None
    
    m_yr = re.search(r'\b(20\d{2})\b', t)
    yr = int(m_yr.group(1)) if m_yr else default_year
    
    q = None
    if re.search(r'\b(quy\s*1|quy\s*i\b|q1\b|qi\b)', t):
        q = 'Q1'
    elif re.search(r'\b(quy\s*2|quy\s*ii\b|q2\b|qii\b|ban\s*nien|6\s*thang|giua\s*nien)', t):
        q = 'Q2'
    elif re.search(r'\b(quy\s*3|quy\s*iii\b|q3\b|qiii\b)', t):
        q = 'Q3'
    elif re.search(r'\b(quy\s*4|quy\s*iv\b|q4\b|qiv\b)', t):
        q = 'Q4'
    return q, yr

def load_exchange_symbol_map():
    mapping = {}
    plan_path = "data/crawl/financial/market_quarterly_acquisition_plan_2016_2025_v1/plan.json"
    if os.path.exists(plan_path):
        try:
            with open(plan_path, 'r', encoding='utf-8') as f:
                plan = json.load(f)
            jobs = plan.get('jobs', {})
            for sym_item in jobs.get('HOSE', []):
                mapping[sym_item['symbol'].upper()] = 'HOSE'
            for sym_item in jobs.get('HNX', []):
                mapping[sym_item['symbol'].upper()] = 'HNX'
            for sym_item in jobs.get('UPCOM', []):
                mapping[sym_item['symbol'].upper()] = 'UPCOM'
        except Exception:
            pass
    return mapping

# ==============================================================================
# 2. CẤP 1: NẠP KHO LƯU TRỮ WEB SỞ TỪ Ổ D VÀ REPO (TỐC ĐỘ RAM CỰC NHANH)
# ==============================================================================

def load_exchange_archives_index(hnx_path, hose_glob, upcom_glob, live_ckpt_path=None):
    """
    Nạp toàn bộ cơ sở dữ liệu bài đăng Cổng thông tin 3 Sở đã có trên máy.
    """
    index = {}
    stats = {'HNX': 0, 'HOSE': 0, 'UPCOM': 0, 'LIVE_CKPT': 0}

    # 1. Nạp HNX Archive
    if hnx_path and os.path.exists(hnx_path):
        print(f"-> [1/4] Đang nạp cơ sở dữ liệu bài đăng Sở HNX từ {hnx_path}...", flush=True)
        with open(hnx_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    d = json.loads(line)
                    sym, yr, q_num = d.get('symbol'), d.get('year'), d.get('quarter')
                    if not (sym and yr and q_num):
                        continue
                    key = (str(sym).upper(), int(yr), f"Q{q_num}")
                    
                    best_date = None
                    for art in d.get('articles', []):
                        disp = art.get('hnx_displayed_at') or art.get('displayed_at')
                        scope = art.get('scope_hint')
                        if disp:
                            if scope == 'CONSOLIDATED_HINT':
                                best_date = disp
                                break
                            elif best_date is None:
                                best_date = disp
                    if best_date:
                        index[key] = (best_date, 'HNX')
                        stats['HNX'] += 1
                except Exception:
                    continue
        print(f"   [HNX] Đã nạp {stats['HNX']:,} mốc ngày công bố từ HNX.", flush=True)

    # 2. Nạp UPCoM Archive trên ổ D
    upcom_files = glob.glob(upcom_glob) if upcom_glob else []
    if upcom_files:
        print(f"-> [2/4] Đang nạp cơ sở dữ liệu bài đăng Sở UPCoM từ ổ D ({len(upcom_files)} file)...", flush=True)
        for p in upcom_files:
            try:
                with open(p, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        d = json.loads(line)
                        sym, yr, q_num = d.get('symbol'), d.get('year'), d.get('quarter')
                        if not (sym and yr and q_num):
                            continue
                        key = (str(sym).upper(), int(yr), f"Q{q_num}")
                        
                        best_date = None
                        for art in d.get('articles', []):
                            disp = art.get('hnx_displayed_at') or art.get('displayed_at')
                            scope = art.get('scope_hint')
                            if disp:
                                if scope == 'CONSOLIDATED_HINT':
                                    best_date = disp
                                    break
                                elif best_date is None:
                                    best_date = disp
                        if best_date and key not in index:
                            index[key] = (best_date, 'UPCOM')
                            stats['UPCOM'] += 1
            except Exception:
                continue
        print(f"   [UPCoM] Đã nạp {stats['UPCOM']:,} mốc ngày công bố từ UPCoM.", flush=True)

    # 3. Nạp HOSE Archive trên ổ D
    hose_files = glob.glob(hose_glob) if hose_glob else []
    if hose_files:
        print(f"-> [3/4] Đang nạp cơ sở dữ liệu bài đăng Sở HOSE từ ổ D ({len(hose_files)} file)...", flush=True)
        for p in hose_files:
            try:
                with open(p, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if not line:
                            continue
                        d = json.loads(line)
                        sym, yr, q_num = d.get('symbol'), d.get('year'), d.get('quarter')
                        if not (sym and yr and q_num):
                            continue
                        key = (str(sym).upper(), int(yr), f"Q{q_num}")
                        
                        best_date = None
                        docs = d.get('archive_documents', [])
                        for doc in docs:
                            fname = doc.get('file_name', '')
                            scope = doc.get('scope_hint')
                            m = re.match(r'^(\d{4})(\d{2})(\d{2})', fname)
                            if m:
                                iso_dt = f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
                                if scope == 'CONSOLIDATED_HINT':
                                    best_date = iso_dt
                                    break
                                elif best_date is None:
                                    best_date = iso_dt
                        if best_date and key not in index:
                            index[key] = (best_date, 'HOSE')
                            stats['HOSE'] += 1
            except Exception:
                continue
        print(f"   [HOSE] Đã nạp {stats['HOSE']:,} mốc ngày công bố từ HOSE.", flush=True)

    # 4. Nạp checkpoint cào trực tuyến (nếu có từ trước)
    if live_ckpt_path and os.path.exists(live_ckpt_path):
        print(f"-> [4/4] Đang nạp mốc cào trực tuyến trước đó từ {live_ckpt_path}...", flush=True)
        with open(live_ckpt_path, 'r', encoding='utf-8') as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    d = json.loads(line)
                    k = (d['symbol'].upper(), int(d['year']), d['quarter'])
                    dt_val = d.get('publication_date') or d.get('raw_date')
                    ex_val = d.get('exchange', 'Live')
                    if dt_val:
                        index[k] = (dt_val, f"{ex_val} Live")
                        stats['LIVE_CKPT'] += 1
                except Exception:
                    continue
        print(f"   [Checkpoint Live] Đã nạp thêm {stats['LIVE_CKPT']:,} mốc đã cào trực tiếp.", flush=True)

    print(f"-> [TỔNG KHO LƯU TRỮ SỞ] Đã có {len(index):,} mốc ngày công bố chính thức!", flush=True)
    return index

# ==============================================================================
# 3. CẤP 2: ĐỘNG CƠ CÀO TRỰC TIẾP QUA INTERNET (LIVE WEB QUERY)
# ==============================================================================

HOSE_SEC_ID_CACHE = {}

def get_hose_security_id(symbol):
    sym = symbol.upper()
    if sym in HOSE_SEC_ID_CACHE:
        return HOSE_SEC_ID_CACHE[sym]
    url = f"https://api.hsx.vn/l/api/v1/1/securities/stock?code={sym}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            items = data.get("data", {}).get("list", [])
            if items:
                sec_id = items[0].get("id")
                HOSE_SEC_ID_CACHE[sym] = sec_id
                return sec_id
    except Exception:
        pass
    return None

def query_hose_live(symbol, year, quarter_str):
    sec_id = get_hose_security_id(symbol)
    if not sec_id:
        return None
    q_num = quarter_str.replace("Q", "")
    url = f"https://api.hsx.vn/m/api/v1/1/mediafiles/5/{sec_id}?type=1&quarter={q_num}&year={year}&pageIndex=1&pageSize=30"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            files = data.get("data", {}).get("list", [])
            if not files:
                return None
            best_match = None
            for f in files:
                fname = f.get("fileName", "")
                pdate = f.get("publishDate")
                m = re.match(r"^(\d{4})(\d{2})(\d{2})", fname)
                iso_dt = f"{m.group(1)}-{m.group(2)}-{m.group(3)}" if m else None
                if not iso_dt and pdate:
                    try:
                        iso_dt = datetime.fromtimestamp(pdate, tz=timezone.utc).strftime("%Y-%m-%d")
                    except Exception:
                        pass
                if not iso_dt:
                    continue
                is_consolidated = 'hop nhat' in fold(fname) or 'consolidated' in fold(fname)
                item = {
                    'symbol': symbol,
                    'year': year,
                    'quarter': quarter_str,
                    'publication_date': iso_dt,
                    'publication_timestamp_raw': f"{iso_dt} (Sở HOSE Live)",
                    'title': fname,
                    'exchange': 'HOSE'
                }
                if is_consolidated:
                    return item
                elif best_match is None:
                    best_match = item
            return best_match
    except Exception:
        return None

def query_hnx_upcom_live(symbol, year, market_code="UC"):
    url = "https://www.hnx.vn/ModuleIssuer/List/BaoCaoDinhKy"
    form_params = {
        "pMarketCode": market_code,
        "pNumPage": 1,
        "pAction": 1,
        "pNhomTin": "'FIN_REPORT'",
        "pTieuDeTin": "",
        "pStockCode": symbol,
        "pFromDate": f"01/01/{year}",
        "pToDate": f"30/06/{year + 1}",
        "pOrderBy": "",
        "pNumRecord": 50
    }
    encoded_data = urllib.parse.urlencode(form_params).encode("utf-8")
    req = urllib.request.Request(
        url, data=encoded_data,
        headers={
            "User-Agent": USER_AGENT,
            "X-Requested-With": "XMLHttpRequest",
            "Referer": f"https://www.hnx.vn/vi-vn/cophieu-etfs/chi-tiet-chung-khoan-{market_code.lower()}-{symbol}.html"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            html_content = resp.read().decode("utf-8-sig", errors="ignore")
            rows = re.findall(r"<tr\b[^>]*>(.*?)</tr>", html_content, re.DOTALL)
            results_by_q = {}
            for r in rows:
                dates = re.findall(r"(\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2})", r)
                links = re.findall(r"<a\b[^>]*>(.*?)</a>", r, re.DOTALL)
                if not (dates and links):
                    continue
                disp_date = dates[0]
                iso_dt = parse_display_date_to_iso(disp_date)
                title = html.unescape(re.sub(r"<[^>]+>", "", links[0]).strip())
                q_found, yr_found = parse_quarter_from_title(title, default_year=year)
                if not (q_found and yr_found):
                    continue
                is_consolidated = 'hop nhat' in fold(title)
                ex_label = 'HNX' if market_code == 'NY' else 'UPCOM'
                key = (q_found, yr_found)
                item = {
                    'symbol': symbol,
                    'year': yr_found,
                    'quarter': q_found,
                    'publication_date': iso_dt,
                    'publication_timestamp_raw': f"{disp_date} (Sở {ex_label} Live)",
                    'title': title,
                    'exchange': ex_label
                }
                if key not in results_by_q or is_consolidated:
                    results_by_q[key] = item
            return results_by_q
    except Exception:
        return {}

def run_live_crawl(missing_tasks, ex_map, ckpt_path, workers=4):
    """
    Thực thi cào trực tiếp qua internet cho các quý còn thiếu.
    """
    if not missing_tasks:
        return {}

    print(f"\n" + "=" * 80)
    print(f"KÍCH HOẠT CÀO TRỰC TUYẾN TỪ CỔNG THÔNG TIN 3 SỞ (LIVE WEB SCRAPER)")
    print(f"- Số nhiệm vụ cần cào: {len(missing_tasks):,} năm tài chính ({sum(len(t[2]) for t in missing_tasks):,} quý)")
    print(f"- Số luồng chạy:       {workers} workers")
    print(f"- File checkpoint:     {ckpt_path}")
    print("=" * 80, flush=True)

    new_results = {}
    f_ckpt = open(ckpt_path, 'a', encoding='utf-8')
    completed_count = 0
    found_count = 0

    def task_worker(task_item):
        sym, yr, qs = task_item
        exchange = ex_map.get(sym, 'UPCOM')
        found_records = []

        if exchange == 'HOSE':
            for q in qs:
                res = query_hose_live(sym, yr, q)
                if res:
                    found_records.append(res)
                time.sleep(0.08)
            # Nếu HOSE không có, tự động quét UPCoM / HNX
            if not found_records:
                for mcode in ['UC', 'NY']:
                    res_dict = query_hnx_upcom_live(sym, yr, market_code=mcode)
                    for q in qs:
                        if (q, yr) in res_dict and not any(r['quarter'] == q for r in found_records):
                            found_records.append(res_dict[(q, yr)])
                    if found_records:
                        break
                    time.sleep(0.1)
        else:
            for mcode in ['UC', 'NY']:
                res_dict = query_hnx_upcom_live(sym, yr, market_code=mcode)
                for q in qs:
                    if (q, yr) in res_dict and not any(r['quarter'] == q for r in found_records):
                        found_records.append(res_dict[(q, yr)])
                if found_records:
                    break
                time.sleep(0.1)
            # Nếu HNX/UPCoM không có, quét thử HOSE
            if not found_records:
                for q in qs:
                    res = query_hose_live(sym, yr, q)
                    if res:
                        found_records.append(res)
                    time.sleep(0.08)

        return sym, yr, found_records

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        futures = {executor.submit(task_worker, t): t for t in missing_tasks}
        for future in concurrent.futures.as_completed(futures):
            t = futures[future]
            try:
                sym_ret, yr_ret, recs = future.result()
                completed_count += 1
                for r in recs:
                    f_ckpt.write(json.dumps(r, ensure_ascii=False) + "\n")
                    f_ckpt.flush()
                    k = (r['symbol'], r['year'], r['quarter'])
                    new_results[k] = (r['publication_date'], f"Sở {r['exchange']} Live")
                    found_count += 1
                
                status_str = f"Tìm thấy {len(recs)}/{len(t[2])} quý" if recs else "Không lưu trên web Sở"
                if recs or completed_count % 50 == 0 or completed_count == len(missing_tasks):
                    print(f"[{completed_count:04d}/{len(missing_tasks):04d}] {sym_ret:5} ({yr_ret}) -> {status_str} (Tổng mốc mới: {found_count})", flush=True)
            except Exception as e:
                print(f"[{completed_count:04d}/{len(missing_tasks):04d}] [LỖI] {t[0]} ({t[1]}): {e}", flush=True)

    f_ckpt.close()
    print(f"\n-> Hoàn tất cào trực tuyến! Thu thập thêm được {found_count:,} mốc chính thức từ Sở.", flush=True)
    return new_results

# ==============================================================================
# 4. HỢP NHẤT VÀ TÍNH TOÁN TOÀN DIỆN POINT-IN-TIME CHO 3 SÀN
# ==============================================================================

def build_disclosure_dates_table(df_financials, archive_index):
    total_rows = len(df_financials)
    print(f"\n-> Đang khớp nối ngày công bố Point-in-Time cho {total_rows:,} dòng...", flush=True)
    
    rows = []
    start_time = time.time()
    
    for idx, row in df_financials.iterrows():
        sym = str(row['symbol']).upper()
        yr = int(row['year'])
        q = str(row['quarter'])
        fdate = str(row.get('fiscal_date', ''))
        
        key = (sym, yr, q)
        pub_source = None
        pub_date_raw = None
        pub_date_iso = None
        
        # 1. Tra trong Mốc công bố chính thức từ Cổng thông tin của Sở (HNX, HOSE, UPCoM)
        if key in archive_index:
            raw_val, exchange_name = archive_index[key]
            pub_date_iso = parse_display_date_to_iso(raw_val)
            pub_date_raw = f"{raw_val} ({exchange_name})"
            pub_source = "EXCHANGE_OFFICIAL_TIMESTAMP"
            
        # 2. Fallback động theo luật định Thông tư 155/2015 & Thông tư 96/2020
        else:
            pub_date_iso = compute_statutory_deadline(fdate, q)
            pub_date_raw = f"{pub_date_iso} (Hạn luật định TT155/96)"
            pub_source = "STATUTORY_DEADLINE_FALLBACK"

        rows.append({
            'symbol': sym,
            'year': yr,
            'quarter': q,
            'fiscal_date': fdate,
            'publication_date': pub_date_iso,
            'publication_timestamp_raw': pub_date_raw,
            'publication_source': pub_source
        })

    elapsed = time.time() - start_time
    print(f"-> Khớp nối hoàn tất trong {elapsed:.2f} giây!", flush=True)
    return pd.DataFrame(rows)

# ==============================================================================
# 5. HÀM MAIN ĐIỀU HÀNH
# ==============================================================================

def main():
    parser = argparse.ArgumentParser(description="Thu thập & Cào trực tiếp Ngày công bố BCTC 3 Sàn (Point-in-Time)")
    parser.add_argument("--input-financials", type=str, default="data/crawl/financial/dstock_quarterly_financials.csv", help="File CSV dữ liệu BCTC DStock")
    parser.add_argument("--hnx-archive", type=str, default="data/crawl/financial/hnx_quarterly_acquisition_2016_2025_v1/results.jsonl", help="File archive HNX")
    parser.add_argument("--hose-archive", type=str, default="D:/DELTA_BCTC_2016_2025/data/crawl/financial/market_quarterly_collection_2016_2025_v1/hose/exports/*/results.jsonl", help="Pattern kết quả HOSE trên ổ D")
    parser.add_argument("--upcom-archive", type=str, default="D:/DELTA_BCTC_2016_2025/data/crawl/financial/market_quarterly_collection_2016_2025_v1/upcom/exports/*/results.jsonl", help="Pattern kết quả UPCoM trên ổ D")
    parser.add_argument("--checkpoint-live", type=str, default="data/crawl/financial/live_crawled_exchange_dates.jsonl", help="File lưu mốc cào trực tiếp qua mạng")
    parser.add_argument("--out", type=str, default="data/crawl/financial/quarterly_disclosure_dates_3exchanges.csv", help="File CSV ngày công bố đầu ra")
    parser.add_argument("--gold-out", type=str, default="data/crawl/financial/market_bctc_quarterly_gold_final.csv", help="File CSV Chuẩn Vàng hợp nhất")
    
    # Tùy chọn cào trực tuyến (Live Web)
    parser.add_argument("--web-only", action="store_true", help="Thu thap 100%% tu Web So: Hoan toan khong doc kho luu tru tu o C va o D")
    parser.add_argument("--fresh", action="store_true", help="Xóa checkpoint cũ để cào mới hoàn toàn từ đầu qua web")
    parser.add_argument("--live-crawl", action="store_true", help="Kích hoạt động cơ cào trực tuyến các quý còn thiếu từ Cổng thông tin của Sở")
    parser.add_argument("--workers", type=int, default=6, help="Số luồng cào song song (mặc định 6)")
    parser.add_argument("--symbols", type=str, default=None, help="Lọc riêng mã cụ thể nếu cào trực tuyến")
    parser.add_argument("--universe", type=str, default=None, choices=['hose', 'hnx', 'upcom', 'all'], help="Lọc riêng rổ thị trường nếu cào trực tuyến")
    parser.add_argument("--from-year", type=int, default=2016, help="Năm bắt đầu cào trực tuyến")
    parser.add_argument("--to-year", type=int, default=2025, help="Năm kết thúc cào trực tuyến")
    args = parser.parse_args()

    if args.web_only:
        args.live_crawl = True

    if args.fresh and os.path.exists(args.checkpoint_live):
        os.remove(args.checkpoint_live)
        print(f"-> Đã xóa checkpoint cũ {args.checkpoint_live} để bắt đầu cào mới từ đầu.\n")

    crawl_mode_str = "THU THẬP 100% TRỰC TIẾP TỪ WEB SỞ (Bỏ qua ổ C & D)" if args.web_only else ("BẬT (Live Web Crawl bổ sung)" if args.live_crawl else "TẮT (Chỉ nạp kho lưu trữ ổ D + Hạn luật định)")

    print("=" * 80)
    print("MODULE THỐNG NHẤT: XÂY DỰNG NGÀY CÔNG BỐ BCTC 3 SÀN (POINT-IN-TIME)")
    print(f"- File BCTC đầu vào: {args.input_financials}")
    print(f"- File xuất ngày CB: {args.out}")
    print(f"- File Chuẩn Vàng:   {args.gold_out}")
    print(f"- Chế độ cào mạng:   {crawl_mode_str}")
    print(f"- Số luồng cào web:  {args.workers} workers")
    print("=" * 80)

    if not os.path.exists(args.input_financials):
        print(f"[LỖI] Không tìm thấy file {args.input_financials}.")
        sys.exit(1)

    df_fin = pd.read_csv(args.input_financials)
    ex_map = load_exchange_symbol_map()

    # BƯỚC 1: Nạp kho lưu trữ hoặc chỉ nạp Checkpoint web nếu --web-only
    if args.web_only:
        print("-> [CHẾ ĐỘ WEB-ONLY] BỎ QUA HOÀN TOÀN Ổ C VÀ Ổ D. TOÀN BỘ NGÀY SẼ ĐƯỢC THU THẬP TỪ WEB SỞ!")
        archive_index = {}
        if os.path.exists(args.checkpoint_live):
            print(f"-> Đang nạp checkpoint web đã cào từ {args.checkpoint_live}...", flush=True)
            with open(args.checkpoint_live, 'r', encoding='utf-8') as f:
                for line in f:
                    if not line.strip():
                        continue
                    try:
                        d = json.loads(line)
                        k = (d['symbol'].upper(), int(d['year']), d['quarter'])
                        dt_val = d.get('publication_date') or d.get('raw_date')
                        archive_index[k] = (dt_val, f"Sở {d.get('exchange', 'Live')}")
                    except Exception:
                        continue
            print(f"   [Checkpoint] Đã có {len(archive_index):,} mốc đã cào từ web trước đó.", flush=True)
    else:
        archive_index = load_exchange_archives_index(
            args.hnx_archive, args.hose_archive, args.upcom_archive, args.checkpoint_live
        )

    # BƯỚC 2: Cào trực tuyến bổ sung nếu bật cờ --live-crawl
    if args.live_crawl:
        # Lọc danh sách các quý còn thiếu
        missing_tasks = []
        df_fin_scope = df_fin.copy()

        if args.symbols:
            chosen_syms = set(s.strip().upper() for s in args.symbols.split(',') if s.strip())
            df_fin_scope = df_fin_scope[df_fin_scope['symbol'].isin(chosen_syms)]
        elif args.universe:
            u = args.universe.lower()
            if u != 'all':
                df_fin_scope = df_fin_scope[df_fin_scope['symbol'].apply(lambda s: ex_map.get(s, '').lower() == u)]

        df_fin_scope = df_fin_scope[(df_fin_scope['year'] >= args.from_year) & (df_fin_scope['year'] <= args.to_year)]

        grouped = df_fin_scope.groupby(['symbol', 'year'])
        for (sym, yr), group in grouped:
            quarters = group['quarter'].tolist()
            needed_qs = [q for q in quarters if (str(sym).upper(), int(yr), q) not in archive_index]
            if needed_qs:
                missing_tasks.append((str(sym).upper(), int(yr), needed_qs))

        if missing_tasks:
            new_live_dates = run_live_crawl(missing_tasks, ex_map, args.checkpoint_live, workers=args.workers)
            archive_index.update(new_live_dates)
        else:
            print("\n-> Toàn bộ các quý yêu cầu đã có mốc ngày công bố từ Cổng thông tin của Sở!")

    # BƯỚC 3: Khớp nối toàn diện Point-in-Time
    df_dates = build_disclosure_dates_table(df_fin, archive_index)

    # Lưu file ngày công bố
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    df_dates.to_csv(args.out, index=False, encoding='utf-8')

    # BƯỚC 4: Tự động hợp nhất sang bộ dữ liệu Chuẩn Vàng
    if args.gold_out:
        print(f"\n-> Đang tự động cập nhật bộ dữ liệu Chuẩn Vàng sang {args.gold_out}...", flush=True)
        df_gold = pd.merge(
            df_fin,
            df_dates[['symbol', 'year', 'quarter', 'publication_date', 'publication_source', 'publication_timestamp_raw']],
            on=['symbol', 'year', 'quarter'],
            how='left'
        )
        os.makedirs(os.path.dirname(args.gold_out), exist_ok=True)
        df_gold.to_csv(args.gold_out, index=False, encoding='utf-8')
        print(f"   [XONG] Tệp Chuẩn Vàng đã được cập nhật thành công với {len(df_gold):,} dòng!")

    print("\n" + "=" * 80)
    print("KẾT QUẢ TỔNG HỢP NGÀY CÔNG BỐ 3 SÀN:")
    print(f"- Tổng số quý đã khớp: {len(df_dates):,} dòng")
    print(df_dates['publication_source'].value_counts())
    print("\nVí dụ mẫu 10 dòng đầu tiên:")
    print(df_dates[['symbol', 'year', 'quarter', 'fiscal_date', 'publication_date', 'publication_source', 'publication_timestamp_raw']].head(10))
    print(f"\n-> ĐÃ LƯU THÀNH CÔNG: {args.out}")
    print("=" * 80)

if __name__ == '__main__':
    main()
