"""Fiyat çekme + cache + fallback — tüm dış API'leri tek yerden yönetir.

Rate limiting stratejisi: canlı istekte hiçbir zaman dış API çağrılmaz,
sadece cache okunur (hızlı, sınırsız). Cache günlük cron ile (veya `refresh`
parametresiyle manuel) güncellenir. API çağrısı başarısız olursa cache'teki
son değer korunur — kullanıcı hiçbir zaman hata görmez, en fazla bayat fiyat.
"""

import logging
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investment import ASSET_TYPES
from app.models.price_cache import PriceCache
from app.services.external_apis import coingecko, gold, tcmb

logger = logging.getLogger(__name__)

_FETCHERS = {
    "gold": gold.fetch_gold_price,
    "usd": lambda: tcmb.fetch_currency_price("USD"),
    "eur": lambda: tcmb.fetch_currency_price("EUR"),
    "bitcoin": lambda: coingecko.fetch_crypto_price("bitcoin"),
}


def get_cached_price(db: Session, asset_type: str) -> Decimal | None:
    row = db.get(PriceCache, asset_type)
    return row.price_try if row is not None else None


def refresh_price(db: Session, asset_type: str) -> Decimal | None:
    """Dış API'den taze fiyat çeker, cache'i günceller. Başarısızsa cache'teki

    eski değeri (varsa) döner, hiçbir kayıt yoksa None döner — hata fırlatmaz
    (fallback deseni, çağıran taraf kullanıcıyı hiç etkilemez).
    """
    fetcher = _FETCHERS.get(asset_type)
    if fetcher is None:
        raise ValueError(f"Bilinmeyen varlık türü: {asset_type}")

    try:
        price = fetcher()
    except Exception:
        logger.warning("Fiyat çekilemedi (%s), cache'teki son değere düşülüyor", asset_type)
        return get_cached_price(db, asset_type)

    row = db.get(PriceCache, asset_type)
    if row is None:
        row = PriceCache(asset_type=asset_type, price_try=price)
        db.add(row)
    else:
        row.price_try = price
        row.fetched_at = datetime.now(timezone.utc)
    db.commit()
    return price


def refresh_all_prices(db: Session) -> None:
    for asset_type in ASSET_TYPES:
        refresh_price(db, asset_type)


def current_prices(db: Session) -> dict[str, Decimal]:
    """Tüm varlıklar için cache'teki güncel fiyatları döner (eksikse 0)."""
    rows = db.execute(select(PriceCache)).scalars().all()
    prices = {row.asset_type: row.price_try for row in rows}
    return {a: prices.get(a, Decimal("0")) for a in ASSET_TYPES}
