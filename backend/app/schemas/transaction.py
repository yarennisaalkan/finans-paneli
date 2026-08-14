import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.schemas.category import CategoryResponse


class TransactionCreate(BaseModel):
    account_id: int
    type: str
    amount: Decimal = Field(gt=0)
    date: datetime.date
    note: str | None = Field(default=None, max_length=255)
    merchant: str | None = Field(default=None, max_length=255)
    # Verilmezse merchant/note'tan otomatik kategorize edilir
    category_id: int | None = None

    @field_validator("type")
    @classmethod
    def validate_type(cls, v: str) -> str:
        if v not in ("income", "expense"):
            raise ValueError("type yalnızca 'income' veya 'expense' olabilir")
        return v


class TransactionUpdate(BaseModel):
    account_id: int | None = None
    type: str | None = None
    amount: Decimal | None = Field(default=None, gt=0)
    date: datetime.date | None = None
    note: str | None = Field(default=None, max_length=255)
    merchant: str | None = Field(default=None, max_length=255)
    category_id: int | None = None

    @field_validator("type")
    @classmethod
    def validate_type(cls, v: str | None) -> str | None:
        if v is not None and v not in ("income", "expense"):
            raise ValueError("type yalnızca 'income' veya 'expense' olabilir")
        return v


class TransferCreate(BaseModel):
    from_account_id: int
    to_account_id: int
    amount: Decimal = Field(gt=0)
    date: datetime.date
    note: str | None = Field(default=None, max_length=255)


class TransactionResponse(BaseModel):
    id: int
    account_id: int | None
    card_id: int | None
    category_id: int | None
    category: CategoryResponse | None
    type: str
    amount: Decimal
    date: datetime.date
    note: str | None
    merchant: str | None
    transfer_group_id: str | None
    installment_parent_id: int | None
    installment_no: int | None
    installment_count: int | None
    card_payment_id: int | None

    model_config = {"from_attributes": True}
