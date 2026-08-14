from decimal import Decimal

from pydantic import BaseModel, Field


class BudgetCreate(BaseModel):
    category_id: int
    monthly_limit: Decimal = Field(gt=0)
    rollover_enabled: bool = False


class BudgetUpdate(BaseModel):
    monthly_limit: Decimal | None = Field(default=None, gt=0)
    rollover_enabled: bool | None = None


class BudgetResponse(BaseModel):
    id: int
    category_id: int
    category_name: str
    category_color: str
    monthly_limit: Decimal
    rollover_enabled: bool
    spent: Decimal
    rollover_amount: Decimal
    effective_limit: Decimal
    progress_ratio: Decimal
    state: str
