"""Ket noi Supabase (che do chi doc qua anon key), phan trang va TTL cache."""

from functools import lru_cache
import threading
import time
from typing import Any

from fastapi import HTTPException
from supabase import Client, create_client

from app.config import get_settings

_CACHE_LOCK = threading.Lock()
_TTL_CACHE: dict[str, tuple[float, Any]] = {}


@lru_cache
def get_supabase_client() -> Client | None:
    """Khoi tao Supabase client neu da cau hinh URL va Key."""
    settings = get_settings()
    if not settings.supabase_url or not settings.supabase_anon_key:
        return None
    return create_client(settings.supabase_url, settings.supabase_anon_key)


def require_supabase_client() -> Client:
    """Tra ve Supabase client hoac raise 503 neu chua cau hinh."""
    client = get_supabase_client()
    if client is None:
        raise HTTPException(
            status_code=503,
            detail="Supabase chua duoc cau hinh (thieu SUPABASE_URL hoac SUPABASE_ANON_KEY).",
        )
    return client


def cache_get(key: str) -> Any | None:
    """Lay gia tri tu in-memory TTL cache neu con han."""
    now = time.monotonic()
    with _CACHE_LOCK:
        entry = _TTL_CACHE.get(key)
        if entry is None:
            return None
        expires_at, value = entry
        if now >= expires_at:
            _TTL_CACHE.pop(key, None)
            return None
        return value


def cache_set(key: str, value: Any, ttl_seconds: int | None = None) -> Any:
    """Luu gia tri vao in-memory TTL cache."""
    ttl = ttl_seconds if ttl_seconds is not None else get_settings().cache_ttl_seconds
    expires_at = time.monotonic() + max(1, ttl)
    with _CACHE_LOCK:
        _TTL_CACHE[key] = (expires_at, value)
    return value


def _apply_filters(query: Any, filters: list[tuple[str, str, Any]] | None) -> Any:
    """Ap dung danh sach filter (op, col, val) len PostgREST query."""
    if not filters:
        return query
    for op, col, val in filters:
        if op == "eq":
            query = query.eq(col, val)
        elif op == "lt":
            query = query.lt(col, val)
        elif op == "gt":
            query = query.gt(col, val)
        elif op == "ilike":
            query = query.ilike(col, val)
        elif op == "not_null":
            query = query.not_.is_(col, "null")
        else:
            raise ValueError(f"Unsupported filter op: {op}")
    return query


def fetch_all_rows(
    client: Client,
    table: str,
    select: str = "*",
    filters: list[tuple[str, str, Any]] | None = None,
    order_by: tuple[str, bool] | None = None,
    page_size: int = 1000,
) -> list[dict[str, Any]]:
    """Phan trang PostgREST bang .range() de lay day du du lieu > 1.000 dong."""
    rows: list[dict[str, Any]] = []
    offset = 0
    while True:
        query = client.table(table).select(select)
        query = _apply_filters(query, filters)
        if order_by is not None:
            col, desc = order_by
            query = query.order(col, desc=desc)
        resp = query.range(offset, offset + page_size - 1).execute()
        batch = resp.data or []
        rows.extend(batch)
        if len(batch) < page_size:
            break
        offset += page_size
    return rows


def fetch_distinct_desc(
    client: Client,
    table: str,
    column: str,
    extra_select: list[str] | None = None,
    prefer_non_null_col: str | None = None,
    max_steps: int = 500,
) -> list[dict[str, Any]]:
    """Lay danh sach gia tri phan biet giam dan bang keyset stepping (chi 1 dong/moc)."""
    select_cols = [column] + (extra_select or [])
    select_str = ", ".join(dict.fromkeys(select_cols))
    results: list[dict[str, Any]] = []
    cursor: Any | None = None

    for _ in range(max_steps):
        query = client.table(table).select(select_str)
        if cursor is not None:
            query = query.lt(column, cursor)
        resp = query.order(column, desc=True).limit(1).execute()
        data = resp.data or []
        if not data:
            break

        row = data[0]
        val = row.get(column)
        if val is None:
            break

        if prefer_non_null_col and row.get(prefer_non_null_col) is None:
            non_null_resp = (
                client.table(table)
                .select(select_str)
                .eq(column, val)
                .not_.is_(prefer_non_null_col, "null")
                .limit(1)
                .execute()
            )
            if non_null_resp.data:
                row = non_null_resp.data[0]

        results.append(row)
        cursor = val

    return results


def get_run_manifest(client: Client | None, run_version: str) -> dict[str, Any] | None:
    """Doc config_json tu run_manifests (co cache TTL)."""
    if client is None:
        return None
    cache_key = f"run_manifest:{run_version}"
    cached = cache_get(cache_key)
    if cached is not None:
        return cached

    resp = (
        client.table("run_manifests")
        .select("config_json")
        .eq("run_version", run_version)
        .limit(1)
        .execute()
    )
    if resp.data:
        config_json = resp.data[0].get("config_json")
        if config_json is not None:
            return cache_set(cache_key, config_json)
    return None
