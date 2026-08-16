"""TCMB EVDS TÜFE (TR-CPI) entegrasyonu. EVDS key'i yoksa mock değere düşer.

Karar (goldapi kararıyla aynı desen): EVDS ücretsiz kayıt gerektiren bir API
key istiyor, kullanıcının key'i yok — kod, key eklenince otomatik gerçek
API'ye geçecek şekilde yazıldı. Mock endeks, Simülatör'deki
DEFAULT_ANNUAL_INFLATION (%50) varsayımıyla tutarlı aylık ~%3.44 artış izler.
"""

from datetime import date
from decimal import Decimal

import httpx

from app.config import settings

EVDS_URL = "https://evds2.tcmb.gov.tr/service/evds/series=TP.FG.J0&type=json"

# Mock endeks: 2026-01 = 100 baz alınarak aylık %3.44 artış (yıllık ~%50)
_MOCK_BASE = date(2026, 1, 1)
_MOCK_MONTHLY_RATE = Decimal("1.0344")


def _mock_cpi_index(year: int, month: int) -> Decimal:
    months_since_base = (year - _MOCK_BASE.year) * 12 + (month - _MOCK_BASE.month)
    return Decimal("100") * (_MOCK_MONTHLY_RATE**months_since_base)


def fetch_cpi_index(year: int, month: int) -> Decimal:
    """Verilen ay/yılın TÜFE genel endeksi. Key yoksa mock endeks döner."""
    if not settings.evds_api_key:
        return _mock_cpi_index(year, month)

    start = f"01-{month:02d}-{year}"
    end = f"28-{month:02d}-{year}"
    try:
        response = httpx.get(
            f"{EVDS_URL}&startDate={start}&endDate={end}",
            headers={"key": settings.evds_api_key},
            timeout=5.0,
        )
        response.raise_for_status()
        items = response.json().get("items", [])
        if not items:
            return _mock_cpi_index(year, month)
        value = items[-1].get("TP_FG_J0")
        return Decimal(str(value)) if value is not None else _mock_cpi_index(year, month)
    except (httpx.HTTPError, ValueError, KeyError):
        return _mock_cpi_index(year, month)
