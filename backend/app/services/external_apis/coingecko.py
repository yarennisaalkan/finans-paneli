"""CoinGecko kripto fiyatları. Ücretsiz public endpoint, key gerektirmez."""

from decimal import Decimal

import httpx

COINGECKO_URL = "https://api.coingecko.com/api/v3/simple/price"

# asset_type -> CoinGecko coin id
COIN_IDS = {"bitcoin": "bitcoin"}


def fetch_crypto_price(asset_type: str) -> Decimal:
    coin_id = COIN_IDS.get(asset_type)
    if coin_id is None:
        raise ValueError(f"Bilinmeyen kripto varlık: {asset_type}")

    response = httpx.get(
        COINGECKO_URL, params={"ids": coin_id, "vs_currencies": "try"}, timeout=5.0
    )
    response.raise_for_status()
    data = response.json()

    price = data.get(coin_id, {}).get("try")
    if price is None:
        raise ValueError(f"CoinGecko yanıtında {coin_id} fiyatı yok")
    return Decimal(str(price))
