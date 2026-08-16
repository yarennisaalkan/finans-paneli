"""Gram altın fiyatı (TL). goldapi.io key'i yoksa mock değere düşer.

Karar (PLAN.md #6): Kullanıcının goldapi.io key'i yok — kod, key eklenince
otomatik gerçek API'ye geçecek şekilde yazıldı, şimdilik mock kullanıyor.
"""

from decimal import Decimal

import httpx

from app.config import settings

GOLDAPI_URL = "https://www.goldapi.io/api/XAU/TRY"
MOCK_GRAM_GOLD_TRY = Decimal("2450.00")

# goldapi.io ons (troy ounce) fiyatı döner; grama çevirmek için
GRAMS_PER_TROY_OUNCE = Decimal("31.1035")


def fetch_gold_price() -> Decimal:
    """Gram altının TL fiyatı. Key yoksa mock değeri döner (gerçek API çağrısı yapılmaz)."""
    if not settings.goldapi_key:
        return MOCK_GRAM_GOLD_TRY

    response = httpx.get(
        GOLDAPI_URL,
        headers={"x-access-token": settings.goldapi_key},
        timeout=5.0,
    )
    response.raise_for_status()
    data = response.json()
    price_per_ounce = Decimal(str(data["price"]))
    return price_per_ounce / GRAMS_PER_TROY_OUNCE
