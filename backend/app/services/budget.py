"""Bütçe hesaplamaları: bu ayki harcama, rollover, aşım durumu.

Budget kaydı ay bazlı değil — her ay için "o anki" durum runtime'da
hesaplanır (Account bakiyesindeki "her istekte hesapla" kararıyla tutarlı).
"""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.budget import Budget
from app.models.transaction import Transaction
from app.services.date_utils import add_months

# Aşım eşikleri
WARNING_THRESHOLD = Decimal("0.8")  # %80 üzeri sarı
DANGER_THRESHOLD = Decimal("1.0")  # %100 üzeri kırmızı


def _month_spent(db: Session, user_id: int, category_id: int, year: int, month: int) -> Decimal:
    """Belirtilen kategori + ayda yapılan gerçek harcama (transfer/taksit-parent/kart-ödemesi hariç)."""
    start = date(year, month, 1)
    end = add_months(start, 1)
    total = db.execute(
        select(func.sum(Transaction.amount)).where(
            Transaction.user_id == user_id,
            Transaction.category_id == category_id,
            Transaction.type == "expense",
            Transaction.date >= start,
            Transaction.date < end,
            Transaction.transfer_group_id.is_(None),
            Transaction.installment_count.is_(None),
            Transaction.card_payment_id.is_(None),
        )
    ).scalar_one()
    return total or Decimal("0")


@dataclass
class BudgetStatus:
    spent: Decimal
    monthly_limit: Decimal
    rollover_amount: Decimal
    effective_limit: Decimal
    progress_ratio: Decimal  # spent / effective_limit, sınırsız (aşımda >1 olabilir)
    state: str  # "normal" | "warning" | "danger"


def budget_status(db: Session, budget: Budget, today: date | None = None) -> BudgetStatus:
    today = today or date.today()
    spent = _month_spent(db, budget.user_id, budget.category_id, today.year, today.month)

    rollover_amount = Decimal("0")
    if budget.rollover_enabled:
        prev = add_months(date(today.year, today.month, 1), -1)
        prev_spent = _month_spent(db, budget.user_id, budget.category_id, prev.year, prev.month)
        rollover_amount = max(Decimal("0"), budget.monthly_limit - prev_spent)

    effective_limit = budget.monthly_limit + rollover_amount
    ratio = (spent / effective_limit) if effective_limit > 0 else Decimal("0")

    if ratio >= DANGER_THRESHOLD:
        state = "danger"
    elif ratio >= WARNING_THRESHOLD:
        state = "warning"
    else:
        state = "normal"

    return BudgetStatus(
        spent=spent,
        monthly_limit=budget.monthly_limit,
        rollover_amount=rollover_amount,
        effective_limit=effective_limit,
        progress_ratio=ratio,
        state=state,
    )
