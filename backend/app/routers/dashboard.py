from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.user import User
from app.schemas.dashboard import (
    DashboardSummaryResponse,
    HealthMetricResponse,
    UpcomingPaymentResponse,
)
from app.schemas.month_closing import ExceededBudgetResponse, MonthClosingSummaryResponse
from app.services.dashboard import get_summary
from app.services.month_closing import get_month_closing_summary

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummaryResponse)
def dashboard_summary(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> DashboardSummaryResponse:
    s = get_summary(db, user.id)
    return DashboardSummaryResponse(
        total_balance=s.total_balance,
        month_income=s.month_income,
        month_expense=s.month_expense,
        savings_rate=s.savings_rate,
        income_delta_pct=s.income_delta_pct,
        expense_delta_pct=s.expense_delta_pct,
        health_score=s.health_score,
        health_breakdown=[
            HealthMetricResponse(key=m.key, label=m.label, score=m.score, detail=m.detail)
            for m in s.health_breakdown
        ],
        upcoming_payments=[
            UpcomingPaymentResponse(
                source=p.source, label=p.label, amount=p.amount, date=p.date, days_until=p.days_until
            )
            for p in s.upcoming_payments
        ],
    )


@router.get("/month-closing", response_model=MonthClosingSummaryResponse)
def month_closing(
    year: int = Query(...),
    month: int = Query(..., ge=1, le=12),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> MonthClosingSummaryResponse:
    s = get_month_closing_summary(db, user.id, year, month)
    return MonthClosingSummaryResponse(
        year=s.year,
        month=s.month,
        income=s.income,
        expense=s.expense,
        exceeded_budgets=[
            ExceededBudgetResponse(category_name=b.category_name, spent=b.spent, limit=b.limit)
            for b in s.exceeded_budgets
        ],
    )
