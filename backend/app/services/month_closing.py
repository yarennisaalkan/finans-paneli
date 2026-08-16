"""Aylık kapanış özeti — bir önceki ayın gelir/gider toplamı + aşılan bütçeler.

Frontend her ay ilk açılışta (localStorage'da o ay için gösterilmediyse) bu
özeti çekip bir kapanış modalı gösterir."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.budget import Budget
from app.models.category import Category
from app.services.budget import budget_status
from app.services.reports import monthly_series


@dataclass
class ExceededBudget:
    category_name: str
    spent: Decimal
    limit: Decimal


@dataclass
class MonthClosingSummary:
    year: int
    month: int
    income: Decimal
    expense: Decimal
    exceeded_budgets: list[ExceededBudget]


def get_month_closing_summary(db: Session, user_id: int, year: int, month: int) -> MonthClosingSummary:
    as_of = date(year, month, 1)
    point = monthly_series(db, user_id, months=1, today=as_of)[0]

    budgets = db.execute(select(Budget).where(Budget.user_id == user_id)).scalars().all()
    exceeded: list[ExceededBudget] = []
    for b in budgets:
        st = budget_status(db, b, as_of)
        if st.state == "danger":
            category = db.get(Category, b.category_id)
            exceeded.append(
                ExceededBudget(
                    category_name=category.name if category else "Kategori",
                    spent=st.spent,
                    limit=st.effective_limit,
                )
            )

    return MonthClosingSummary(
        year=year, month=month, income=point.income, expense=point.expense, exceeded_budgets=exceeded
    )
