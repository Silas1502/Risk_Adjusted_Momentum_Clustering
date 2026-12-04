"""Checkpointed acquisition of public HNX quarterly filing candidates."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import errno
from html import unescape
import json
from math import ceil, isfinite
from pathlib import Path
import re
from shutil import disk_usage
from threading import Event, Lock
import time
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urlencode, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener
import ssl
from uuid import uuid4

from ..io import digest, encoded, now, read_json, write_json, write_rows, atomic_write

VERSION = "hnx-quarterly-acquisition-v1"
HOST = "https://www.hnx.vn"
LIST = HOST + "/ModuleIssuer/List/BaoCaoDinhKy"
DETAIL = HOST + "/ModuleArticles/ArticlesCPEtfs/PopupTinCongBoDetail"
REFERER = HOST + "/vi-vn/cophieu-etfs/chi-tiet-chung-khoan-ny-PVS.html?_des_tab=1"
RETRY = (5, 15, 30)
PAGE_SIZE = 50
SYMBOL = re.compile(r"[A-Z0-9]{1,10}")
ARTICLE = re.compile(r"XemChiTietDetailArticlesByID\(\s*(\d+)\s*,\s*([01])\s*\)")
STAMP = re.compile(r"\b\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2}(?::\d{2})?\b")
QUARTER = re.compile(r"\bq(?:uy)?\s*(iv|iii|ii|i|[1-4])\s*(?:nam\s*|nam tai chinh\s*)?(20\d{2})\b")
QUARTER_NUMBERS = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "1": 1, "2": 2, "3": 3, "4": 4}
ACCESS = re.compile(
    rb"verify (?:that )?you are human|captcha challenge|cf-chl-|enable javascript and cookies to continue|"
    rb"please (?:sign|log) in to (?:continue|view|download)", re.I,
)
UNCHANGED = {"PDF_CANDIDATES_ACQUIRED", "NO_ARTICLE_IN_WINDOW", "NO_PDF_LINK", "NO_ARCHIVE_RECORD_IN_PERIOD",
             "REVIEW_REQUIRED"}
LAYOUT_FAULTS = {"LISTING_LAYOUT_UNRECOGNIZED", "LISTING_PAGE_MISMATCH", "LISTING_PAGE_LIMIT",
                 "DETAIL_LAYOUT_UNRECOGNIZED"}
REVIEW_FLAGS = {"usable_from_date": None, "model_input_allowed": False, "research_ready": False}


def inside(root, path, area=None):
    target = (root / path).resolve()
    boundary = (root / area).resolve() if area else root
    if not target.is_relative_to(boundary) or target == boundary:
        raise ValueError(f"Path outside acquisition workspace: {path}")
    return target


def fold(text):
    text = unicodedata.normalize("NFKD", unescape(text).lower().replace("đ", "d"))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", "".join(
        c for c in text if not unicodedata.combining(c)
    )).split())


def text_of(markup):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", markup)).split())


def parse_listing(html):
    count = re.search(r"""id\s*=\s*['"]d_total_rec['"][^>]*>(.*?)</div>""", html, re.I | re.S)
    marker = fold(text_of(count[1])) if count else ""
    if marker == "khong tim thay du lieu":
        return 0, []
    total = re.fullmatch(r"tong so (\d+(?: \d{3})*) ban ghi", marker)
    if total is None:
        raise ValueError("HNX listing count not recognized")
    rows = []
    for match in re.finditer(r"<tr\b[^>]*>(.*?)</tr>", html, re.I | re.S):
        content = match[1]
        for link in re.finditer(r"<a\b([^>]*)>(.*?)</a>", content, re.I | re.S):
            article = ARTICLE.search(unescape(link[1]))
            if article:
                date = STAMP.search(text_of(content))
                rows.append({
                    "article_id": int(article[1]), "title": text_of(link[2]),
                    "attachment_flag": int(article[2]),
                    "hnx_displayed_at": date[0] if date else None,
                })
    return int(total[1].replace(" ", "")), rows


def article_quarter(title, year):
    title = fold(title)
    if title.startswith(("giai trinh ", "van ban giai trinh ")):
        return None
    if not re.search(r"\b(?:bao cao tai chinh|bctc)\b", title):
        return None
    match = QUARTER.search(title)
    return QUARTER_NUMBERS[match[1]] if match and int(match[2]) == year else None


def scope_hint(text):
    text = fold(text)
    separate = re.search(r"\b(cong ty me|rieng|separate)\b", text)
    consolidated = re.search(r"\b(hop nhat|hopnhat|consolidated|hn)\b", text)
    if separate and consolidated:
        return "MIXED_HINT"
    if separate:
        return "SEPARATE_HINT"
    if consolidated:
        return "CONSOLIDATED_HINT"
    if re.search(r"\b(tong hop|toan cong ty)\b", text):
        return "COMBINED_OR_COMPANY_WIDE_HINT"
    return "UNVERIFIED"


def public_url(url):
    try:
        uri = urlsplit(url)
        return (uri.scheme == "https" and uri.hostname in {"www.hnx.vn", "hnx.vn", "owa.hnx.vn"}
                and uri.username is None and uri.password is None and uri.port in (None, 443)
                and not uri.fragment and not re.search(r"login|dang[-_]?nhap|sign[-_]?in", unquote(uri.path), re.I))
    except ValueError:
        return False


def attachment_links(html):
    urls = []
    for link in re.finditer(r"<a\b([^>]*)>", html, re.I):
        attrs = link[1]
        if not re.search(r"\bdownload(?:\s*=|\s|$)", attrs, re.I):
            continue
        href = re.search(r"""\bhref\s*=\s*(['"])(.*?)\1""", attrs, re.I)
        if href:
            urls.append(unescape(href[2]))
    return list(dict.fromkeys(urls))


def statement_pdfs(links):
    """Keep all likely filings and fall back to unclassified PDFs, such as PVS Q4."""
    reports, fallback, office = [], [], []
    for link in links:
        if not public_url(link) or not urlsplit(link).path.lower().endswith(".pdf"):
            continue
        title = fold(unquote(urlsplit(link).path.rsplit("/", 1)[-1]))
        if re.search(r"\b(giai trinh|giaitrinh\w*|bien dong|explanation|gtbd)\b", title):
            continue
        if re.search(r"\b(cv|cbtt|cvcongbo\w*|dinh ky|gui rieng)\b", title):
            office.append(link)
        elif re.search(r"\b(bctc\w*|bao cao tai chinh|baocaotaichinh\w*|financial statements|fs)\b", title):
            reports.append(link)
        else:
            fallback.append(link)
    return reports + fallback if reports or fallback else office


def load_settings(root, config):
    settings = read_json(inside(root, config))
    start, end, first = (settings[key] for key in ("start_year", "end_year", "first_year"))
    if not all(type(year) is int for year in (start, end, first)) or not 2016 <= start <= first <= end <= 2025:
        raise ValueError("Expected 2016 <= start_year <= first_year <= end_year <= 2025")
    for name in ("workers", "timeout_seconds", "max_html_bytes", "max_pdf_bytes", "max_pages_per_listing"):
        if type(settings.get(name)) is not int or settings[name] < 1:
            raise ValueError(f"Expected positive integer in {name}")
    interval = settings.get("request_interval_seconds")
    if type(interval) not in (float, int) or not isfinite(interval) or interval < 0:
        raise ValueError("Expected nonnegative request_interval_seconds")
    return settings


def make_plan(root, settings, output):
    if (output / "plan.json").exists():
        return load_plan(settings, output)
    if output.exists() and any(output.iterdir()):
        raise ValueError(f"Choose an unused output directory: {output}")
    start, end = settings["start_year"], settings["end_year"]
    market = inside(root, settings["market_csv_dir"], "data")
    files = sorted(market.glob("*.csv"))
    if not files:
        raise ValueError(f"No market CSV files in {market}")
    items = defaultdict(set)
    counts = Counter()
    for file in files:
        with file.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if not {"ticker", "exchange", "trade_date"}.issubset(reader.fieldnames or []):
                raise ValueError(f"Missing market identity columns in {file}")
            for row in reader:
                if row["exchange"] != "HNX":
                    continue
                ticker, date = row["ticker"], row["trade_date"]
                year = int(date[:4])
                if start <= year <= end:
                    month = int(date[5:7])
                    if not SYMBOL.fullmatch(ticker) or not 1 <= month <= 12:
                        raise ValueError(f"Invalid HNX observation in {file}")
                    items[year, ticker].add((month - 1) // 3 + 1)
                    counts[ticker] += 1
    supplement = settings.get("supplement_csv")
    if supplement:
        with inside(root, supplement).open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                ticker, year, quarter = row["ticker"].strip(), int(row["year"]), int(row["quarter"])
                if not SYMBOL.fullmatch(ticker) or not start <= year <= end or quarter not in range(1, 5):
                    raise ValueError(f"Invalid supplemental symbol-quarter: {row}")
                items[year, ticker].add(quarter)
    if not items:
        raise ValueError("No historical HNX candidates for the configured years")
    first = settings["first_year"]
    tasks = [
        {"year": year, "symbol": ticker, "quarters": sorted(items[year, ticker])}
        for year, ticker in sorted(items, key=lambda key: (key[0] != first, *key))
    ]
    plan = {
        "version": VERSION, "created_at": now(), "settings": settings,
        "candidate_basis": "HNX_OBSERVED_MARKET_QUARTERS_PLUS_OPTIONAL_SUPPLEMENT",
        "market_files_scanned": len(files), "observed_hnx_symbols": len(counts),
        "supplement_sha256": digest(inside(root, supplement).read_bytes()) if supplement else None,
        "tasks": tasks,
    }
    write_json(output / "plan.json", plan)
    return plan


def load_plan(settings, output):
    plan = read_json(output / "plan.json")
    if plan["version"] != VERSION or plan["settings"] != settings:
        raise ValueError("Saved plan and config differ. Use the original config or a new output directory.")
    validate_tasks(plan["tasks"], settings["start_year"], settings["end_year"])
    return plan


def validate_tasks(tasks, start_year, end_year):
    seen = set()
    for task in tasks:
        year, symbol, quarters = task["year"], task["symbol"], task["quarters"]
        if (type(year) is not int or not start_year <= year <= end_year
                or not isinstance(symbol, str) or not SYMBOL.fullmatch(symbol) or (year, symbol) in seen
                or not quarters or quarters != sorted(set(quarters)) or
                any(type(q) is not int or q not in range(1, 5) for q in quarters)):
            raise ValueError(f"Invalid saved task: {task}")
        seen.add((year, symbol))


class AccessBoundary(OSError):
    pass


class StopRequested(Exception):
    pass


class OfficialRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not public_url(newurl):
            raise AccessBoundary(f"Redirect outside the public HNX routes: {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def retry_delay(value, minimum):
    if not value:
        return minimum
    try:
        requested = float(value) if value.isdecimal() else (
            parsedate_to_datetime(value) - datetime.now(timezone.utc)
        ).total_seconds()
    except (ValueError, TypeError, OverflowError):
        return minimum
    return max(minimum, requested)


def seed_index(root, settings):
    seeds = {}
    conflicts = set()
    for folder in settings.get("seed_receipt_dirs", []):
        directory = inside(root, folder, "data")
        for path in sorted(directory.glob("*.json")):
            meta = read_json(path)
            url, raw = meta.get("url", ""), meta.get("raw_path", "")
            if meta.get("http_status") != 200 or not raw.lower().endswith(".pdf") or not public_url(url):
                continue
            candidate = {
                "url": url, "sha256": meta["sha256"], "bytes": meta["bytes"],
                "body": inside(root, path.parent.parent / raw, "data").relative_to(root).as_posix(),
                "seed_receipt": path.relative_to(root).as_posix(), "status": "ACQUIRED",
            }
            if url in seeds and seeds[url]["sha256"] != candidate["sha256"]:
                conflicts.add(url)
            seeds[url] = candidate
    return {url: item for url, item in seeds.items() if url not in conflicts}


def checked_body(root, receipt):
    raw = inside(root, receipt["body"], "data").read_bytes()
    if len(raw) != receipt["bytes"] or digest(raw) != receipt["sha256"]:
        raise ValueError(f"Body checksum mismatch: {receipt['body']}")
    return raw


def default_ssl_context():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    return ctx


class Acquisition:
    market_code = "NY"
    referer = REFERER
    allowed_url = staticmethod(public_url)
    retry_intervals = None
    reuse_output = None
    boundary_outputs = ()

    def __init__(self, root, output, settings, stop=None, opener=None):
        self.root, self.output, self.settings = root, output, settings
        self.stop = stop if stop is not None else Event()
        self.opener = opener if opener is not None else build_opener(
            OfficialRedirect(), HTTPSHandler(context=default_ssl_context())
        )
        self.lock = Lock()
        self.blocked_hosts = {p.stem for p in (output / "access_boundaries").glob("*.json")}
        self.next_request = 0
        self.seeds = seed_index(root, settings)

    def pace(self, host):
        with self.lock:
            if host in self.blocked_hosts or any(
                (output / "access_boundaries" / f"{host}.json").is_file() for output in self.boundary_outputs
            ):
                raise AccessBoundary(f"Public route suspended for {host}")
            if self.stop.wait(max(0, self.next_request - time.monotonic())):
                raise StopRequested
            minimum_free = self.settings.get("minimum_free_bytes", 0)
            if minimum_free and disk_usage(self.output).free < minimum_free:
                raise OSError(errno.ENOSPC, f"Free disk space is below {minimum_free:,} bytes. Checkpoint retained.", str(self.output))
            self.next_request = time.monotonic() + self.settings["request_interval_seconds"]

    def cached_request(self, folder, url, params, kind):
        for path in sorted(folder.glob("*.json"), reverse=True):
            saved = read_json(path)
            if (saved["url"], saved["params"], saved["kind"]) != (url, params, kind):
                raise ValueError(f"Request key mismatch: {path}")
            if saved["status"] == "ACQUIRED":
                if inside(self.root, saved["receipt"], "data") != path:
                    raise ValueError(f"Receipt location differs: {path}")
                body_path = inside(self.root, saved["body"], "data")
                if not body_path.is_file():
                    if kind == "pdf":
                        return saved, None
                    continue
                return saved, checked_body(self.root, saved)
        return None

    def request(self, folder, url, params=None, kind="html"):
        if not self.allowed_url(url):
            raise ValueError(f"Invalid public source URL: {url}")
        key = digest(encoded([url, params, kind]))[:24]
        current = folder / key
        cached = self.cached_request(current, url, params, kind)
        if cached:
            return cached
        if self.reuse_output is not None:
            original = self.reuse_output / current.relative_to(self.output)
            cached = self.cached_request(original, url, params, kind)
            if cached:
                saved, body = cached
                path = current / "smoke.json"
                receipt = {**saved, "method": "REUSE", "recorded_at": now(),
                           "seed_receipt": saved["receipt"], "receipt": path.relative_to(self.root).as_posix()}
                write_json(path, receipt)
                return receipt, body
        if kind == "pdf" and url in self.seeds:
            receipt = {
                **self.seeds[url], "params": params, "kind": kind, "method": "REUSE",
                "recorded_at": now(), "receipt": (current / "seed.json").relative_to(self.root).as_posix(),
            }
            body = checked_body(self.root, receipt)
            if not body.startswith(b"%PDF-"):
                raise ValueError(f"Seed is not PDF: {receipt['body']}")
            write_json(self.root / receipt["receipt"], receipt)
            return receipt, body
        intervals = RETRY if self.retry_intervals is None else self.retry_intervals
        for attempt in range(1, len(intervals) + 2):
            receipt, data, delay = self.fetch_once(current, url, params, kind, attempt)
            if receipt["status"] == "ACQUIRED":
                return receipt, data
            if delay is None or attempt > len(intervals):
                return receipt, None
            if self.stop.wait(retry_delay(delay, intervals[attempt - 1])):
                raise StopRequested
        raise AssertionError("Retry loop exhausted")

    def fetch_once(self, folder, url, params, kind, attempt):
        host = urlsplit(url).hostname
        stem = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%f") + "-" + uuid4().hex[:8]
        record = {
            "url": url, "params": params, "kind": kind, "method": "POST" if params else "GET",
            "fetched_at": now(), "attempt": attempt,
            "receipt": (folder / f"{stem}.json").relative_to(self.root).as_posix(),
        }
        data, defer = None, None
        limit = self.settings["max_pdf_bytes" if kind == "pdf" else "max_html_bytes"]
        try:
            self.pace(host)
            headers = {"X-Requested-With": "XMLHttpRequest", "Referer": self.referer} if params else {}
            uri = urlsplit(url)
            transport_url = urlunsplit((uri.scheme, uri.netloc, quote(uri.path, safe="/%:@"),
                                        quote(uri.query, safe="=&%+/:@?"), ""))
            request = Request(transport_url, data=urlencode(params).encode() if params else None, headers=headers)
            with self.opener.open(request, timeout=self.settings["timeout_seconds"]) as response:
                record.update(final_url=response.geturl(), http_status=response.status,
                              content_type=response.headers.get("Content-Type"))
                data = response.read(limit + 1)
            if not self.allowed_url(record["final_url"]) or (not data.startswith(b"%PDF-") and ACCESS.search(data[:65536])):
                raise AccessBoundary("The source returned an access-control page")
            if len(data) > limit:
                record["status"] = "SIZE_LIMIT"
                record["truncated"] = True
            elif kind == "pdf" and not data.startswith(b"%PDF-"):
                record["status"] = "UNEXPECTED_CONTENT"
            elif kind == "html" and not data.removeprefix(b"\xef\xbb\xbf").lstrip().startswith(b"<"):
                record["status"] = "UNEXPECTED_CONTENT"
            elif kind == "json" and not data.removeprefix(b"\xef\xbb\xbf").lstrip().startswith(b"{"):
                record["status"] = "UNEXPECTED_CONTENT"
            else:
                record["status"] = "ACQUIRED"
        except HTTPError as error:
            with error:
                data = error.read(min(limit, 65536) + 1)
            record.update(http_status=error.code, final_url=error.geturl(), error=str(error),
                          status="HTTP_ERROR", truncated=len(data) > min(limit, 65536))
            blocked = ACCESS.search(data) or re.fullmatch(rb"\s*error code: 10(?:10|20)\s*", data, re.I)
            if blocked or error.code in {401, 407, 451}:
                record["status"] = "ACCESS_BLOCKED"
            elif error.code in {403, 429} or error.code >= 500:
                defer = error.headers.get("Retry-After", "")
        except AccessBoundary as error:
            record.update(status="ACCESS_BLOCKED", error=str(error))
        except (URLError, TimeoutError, ConnectionError) as error:
            record.update(status="TRANSPORT_ERROR", error=str(error))
            defer = ""
        if record["status"] == "ACCESS_BLOCKED":
            with self.lock:
                if host not in self.blocked_hosts:
                    write_json(self.output / "access_boundaries" / f"{host}.json",
                               {"host": host, "receipt": record["receipt"], "status": "ACCESS_BLOCKED"})
                    self.blocked_hosts.add(host)
        if data is not None:
            suffix = kind if record["status"] == "ACQUIRED" and kind != "json" else "response"
            target = folder / f"{stem}.{suffix}"
            atomic_write(target, data)
            record.update(body=target.relative_to(self.root).as_posix(), bytes=len(data), sha256=digest(data))
        write_json(self.root / record["receipt"], record)
        return record, data, defer

    def listing(self, folder, symbol, year):
        rows, receipts, total = [], [], None
        for page in range(1, self.settings["max_pages_per_listing"] + 1):
            params = {
                "pMarketCode": self.market_code, "pNumPage": page, "pAction": 1, "pNhomTin": "'FIN_REPORT'",
                "pTieuDeTin": "", "pStockCode": symbol, "pFromDate": f"01/01/{year}",
                "pToDate": f"30/06/{year + 1}", "pOrderBy": "", "pNumRecord": PAGE_SIZE,
            }
            receipt, body = self.request(folder, LIST, params)
            receipts.append(receipt["receipt"])
            if body is None:
                return rows, receipts, receipt["status"]
            try:
                found, batch = parse_listing(body.decode("utf-8-sig"))
            except (UnicodeError, ValueError):
                return rows, receipts, "LISTING_LAYOUT_UNRECOGNIZED"
            if total is None:
                total = found
            if (found != total or len(batch) != min(PAGE_SIZE, max(0, total - len(rows)))
                    or len({row["article_id"] for row in rows + batch}) != len(rows) + len(batch)):
                return rows, receipts, "LISTING_PAGE_MISMATCH"
            rows.extend(batch)
            if page >= ceil(total / PAGE_SIZE):
                return rows, receipts, None
        return rows, receipts, "LISTING_PAGE_LIMIT"

    def article(self, folder, row):
        report = {**row, "scope_hint": scope_hint(row["title"]), "documents": []}
        receipt, body = self.request(
            folder, DETAIL, {"pArticlesID": row["article_id"], "pFileAttach": row["attachment_flag"]}
        )
        report["detail_receipt"] = receipt["receipt"]
        if body is None:
            report["failure"] = receipt["status"]
            return report
        links = attachment_links(body.decode("utf-8-sig", errors="replace"))
        report["attachment_urls"] = links
        for url in statement_pdfs(links):
            item, _ = self.request(folder, url, kind="pdf")
            report["documents"].append({
                "url": url, "receipt": item["receipt"], "status": item["status"],
                "scope_hint": scope_hint(unquote(urlsplit(url).path)),
                "body": item.get("body"), "sha256": item.get("sha256"),
            })
        detail = body.decode("utf-8", errors="replace")
        if row["attachment_flag"] and not links and "file dinh kem" not in fold(detail):
            report["failure"] = "DETAIL_LAYOUT_UNRECOGNIZED"
        return report


def outcome_path(output, task):
    return output / "jobs" / str(task["year"]) / task["symbol"] / "latest.json"


def collect_job(client, task):
    latest = outcome_path(client.output, task)
    year, symbol = task["year"], task["symbol"]
    rows, listings, error = client.listing(latest.parent / "requests", symbol, year)
    quarters = defaultdict(list)
    for row in rows:
        quarter = article_quarter(row["title"], year)
        if quarter in task["quarters"]:
            quarters[quarter].append(client.article(latest.parent / "requests", row))
    results = []
    for quarter in task["quarters"]:
        articles = quarters[quarter]
        documents = [d for report in articles for d in report["documents"]]
        acquired = sum(item["status"] == "ACQUIRED" for item in documents)
        faults = [error] if error else []
        faults += [report["failure"] for report in articles if report.get("failure")]
        faults += [doc["status"] for doc in documents if doc["status"] != "ACQUIRED"]
        if "ACCESS_BLOCKED" in faults:
            status = "ACCESS_BLOCKED"
        elif faults:
            status = "REVIEW_REQUIRED" if all(fault in LAYOUT_FAULTS for fault in faults) else "DEFERRED"
        elif acquired:
            status = "PDF_CANDIDATES_ACQUIRED"
        else:
            status = "NO_PDF_LINK" if articles else "NO_ARTICLE_IN_WINDOW"
        results.append({
            "symbol": symbol, "year": year, "quarter": quarter, "status": status,
            "articles": articles, "pdf_candidates_count": acquired,
            "issues": sorted(set(faults)), "eps_status": "NOT_REVIEWED", **REVIEW_FLAGS,
        })
    save_outcome(latest, task, listings, results)
    return results


def save_outcome(latest, task, listings, results):
    completed = {"task": task, "finished_at": now(), "listing_receipts": listings, "results": results}
    write_json(latest.parent / "outcomes" / f"{uuid4().hex}.json", completed)
    write_json(latest, completed)


def pending_jobs(plan, output, year=None, *, retry_review=False):
    terminal = UNCHANGED - {"REVIEW_REQUIRED"} if retry_review else UNCHANGED
    for task in plan["tasks"]:
        if year is not None and task["year"] != year:
            continue
        current = outcome_path(output, task)
        if not current.is_file() or any(row["status"] not in terminal for row in read_json(current)["results"]):
            yield task


def progress(plan, output, export=False, *, export_directory=None):
    counters = defaultdict(Counter)
    results = []
    for task in plan["tasks"]:
        latest = outcome_path(output, task)
        rows = read_json(latest)["results"] if latest.is_file() else [
            {"symbol": task["symbol"], "year": task["year"], "quarter": q, "status": "PENDING",
             "eps_status": "NOT_REVIEWED", **REVIEW_FLAGS}
            for q in task["quarters"]
        ]
        for row in rows:
            counters[str(row["year"])][row["status"]] += 1
        results.extend(rows)
    totals = sum(counters.values(), Counter())
    summary = {
        "run_directory": str(output), "planned_symbol_quarters": len(results),
        "planned_symbol_years": len(plan["tasks"]), "totals": totals,
        "pdf_candidates_acquired": sum(row.get("pdf_candidates_count", 0) for row in results),
        "by_year": counters, "eps_verified": 0, "usage": "ACQUISITION_REVIEW_ONLY",
        "access_boundaries": sorted(p.stem for p in (output / "access_boundaries").glob("*.json")),
    }
    if export:
        destination = output if export_directory is None else export_directory
        write_rows(destination / "results.jsonl", results)
        write_json(destination / "summary.json", summary)
    return summary


def run_batches(client, plan, year=None, log=print, *, collect=collect_job, retry_review=False):
    tasks = list(pending_jobs(plan, client.output, year, retry_review=retry_review))
    grouped = defaultdict(list)
    for task in tasks:
        grouped[task["year"]].append(task)
    futures = []
    with ThreadPoolExecutor(client.settings["workers"]) as pool:
        try:
            for group_year, batch in grouped.items():
                log(f"{group_year}: {len(batch)} symbol-year jobs")
                futures = [pool.submit(collect, client, task) for task in batch]
                for i, future in enumerate(as_completed(futures), 1):
                    rows = future.result()
                    if i % 10 == 0 or i == len(batch) or any(row["status"] == "ACCESS_BLOCKED" for row in rows):
                        log(f"{group_year}: {i}/{len(batch)} jobs | {rows[0]['symbol']} | "
                            + ", ".join(f"Q{r['quarter']} {r['status']}" for r in rows))
        except BaseException:
            client.stop.set()
            for future in futures:
                future.cancel()
            raise


def verify_receipts(root, output, tasks=None):
    count = bodies = 0
    if tasks is None:
        paths = (output / "jobs").glob("*/*/requests/*/*.json")
    else:
        paths = (path for task in tasks for path in outcome_path(output, task).parent.glob("requests/*/*.json"))
    for path in sorted(paths):
        receipt = read_json(path)
        if inside(root, receipt["receipt"], "data") != path:
            raise ValueError(f"Receipt location differs: {path}")
        if "body" in receipt:
            raw = checked_body(root, receipt)
            if receipt["status"] == "ACQUIRED" and receipt["kind"] == "pdf" and not raw.startswith(b"%PDF-"):
                raise ValueError(f"Acquired PDF signature invalid: {path}")
            bodies += 1
        count += 1
    return {"receipts_verified": count, "raw_bodies_verified": bodies}
