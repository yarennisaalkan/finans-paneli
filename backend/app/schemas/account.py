from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.models.account import ACCOUNT_TYPES


class AccountCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    type: str
    starting_balance: Decimal = Decimal("0")
    currency: str = "TRY"

    @field_validator("type")
    @classmethod
    def validate_type(cls, v: str) -> str:
        if v not in ACCOUNT_TYPES:
            raise ValueError(f"Geçersiz hesap türü. Seçenekler: {', '.join(ACCOUNT_TYPES)}")
        return v


class AccountUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    type: str | None = None
    starting_balance: Decimal | None = None

    @field_validator("type")
    @classmethod
    def validate_type(cls, v: str | None) -> str | None:
        if v is not None and v not in ACCOUNT_TYPES:
            raise ValueError(f"Geçersiz hesap türü. Seçenekler: {', '.join(ACCOUNT_TYPES)}")
        return v


class AccountResponse(BaseModel):
    id: int
    name: str
    type: str
    starting_balance: Decimal
    currency: str
    balance: Decimal  # anlık hesaplanan güncel bakiye

    model_config = {"from_attributes": True}
