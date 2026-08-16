from decimal import Decimal

from pydantic import BaseModel


class ExceededBudgetResponse(BaseModel):
    category_name: str
    spent: Decimal
    limit: Decimal


class MonthClosingSummaryResponse(BaseModel):
    year: int
    month: int
    income: Decimal
    expense: Decimal
    exceeded_budgets: list[ExceededBudgetResponse]
