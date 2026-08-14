import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class CardCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    credit_limit: Decimal = Field(gt=0)
    statement_day: int = Field(ge=1, le=28)
    due_day: int = Field(ge=1, le=28)


class CardUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    credit_limit: Decimal | None = Field(default=None, gt=0)
    statement_day: int | None = Field(default=None, ge=1, le=28)
    due_day: int | None = Field(default=None, ge=1, le=28)


class CardResponse(BaseModel):
    id: int
    name: str
    credit_limit: Decimal
    statement_day: int
    due_day: int
    current_debt: Decimal
    available_limit: Decimal

    model_config = {"from_attributes": True}


class CardTransactionCreate(BaseModel):
    amount: Decimal = Field(gt=0)
    date: datetime.date
    # None veya 1 = tek çekim; >1 = taksit sayısı
    installment_count: int | None = Field(default=None, ge=2, le=36)
    note: str | None = Field(default=None, max_length=255)
    merchant: str | None = Field(default=None, max_length=255)
    category_id: int | None = None


class CardPaymentCreate(BaseModel):
    account_id: int
    amount: Decimal = Field(gt=0)
    date: datetime.date


class CardPaymentResponse(BaseModel):
    id: int
    card_id: int
    account_id: int
    amount: Decimal
    date: datetime.date

    model_config = {"from_attributes": True}
