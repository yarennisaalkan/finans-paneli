import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.models.recurring_transaction import FREQUENCIES


class RecurringCreate(BaseModel):
    account_id: int
    type: str
    amount: Decimal = Field(gt=0)
    frequency: str
    next_due_date: datetime.date
    note: str | None = Field(default=None, max_length=255)
    merchant: str | None = Field(default=None, max_length=255)
    category_id: int | None = None

    @field_validator("type")
    @classmethod
    def validate_type(cls, v: str) -> str:
        if v not in ("income", "expense"):
            raise ValueError("type yalnızca 'income' veya 'expense' olabilir")
        return v

    @field_validator("frequency")
    @classmethod
    def validate_frequency(cls, v: str) -> str:
        if v not in FREQUENCIES:
            raise ValueError(f"Geçersiz frekans. Seçenekler: {', '.join(FREQUENCIES)}")
        return v


class RecurringUpdate(BaseModel):
    amount: Decimal | None = Field(default=None, gt=0)
    frequency: str | None = None
    next_due_date: datetime.date | None = None
    note: str | None = Field(default=None, max_length=255)
    active: bool | None = None

    @field_validator("frequency")
    @classmethod
    def validate_frequency(cls, v: str | None) -> str | None:
        if v is not None and v not in FREQUENCIES:
            raise ValueError(f"Geçersiz frekans. Seçenekler: {', '.join(FREQUENCIES)}")
        return v


class RecurringResponse(BaseModel):
    id: int
    account_id: int
    category_id: int | None
    type: str
    amount: Decimal
    frequency: str
    next_due_date: datetime.date
    note: str | None
    merchant: str | None
    active: bool

    model_config = {"from_attributes": True}
