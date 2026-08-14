import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.models.subscription import BILLING_CYCLES


class SubscriptionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    amount: Decimal = Field(gt=0)
    billing_cycle: str
    next_billing_date: datetime.date
    trial_end_date: datetime.date | None = None
    account_id: int | None = None
    card_id: int | None = None
    category_id: int | None = None

    @field_validator("billing_cycle")
    @classmethod
    def validate_billing_cycle(cls, v: str) -> str:
        if v not in BILLING_CYCLES:
            raise ValueError(f"Geçersiz döngü. Seçenekler: {', '.join(BILLING_CYCLES)}")
        return v


class SubscriptionUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    amount: Decimal | None = Field(default=None, gt=0)
    billing_cycle: str | None = None
    next_billing_date: datetime.date | None = None
    trial_end_date: datetime.date | None = None
    category_id: int | None = None
    is_active: bool | None = None

    @field_validator("billing_cycle")
    @classmethod
    def validate_billing_cycle(cls, v: str | None) -> str | None:
        if v is not None and v not in BILLING_CYCLES:
            raise ValueError(f"Geçersiz döngü. Seçenekler: {', '.join(BILLING_CYCLES)}")
        return v


class SubscriptionResponse(BaseModel):
    id: int
    name: str
    amount: Decimal
    billing_cycle: str
    next_billing_date: datetime.date
    trial_end_date: datetime.date | None
    account_id: int | None
    card_id: int | None
    category_id: int | None
    is_active: bool
    annual_cost: Decimal
    trial_days_remaining: int | None
