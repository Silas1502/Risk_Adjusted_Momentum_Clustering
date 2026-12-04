"""Acquire quarterly filing candidates through the public UPCoM and HOSE portals."""

import json
from math import ceil
import re
from urllib.parse import unquote, urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

from .hnx_quarterly import (
    HOST, REVIEW_FLAGS, AccessBoundary, Acquisition, OfficialRedirect, fold,
    outcome_path, save_outcome, scope_hint,
)


HOSE_API = "https://api.hsx.vn"
HOSE_FILES = "https://staticfile.hsx.vn"
PAGE_SIZE = 30
COMMON_RETRY = (30, 120, 600)
FILE_CODE = re.compile(r"^\d{8}(?:_\d{8})?\s*-\s*([A-Z0-9]{3})\s*-")


class HoseLayoutError(ValueError):
    pass


class UpcomAcquisition(Acquisition):
    market_code = "UC"
    referer = HOST + "/vi-vn/cophieu-etfs/chi-tiet-chung-khoan-uc-GE2.html?_des_tab=1"
    retry_intervals = COMMON_RETRY

    def __init__(self, root, output, settings, opener=None):
        super().__init__(root, output, settings, opener=opener or build_opener(OfficialRedirect()))


def public_hose_url(url):
    try:
        uri = urlsplit(url)
        path = unquote(uri.path)
        if (uri.scheme != "https" or uri.username is not None or uri.password is not None
                or uri.port not in (None, 443) or uri.fragment or ".." in path.split("/")
                or "\\" in path or any(ord(char) < 32 for char in path)):
            return False
        if uri.hostname == "api.hsx.vn":
            return re.fullmatch(r"/(?:l/api/v1/1/securities/stock|m/api/v1/1/mediafiles/5/[1-9]\d*)", path) is not None
        return (uri.hostname == "staticfile.hsx.vn" and path.startswith("/Uploads/")
                and path.lower().endswith(".pdf"))
    except ValueError:
        return False


class HoseRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not public_hose_url(newurl):
            raise AccessBoundary(f"Redirect outside public HOSE routes: {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class HoseAcquisition(Acquisition):
    allowed_url = staticmethod(public_hose_url)
    retry_intervals = COMMON_RETRY

    def __init__(self, root, output, settings, opener=None):
        super().__init__(root, output, settings, opener=opener or build_opener(HoseRedirect()))


def response_rows(body):
    try:
        payload = json.loads(body)
    except (UnicodeError, ValueError) as error:
        raise HoseLayoutError("Invalid HOSE JSON") from error
    if not isinstance(payload, dict) or payload.get("success") is not True:
        raise HoseLayoutError("HOSE did not return a successful result")
    data = payload.get("data")
    if not isinstance(data, dict) or not isinstance(data.get("list"), list):
        raise HoseLayoutError("HOSE result is missing its listing")
    rows = data["list"]
    if any(not isinstance(row, dict) for row in rows):
        raise HoseLayoutError("Unexpected HOSE listing item")
    return rows, data.get("paging")


def hose_period_file(row, symbol, year, quarter, lookup_receipt, listing_receipt):
    file_name, file_path = row.get("fileName"), row.get("filePath")
    entry = {
        "file_name": file_name, "archive_period": row.get("time"), "archive_type": row.get("type"),
        "lookup_receipt": lookup_receipt, "listing_receipt": listing_receipt,
        "publication_date_status": "UNVERIFIED", "document_identity_status": "UNVERIFIED",
    }
    period_type = row.get("type")
    if (not isinstance(period_type, str) or fold(period_type) != "quy"
            or row.get("time") != f"{quarter:02d}.{year}"):
        return {**entry, "status": "ARCHIVE_PERIOD_MISMATCH"}
    if not isinstance(file_name, str) or not isinstance(file_path, str) or not file_path.startswith("~/"):
        return {**entry, "status": "ARCHIVE_FILE_UNRECOGNIZED"}
    marker = FILE_CODE.match(file_name)
    if marker and marker[1] != symbol:
        return {**entry, "status": "ARCHIVE_SYMBOL_CONFLICT", "filename_symbol": marker[1]}
    url = HOSE_FILES + file_path[1:]
    if not public_hose_url(url):
        return {**entry, "status": "ARCHIVE_NON_PDF_OR_OUTSIDE_ROUTE"}
    return {**entry, "status": "PDF_CANDIDATE", "url": url, "scope_hint": scope_hint(file_name)}


def hose_symbol_id(client, folder, symbol, receipts):
    lookup = HOSE_API + "/l/api/v1/1/securities/stock?" + urlencode({"code": symbol})
    receipt, body = client.request(folder, lookup, kind="json")
    receipts.append(receipt["receipt"])
    if body is None:
        return None, receipt["status"]
    rows, _ = response_rows(body)
    matches = [row.get("id") for row in rows if row.get("code") == symbol]
    if len(matches) != 1 or type(matches[0]) is not int or matches[0] <= 0:
        return None, "SECURITY_LOOKUP_UNRESOLVED"
    return matches[0], None


def hose_period_listing(client, folder, security_id, year, quarter, receipts):
    documents = []
    lookup_receipt = receipts[0]
    size = None
    for page in range(1, client.settings["max_pages_per_listing"] + 1):
        query = urlencode({"type": 1, "quarter": quarter, "year": year,
                           "pageIndex": page, "pageSize": PAGE_SIZE})
        url = f"{HOSE_API}/m/api/v1/1/mediafiles/5/{security_id}?{query}"
        receipt, body = client.request(folder, url, kind="json")
        receipts.append(receipt["receipt"])
        if body is None:
            return documents, receipt["status"]
        rows, paging = response_rows(body)
        if not isinstance(paging, dict):
            raise HoseLayoutError("HOSE result is missing pagination")
        total = paging.get("totalCount")
        pages = paging.get("totalPages")
        if (type(total) is not int or total < 0 or type(pages) is not int or paging.get("pageIndex") != page
                or paging.get("pageSize") != PAGE_SIZE or pages != ceil(total / PAGE_SIZE)
                or size not in (None, total) or len(rows) != min(PAGE_SIZE, max(0, total - len(documents)))):
            return documents, "LISTING_PAGE_MISMATCH"
        size = total
        documents.extend((row, lookup_receipt, receipt["receipt"]) for row in rows)
        if page >= pages:
            return documents, None
    return documents, "LISTING_PAGE_LIMIT"


def collect_hose_period(client, folder, symbol, year, quarter, security_id, fault, receipts):
    documents = []
    try:
        if security_id is not None:
            rows, fault = hose_period_listing(client, folder, security_id, year, quarter, receipts)
            urls = set()
            for row, lookup_receipt, listing_receipt in rows:
                item = hose_period_file(row, symbol, year, quarter, lookup_receipt, listing_receipt)
                if item["status"] == "PDF_CANDIDATE":
                    url = item["url"]
                    if url in urls:
                        continue
                    urls.add(url)
                    meta, _ = client.request(folder, url, kind="pdf")
                    item.update(status=meta["status"], receipt=meta["receipt"], body=meta.get("body"),
                                sha256=meta.get("sha256"))
                documents.append(item)
    except HoseLayoutError:
        fault = "LISTING_LAYOUT_UNRECOGNIZED"

    issues = sorted(({fault} if fault else set()) | {d["status"] for d in documents if d["status"] != "ACQUIRED"})
    acquired = sum(item["status"] == "ACQUIRED" for item in documents)
    if "ACCESS_BLOCKED" in issues:
        status = "ACCESS_BLOCKED"
    elif any(issue in {"HTTP_ERROR", "TRANSPORT_ERROR"} for issue in issues):
        status = "DEFERRED"
    elif fault or (issues and not acquired):
        status = "REVIEW_REQUIRED"
    elif acquired:
        status = "PDF_CANDIDATES_ACQUIRED"
    else:
        status = "NO_ARCHIVE_RECORD_IN_PERIOD"
    return {
        "symbol": symbol, "year": year, "quarter": quarter, "source": "HOSE_DOCUMENT_ARCHIVE",
        "status": status, "articles": [], "archive_documents": documents, "issues": issues,
        "pdf_candidates_count": acquired, "eps_status": "NOT_REVIEWED", **REVIEW_FLAGS,
    }


def collect_hose_job(client, task):
    year, symbol = task["year"], task["symbol"]
    latest = outcome_path(client.output, task)
    folder = latest.parent / "requests"
    receipts = []
    try:
        security_id, fault = hose_symbol_id(client, folder, symbol, receipts)
    except HoseLayoutError:
        security_id, fault = None, "LISTING_LAYOUT_UNRECOGNIZED"
    results = [collect_hose_period(client, folder, symbol, year, quarter, security_id, fault, receipts)
               for quarter in task["quarters"]]
    save_outcome(latest, task, receipts, results)
    return results
