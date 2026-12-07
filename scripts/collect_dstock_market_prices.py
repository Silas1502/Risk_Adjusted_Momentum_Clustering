"""Collect 100% daily market prices for 1,522 tickers and VNINDEX from DStock Finfo API (2015-2025)."""
from __future__ import annotations

import argparse
import csv
from datetime import date, timedelta
import json
import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional
import urllib.request
import urllib.error

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data/crawl/market"
PER_SEC_FILE = ROOT / "artifacts/reports/m1-market-foundation-v2/per_security.csv"
COMBINED_FILE = ROOT / "data/crawl/market/dstock_market_prices_2015_2025.parquet"

API_URL = "https://api-finfo.vndirect.com.vn/v4/stock_prices"
DEFAULT_START = "2015-01-01"
DEFAULT_END = date.today().isoformat()

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("dstock_market")


def fetch_symbol_prices(
    symbol: str,
    start_date: str = DEFAULT_START,
    end_date: str = DEFAULT_END,
    max_retries: int = 3,
    timeout: int = 15,
) -> Optional[pd.DataFrame]:
    """Fetch all daily price records for a symbol from DStock API."""
    query = f"sort=date&q=code:{symbol}~date:gte:{start_date}~date:lte:{end_date}&size=10000"
    url = f"{API_URL}?{query}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json",
    }

    for attempt in range(1, max_retries + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status != 200:
                    time.sleep(attempt * 1.5)
                    continue
                payload = json.loads(resp.read().decode("utf-8"))
                data = payload.get("data", [])
                if not data:
                    return pd.DataFrame()
                
                rows = []
                for item in data:
                    # DStock prices are in 1,000 VND; volume is in shares; value is in VND
                    close_raw = float(item.get("close") or 0) * 1000.0
                    open_raw = float(item.get("open") or 0) * 1000.0
                    high_raw = float(item.get("high") or 0) * 1000.0
                    low_raw = float(item.get("low") or 0) * 1000.0
                    
                    ad_close = float(item.get("adClose") or 0) * 1000.0
                    ad_open = float(item.get("adOpen") or 0) * 1000.0
                    ad_high = float(item.get("adHigh") or 0) * 1000.0
                    ad_low = float(item.get("adLow") or 0) * 1000.0
                    
                    nm_vol = float(item.get("nmVolume") or 0)
                    nm_val = float(item.get("nmValue") or 0)
                    pt_vol = float(item.get("ptVolume") or 0)
                    pt_val = float(item.get("ptValue") or 0)
                    
                    rows.append({
                        "ticker": symbol,
                        "trade_date": item.get("date"),
                        "floor": item.get("floor", ""),
                        "open": open_raw if open_raw > 0 else None,
                        "high": high_raw if high_raw > 0 else None,
                        "low": low_raw if low_raw > 0 else None,
                        "close": close_raw if close_raw > 0 else None,
                        "ad_open": ad_open if ad_open > 0 else None,
                        "ad_high": ad_high if ad_high > 0 else None,
                        "ad_low": ad_low if ad_low > 0 else None,
                        "adj_close": ad_close if ad_close > 0 else None,
                        "nm_volume": nm_vol,
                        "nm_value": nm_val,
                        "pt_volume": pt_vol,
                        "pt_value": pt_val,
                        "volume": nm_vol + pt_vol,
                        "traded_value": nm_val + pt_val,
                        "pct_change": float(item.get("pctChange") or 0.0),
                    })
                
                df = pd.DataFrame(rows)
                df = df.sort_values("trade_date").reset_index(drop=True)
                return df
        except Exception as e:
            if attempt == max_retries:
                logger.warning(f"Failed to fetch {symbol} after {max_retries} attempts: {e}")
                return None
            time.sleep(attempt * 1.5)
    return None


def process_symbol(symbol: str, force: bool = False, end_date: str = DEFAULT_END) -> Dict[str, Any]:
    """Process single symbol download (with incremental update) and cache to parquet."""
    out_file = RAW_DIR / f"{symbol}.parquet"
    df_existing: Optional[pd.DataFrame] = None
    fetch_start = DEFAULT_START

    if not force and out_file.exists() and out_file.stat().st_size > 1000:
        try:
            df_existing = pd.read_parquet(out_file)
            if not df_existing.empty and "trade_date" in df_existing.columns:
                max_date = str(df_existing["trade_date"].max())[:10]
                if max_date >= end_date:
                    return {"symbol": symbol, "status": "CACHED", "rows": len(df_existing)}
                fetch_start = (date.fromisoformat(max_date) + timedelta(days=1)).isoformat()
        except Exception:
            df_existing = None

    df_new = fetch_symbol_prices(symbol, start_date=fetch_start, end_date=end_date)
    if df_new is None:
        if df_existing is not None:
            return {"symbol": symbol, "status": "CACHED", "rows": len(df_existing)}
        return {"symbol": symbol, "status": "FAILED", "rows": 0}

    if df_existing is not None and not df_existing.empty:
        if df_new.empty:
            return {"symbol": symbol, "status": "CACHED", "rows": len(df_existing)}
        df = pd.concat([df_existing, df_new], ignore_index=True)
        df = df.drop_duplicates(subset=["trade_date"], keep="last").sort_values("trade_date").reset_index(drop=True)
        df.to_parquet(out_file, index=False)
        return {"symbol": symbol, "status": "UPDATED", "rows": len(df)}

    if df_new.empty:
        return {"symbol": symbol, "status": "EMPTY", "rows": 0}

    df_new.to_parquet(out_file, index=False)
    return {"symbol": symbol, "status": "FETCHED", "rows": len(df_new)}


def load_universe_symbols() -> List[str]:
    """Load canonical 1,522 tickers from per_security.csv."""
    symbols = []
    if PER_SEC_FILE.exists():
        with open(PER_SEC_FILE, "r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            for r in reader:
                sym = r.get("ticker", "").strip()
                if sym and sym not in symbols:
                    symbols.append(sym)
    return symbols


def main():
    parser = argparse.ArgumentParser(description="Collect DStock Daily Market Prices (2015-2025)")
    parser.add_argument("--workers", type=int, default=8, help="Number of concurrent workers (default: 8)")
    parser.add_argument("--force", action="store_true", help="Force re-download even if parquet exists")
    parser.add_argument("--symbols", type=str, default="", help="Comma-separated subset of symbols for testing")
    parser.add_argument("--end-date", type=str, default=DEFAULT_END, help="Upper date bound YYYY-MM-DD (default: today)")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    # 1. Target symbols: 1,522 tickers + VNINDEX
    if args.symbols:
        targets = [s.strip() for s in args.symbols.split(",") if s.strip()]
    else:
        targets = load_universe_symbols()
        if "VNINDEX" not in targets:
            targets.append("VNINDEX")

    logger.info(f"Targeting {len(targets)} symbols (start: {DEFAULT_START}, end: {args.end_date}, workers: {args.workers})")

    # 2. Multithreaded collection with progress reporting
    results = []
    completed = 0
    total = len(targets)
    
    try:
        from tqdm import tqdm
        pbar = tqdm(total=total, desc="Thu thập DStock Market", unit="mã", ncols=90)
    except ImportError:
        pbar = None

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        future_map = {executor.submit(process_symbol, sym, args.force, args.end_date): sym for sym in targets}
        for future in as_completed(future_map):
            sym = future_map[future]
            try:
                res = future.result()
                results.append(res)
            except Exception as e:
                results.append({"symbol": sym, "status": f"ERROR: {e}", "rows": 0})
            completed += 1
            if pbar:
                pbar.update(1)
            elif completed % 100 == 0 or completed == total:
                elapsed = time.time() - t0
                rate = completed / elapsed if elapsed > 0 else 0
                logger.info(f"Progress: {completed}/{total} ({completed/total*100:.1f}%) | {rate:.1f} symbols/sec")

    if pbar:
        pbar.close()

    # 3. Summary
    status_counts = {}
    total_rows = 0
    for r in results:
        status_counts[r["status"]] = status_counts.get(r["status"], 0) + 1
        total_rows += r.get("rows", 0)

    logger.info("=== COLLECTION SUMMARY ===")
    for st, cnt in sorted(status_counts.items()):
        logger.info(f"  {st}: {cnt} symbols")
    logger.info(f"Total rows collected: {total_rows:,} rows in {time.time() - t0:.2f}s")

    # 4. Build combined master parquet file
    logger.info("Building combined master parquet file...")
    dfs = []
    for f in sorted(RAW_DIR.glob("*.parquet")):
        if f.name == COMBINED_FILE.name:
            continue
        try:
            dfs.append(pd.read_parquet(f))
        except Exception as e:
            logger.warning(f"Error reading {f.name}: {e}")
            
    if dfs:
        master_df = pd.concat(dfs, ignore_index=True)
        master_df = master_df.sort_values(["ticker", "trade_date"]).reset_index(drop=True)
        COMBINED_FILE.parent.mkdir(parents=True, exist_ok=True)
        master_df.to_parquet(COMBINED_FILE, index=False)
        logger.info(f"Master file saved: {COMBINED_FILE} ({len(master_df):,} rows, {COMBINED_FILE.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
