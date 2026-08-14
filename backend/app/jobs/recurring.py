"""Tekrarlayan işlemler için tarih matematiği ve günlük işleme mantığı."""

from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import SessionLocal
from app.models.recurring_transaction import RecurringTransaction
from app.models.transaction import Transaction
from app.services.date_utils import add_months as _add_months


def advance_date(d: date, frequency: str) -> date:
    if frequency == "daily":
        return d + timedelta(days=1)
    if frequency == "weekly":
        return d + timedelta(weeks=1)
    if frequency == "monthly":
        return _add_months(d, 1)
    if frequency == "yearly":
        return _add_months(d, 12)
    raise ValueError(f"Bilinmeyen frekans: {frequency}")


def process_due_recurring(db: Session, today: date | None = None) -> int:
    """next_due_date'i bugün veya geçmiş olan aktif kayıtları Transaction'a çevirir.

    Bir kayıt birden çok periyot geride kalmışsa hepsini yakalar (catch-up).
    Kaç transaction üretildiğini döndürür.
    """
    today = today or date.today()
    created = 0

    recurrings = db.execute(
        select(RecurringTransaction).where(
            RecurringTransaction.active.is_(True),
            RecurringTransaction.next_due_date <= today,
        )
    ).scalars().all()

    for rec in recurrings:
        # Geride kalan tüm periyotları tek tek üret
        while rec.active and rec.next_due_date <= today:
            db.add(
                Transaction(
                    user_id=rec.user_id,
                    account_id=rec.account_id,
                    category_id=rec.category_id,
                    type=rec.type,
                    amount=rec.amount,
                    date=rec.next_due_date,
                    note=rec.note,
                    merchant=rec.merchant,
                )
            )
            created += 1
            rec.next_due_date = advance_date(rec.next_due_date, rec.frequency)

    db.commit()
    return created


def run_due_recurring_job() -> None:
    """APScheduler tarafından çağrılır — kendi DB session'ını açar."""
    db = SessionLocal()
    try:
        process_due_recurring(db)
    finally:
        db.close()
