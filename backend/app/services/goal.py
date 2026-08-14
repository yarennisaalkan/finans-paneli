"""Hedef ilerlemesi ve tahmini bitiş tarihi hesaplamaları."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.goal import Goal
from app.models.goal_contribution import GoalContribution
from app.services.date_utils import add_months


def current_amount(db: Session, goal: Goal) -> Decimal:
    total = db.execute(
        select(func.sum(GoalContribution.amount)).where(
            GoalContribution.goal_id == goal.id
        )
    ).scalar_one()
    return total or Decimal("0")


def _months_since_first_contribution(db: Session, goal: Goal, today: date) -> int:
    first_date = db.execute(
        select(func.min(GoalContribution.date)).where(
            GoalContribution.goal_id == goal.id
        )
    ).scalar_one()
    if first_date is None:
        return 0
    months = (today.year - first_date.year) * 12 + (today.month - first_date.month)
    return max(months, 1)  # en az 1 ay — ilk aydan hemen sonra bölme hatası olmasın


@dataclass
class GoalStatus:
    current_amount: Decimal
    progress_ratio: Decimal  # 0-1 arası, tamamlanmışsa >1 olabilir
    remaining_amount: Decimal
    estimated_completion_date: date | None  # None = tahmin edilemez (hız <= 0 veya veri yok)


def goal_status(db: Session, goal: Goal, today: date | None = None) -> GoalStatus:
    today = today or date.today()
    amount = current_amount(db, goal)
    remaining = goal.target_amount - amount
    ratio = (amount / goal.target_amount) if goal.target_amount > 0 else Decimal("0")

    estimated_date: date | None = None
    if remaining > 0:
        months = _months_since_first_contribution(db, goal, today)
        monthly_rate = amount / months if months > 0 else Decimal("0")
        if monthly_rate > 0:
            months_needed = remaining / monthly_rate
            # ay bazında yukarı yuvarla (kısmi ay da bir ay sayılır)
            months_to_add = int(months_needed) + (1 if months_needed % 1 > 0 else 0)
            estimated_date = add_months(today, months_to_add)

    return GoalStatus(
        current_amount=amount,
        progress_ratio=ratio,
        remaining_amount=remaining,
        estimated_completion_date=estimated_date,
    )
