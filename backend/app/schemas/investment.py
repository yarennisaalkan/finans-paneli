import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.models.investment import ASSET_TYPES

ASSET_LABELS: dict[str, str] = {
    "gold": "Altın (gram)",
    "usd": "Dolar",
    "eur": "Euro",
    "bitcoin": "Bitcoin",
}


class InvestmentCreate(BaseModel):
    asset_type: str

    @field_validator("asset_type")
    @classmethod
    def validate_asset_type(cls, v: str) -> str:
        if v not in ASSET_TYPES:
            raise ValueError(f"Geçersiz varlık. Seçenekler: {', '.join(ASSET_TYPES)}")
        return v


class InvestmentTransactionCreate(BaseModel):
    type: str
    quantity: Decimal = Field(gt=0)
    price_per_unit: Decimal = Field(gt=0)
    date: datetime.date
    account_id: int  # alımda gider, satımda gelir Transaction'ı bu hesapta oluşur

    @field_validator("type")
    @classmethod
    def validate_type(cls, v: str) -> str:
        if v not in ("buy", "sell"):
            raise ValueError("type yalnızca 'buy' veya 'sell' olabilir")
        return v


class InvestmentTransactionResponse(BaseModel):
    id: int
    type: str
    quantity: Decimal
    price_per_unit: Decimal
    date: datetime.date
    account_id: int

    model_config = {"from_attributes": True}


class PriceInfo(BaseModel):
    asset_type: str
    asset_label: str
    price_try: Decimal
    fetched_at: datetime.datetime | None


class InvestmentResponse(BaseModel):
    id: int
    asset_type: str
    asset_label: str
    quantity: Decimal
    avg_cost: Decimal
    current_price: Decimal
    market_value: Decimal
    unrealized_pnl: Decimal
    realized_pnl: Decimal
