import datetime
from decimal import Decimal

from pydantic import BaseModel


class HealthMetricResponse(BaseModel):
    key: str
    label: str
    score: Decimal
    max_score: Decimal = Decimal("20")
    detail: str


class UpcomingPaymentResponse(BaseModel):
    source: str
    label: str
    amount: Decimal
    date: datetime.date
    days_until: int


class DashboardSummaryResponse(BaseModel):
    total_balance: Decimal
    month_income: Decimal
    month_expense: Decimal
    savings_rate: Decimal
    income_delta_pct: Decimal | None
    expense_delta_pct: Decimal | None
    health_score: int
    health_breakdown: list[HealthMetricResponse]
    upcoming_payments: list[UpcomingPaymentResponse]
