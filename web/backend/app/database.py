"""Ket noi Supabase (che do chi doc qua anon key)."""

from functools import lru_cache
from supabase import Client, create_client

from app.config import get_settings


@lru_cache
def get_supabase_client() -> Client | None:
    """Khoi tao Supabase client neu da cau hinh URL va Key."""
    settings = get_settings()
    if not settings.supabase_url or not settings.supabase_anon_key:
        return None
    return create_client(settings.supabase_url, settings.supabase_anon_key)
