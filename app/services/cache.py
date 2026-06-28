import logging
import time

logger = logging.getLogger("matching_agent.cache")

CACHE_KEY_BO_SH_MASHINALAR = "malumotlar:bo_sh_mashinalar"
CACHE_TTL_SECONDS = 30

_cache_store: dict[str, tuple[list[dict], float]] = {}

def get_cached_bo_sh_mashinalar() -> list[dict] | None:
    entry = _cache_store.get(CACHE_KEY_BO_SH_MASHINALAR)
    if entry is None:
        return None

    qiymat, tugash_vaqti = entry
    if time.monotonic() > tugash_vaqti:
        _cache_store.pop(CACHE_KEY_BO_SH_MASHINALAR, None)
        return None

    return qiymat

def set_cached_bo_sh_mashinalar(mashinalar: list[dict]) -> None:
    tugash_vaqti = time.monotonic() + CACHE_TTL_SECONDS
    _cache_store[CACHE_KEY_BO_SH_MASHINALAR] = (mashinalar, tugash_vaqti)

def invalidate_bo_sh_mashinalar_cache() -> None:
    _cache_store.pop(CACHE_KEY_BO_SH_MASHINALAR, None)