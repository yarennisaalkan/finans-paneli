"""Takvim için "gelecek olay" listesi — henüz Transaction'a dönüşmemiş

abonelik yenilemeleri, tekrarlayan işlemler ve hedef tahmini bitiş tarihleri.
(Taksit çocukları zaten Transaction olarak önceden oluşturulduğu için ayrıca
işlenmez — normal işlem listesinde geliyorlar.)

Tarih aralığı bazlı (ay bazlı değil) — takvim ızgarası komşu ayın dolgu
günlerini de gösterdiği için (bkz. frontend gridDateRange), events de aynı
aralığı kapsamalı, yoksa ayın ilk/son haftasındaki komşu-ay günlerinde olay
görünmez.
"""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.goal import Goal
from app.models.recurring_transaction import RecurringTransaction
from app.models.subscription import Subscription
from app.services.category_colors import get_color_overrides
from app.services.goal import goal_status


@dataclass
class CalendarEvent:
    date: date
    type: str  # subscription | recurring | goal_estimate
    label: str
    amount: Decimal | None
    category_color: str | None


def get_events_in_range(db: Session, user_id: int, start: date, end: date) -> list[CalendarEvent]:
    """[start, end] aralığındaki (iki uç dahil) olaylar."""
    events: list[CalendarEvent] = []

    categories = {c.id: c for c in db.execute(select(Category)).scalars().all()}
    overrides = get_color_overrides(db, user_id)

    subs = db.execute(
        select(Subscription).where(
            Subscription.user_id == user_id,
            Subscription.is_active.is_(True),
            Subscription.next_billing_date >= start,
            Subscription.next_billing_date <= end,
        )
    ).scalars().all()
    for s in subs:
        cat = categories.get(s.category_id) if s.category_id else None
        events.append(
            CalendarEvent(
                date=s.next_billing_date,
                type="subscription",
                label=f"{s.name} yenilenecek",
                amount=s.amount,
                category_color=overrides.get(cat.id, cat.color) if cat else None,
            )
        )

    recs = db.execute(
        select(RecurringTransaction).where(
            RecurringTransaction.user_id == user_id,
            RecurringTransaction.active.is_(True),
            RecurringTransaction.next_due_date >= start,
            RecurringTransaction.next_due_date <= end,
        )
    ).scalars().all()
    for r in recs:
        cat = categories.get(r.category_id) if r.category_id else None
        events.append(
            CalendarEvent(
                date=r.next_due_date,
                type="recurring",
                label=r.note or "Tekrarlayan işlem",
                amount=r.amount,
                category_color=overrides.get(cat.id, cat.color) if cat else None,
            )
        )

    goals = db.execute(select(Goal).where(Goal.user_id == user_id)).scalars().all()
    today = date.today()
    for g in goals:
        st = goal_status(db, g, today)
        if st.estimated_completion_date and start <= st.estimated_completion_date <= end:
            events.append(
                CalendarEvent(
                    date=st.estimated_completion_date,
                    type="goal_estimate",
                    label=f'"{g.name}" tahmini hedef tarihi',
                    amount=None,
                    category_color=None,
                )
            )

    return events
