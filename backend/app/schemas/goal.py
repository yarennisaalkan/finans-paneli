import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


class GoalCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    target_amount: Decimal = Field(gt=0)
    linked_account_id: int | None = None


class GoalUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    target_amount: Decimal | None = Field(default=None, gt=0)
    linked_account_id: int | None = None


class GoalResponse(BaseModel):
    id: int
    name: str
    target_amount: Decimal
    linked_account_id: int | None
    current_amount: Decimal
    progress_ratio: Decimal
    remaining_amount: Decimal
    estimated_completion_date: datetime.date | None


class GoalContributionCreate(BaseModel):
    amount: Decimal  # pozitif=ekleme, negatif=çıkarma (0 olamaz)
    date: datetime.date
    note: str | None = Field(default=None, max_length=255)

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, v: Decimal) -> Decimal:
        if v == 0:
            raise ValueError("Tutar 0 olamaz")
        return v


class GoalContributionResponse(BaseModel):
    id: int
    goal_id: int
    amount: Decimal
    date: datetime.date
    note: str | None

    model_config = {"from_attributes": True}
