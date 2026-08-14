"""Abonelik yenileme günü geldiğinde otomatik Transaction oluşturur.

RecurringTransaction'daki catch-up mantığıyla aynı: next_billing_date bugün
veya geçmişse, geride kalan tüm dönemler tek tek işlenir.
"""

from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models.subscription import Subscription
from app.models.transaction import Transaction
from app.services.date_utils import add_months


def _advance(next_billing_date: date, billing_cycle: str) -> date:
    months = 1 if billing_cycle == "monthly" else 12
    return add_months(next_billing_date, months)


def process_due_subscriptions(db: Session, today: date | None = None) -> int:
    today = today or date.today()
    created = 0

    subs = db.execute(
        select(Subscription).where(
            Subscription.is_active.is_(True),
            Subscription.next_billing_date <= today,
        )
    ).scalars().all()

    for sub in subs:
        while sub.next_billing_date <= today:
            db.add(
                Transaction(
                    user_id=sub.user_id,
                    account_id=sub.account_id,
                    card_id=sub.card_id,
                    category_id=sub.category_id,
                    type="expense",
                    amount=sub.amount,
                    date=sub.next_billing_date,
                    note=sub.name,
                    merchant=sub.name,
                )
            )
            created += 1
            sub.next_billing_date = _advance(sub.next_billing_date, sub.billing_cycle)

    db.commit()
    return created


def run_due_subscriptions_job() -> None:
    """APScheduler tarafından çağrılır — kendi DB session'ını açar."""
    db = SessionLocal()
    try:
        process_due_subscriptions(db)
    finally:
        db.close()
