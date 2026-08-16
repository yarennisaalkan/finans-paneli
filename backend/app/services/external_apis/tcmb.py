"""TCMB günlük döviz kuru XML feed'i. Key gerektirmez, public endpoint."""

from decimal import Decimal
from xml.etree import ElementTree

import httpx

TCMB_URL = "https://www.tcmb.gov.tr/kurlar/today.xml"


def fetch_currency_price(currency_code: str) -> Decimal:
    """USD/EUR gibi bir dövizin TL satış kurunu döndürür. Başarısızsa ValueError fırlatır."""
    response = httpx.get(TCMB_URL, timeout=5.0)
    response.raise_for_status()

    root = ElementTree.fromstring(response.content)
    for currency in root.findall("Currency"):
        if currency.get("CurrencyCode") == currency_code:
            selling = currency.findtext("ForexSelling")
            if not selling:
                raise ValueError(f"{currency_code} için satış kuru bulunamadı")
            return Decimal(selling)

    raise ValueError(f"{currency_code} TCMB feed'inde bulunamadı")
