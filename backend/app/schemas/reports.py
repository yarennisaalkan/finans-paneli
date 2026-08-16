from decimal import Decimal

from pydantic import BaseModel


class MonthlyPointResponse(BaseModel):
    year: int
    month: int
    income: Decimal
    expense: Decimal


class CategoryTotalResponse(BaseModel):
    category_id: int | None
    name: str
    color: str
    total: Decimal
