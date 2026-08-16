"""Aylık gelir/gider serisi ve kategori dağılımı — Raporlar sayfası için.

`monthly_series` hem "aylık karşılaştırma" (months=6) hem "12 ay trend"
(months=12) için kullanılıyor, tek fonksiyon farklı parametreyle (KISS).
"""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.transaction import Transaction
from app.services.date_utils import add_months
from app.services.external_apis.tcmb_cpi import fetch_cpi_index


def deflate_to_today(amount: Decimal, year: int, month: int, today: date | None = None) -> Decimal:
    """Verilen ay/yıldaki tutarı bugünün TL değerine çevirir (TÜFE ile reel değer)."""
    today = today or date.today()
    then_index = fetch_cpi_index(year, month)
    if then_index == 0:
        return amount
    today_index = fetch_cpi_index(today.year, today.month)
    return amount * today_index / then_index


@dataclass
class MonthlyPoint:
    year: int
    month: int
    income: Decimal
    expense: Decimal


def monthly_series(
    db: Session, user_id: int, months: int, today: date | None = None, real: bool = False
) -> list[MonthlyPoint]:
    today = today or date.today()
    points: list[MonthlyPoint] = []
    for i in range(months - 1, -1, -1):
        m = add_months(date(today.year, today.month, 1), -i)
        end = add_months(m, 1)
        rows = db.execute(
            select(Transaction.type, func.sum(Transaction.amount))
            .where(
                Transaction.user_id == user_id,
                Transaction.date >= m,
                Transaction.date < end,
                Transaction.transfer_group_id.is_(None),
                Transaction.installment_count.is_(None),
                Transaction.card_payment_id.is_(None),
            )
            .group_by(Transaction.type)
        ).all()
        income = Decimal("0")
        expense = Decimal("0")
        for t, total in rows:
            if t == "income":
                income = total or Decimal("0")
            elif t == "expense":
                expense = total or Decimal("0")
        if real:
            income = deflate_to_today(income, m.year, m.month, today)
            expense = deflate_to_today(expense, m.year, m.month, today)
        points.append(MonthlyPoint(m.year, m.month, income, expense))
    return points


@dataclass
class CategoryTotal:
    category_id: int | None
    name: str
    color: str
    total: Decimal


def category_breakdown(
    db: Session, user_id: int, year: int, month: int, kind: str = "expense"
) -> list[CategoryTotal]:
    start = date(year, month, 1)
    end = add_months(start, 1)
    rows = db.execute(
        select(Category.id, Category.name, Category.color, func.sum(Transaction.amount))
        .join(Category, Category.id == Transaction.category_id)
        .where(
            Transaction.user_id == user_id,
            Transaction.type == kind,
            Transaction.date >= start,
            Transaction.date < end,
            Transaction.transfer_group_id.is_(None),
            Transaction.installment_count.is_(None),
            Transaction.card_payment_id.is_(None),
        )
        .group_by(Category.id, Category.name, Category.color)
        .order_by(func.sum(Transaction.amount).desc())
    ).all()
    return [CategoryTotal(cid, name, color, total) for cid, name, color, total in rows]
