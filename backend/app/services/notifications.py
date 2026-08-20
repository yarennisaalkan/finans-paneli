"""Kural tabanlı bildirim üretimi — bütçe aşımı, yaklaşan ödeme, deneme sonu,

hedef tamamlanma, abonelik yenileme. Her `sync_notifications` çağrısında
(liste isteğinde VEYA günlük cron'dan) tetiklenen koşullar taranır, `ref_key`
ile daha önce üretilmiş olay tekrar eklenmez (idempotent). `EMAIL_TYPES`'taki
tipler yeni oluşturulduğunda ayrıca email gönderilir (bkz. services/email.py
— SMTP yapılandırılmamışsa konsola loglanır, uygulamayı bloklamaz).
"""

from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.budget import Budget
from app.models.category import Category
from app.models.goal import Goal
from app.models.notification import Notification
from app.models.subscription import Subscription
from app.models.user import User
from app.services.budget import budget_status
from app.services.dashboard import get_upcoming_payments
from app.services.email import send_email
from app.services.goal import goal_status

UPCOMING_PAYMENT_WINDOW_DAYS = 7
TRIAL_ENDING_WINDOW_DAYS = 7
SUBSCRIPTION_RENEWAL_EMAIL_DAYS = 3

# Bu tiplerden biri yeni oluşturulduğunda in-app bildirimin yanında email de gider
EMAIL_TYPES = {"budget_exceeded", "subscription_renewal"}


def sync_notifications(db: Session, user_id: int, today: date | None = None) -> None:
    today = today or date.today()
    existing_keys = set(
        db.execute(
            select(Notification.ref_key).where(Notification.user_id == user_id)
        ).scalars().all()
    )
    to_add: list[Notification] = []

    # 1. Bütçe aşımı (bu ay)
    budgets = db.execute(select(Budget).where(Budget.user_id == user_id)).scalars().all()
    for b in budgets:
        st = budget_status(db, b, today)
        if st.state != "danger":
            continue
        key = f"budget:{b.id}:{today.year}-{today.month:02d}"
        if key in existing_keys:
            continue
        category = db.get(Category, b.category_id)
        to_add.append(
            Notification(
                user_id=user_id,
                type="budget_exceeded",
                title="Bütçe aşıldı",
                message=(
                    f"{category.name if category else 'Kategori'} bütçesi bu ay aşıldı "
                    f"({st.spent:.2f} / {st.effective_limit:.2f} ₺)"
                ),
                ref_key=key,
                date=today,
            )
        )

    # 2. Yaklaşan ödemeler (7 gün içinde)
    for p in get_upcoming_payments(db, user_id, today, horizon_days=UPCOMING_PAYMENT_WINDOW_DAYS):
        key = f"payment:{p.source}:{p.label}:{p.date.isoformat()}"
        if key in existing_keys:
            continue
        to_add.append(
            Notification(
                user_id=user_id,
                type="upcoming_payment",
                title="Yaklaşan ödeme",
                message=f"{p.label} — {p.days_until} gün sonra ({p.amount:.2f} ₺)",
                ref_key=key,
                date=today,
            )
        )

    # 3. Deneme süresi bitiyor (7 gün içinde)
    trial_end = today + timedelta(days=TRIAL_ENDING_WINDOW_DAYS)
    subs = db.execute(
        select(Subscription).where(
            Subscription.user_id == user_id,
            Subscription.trial_end_date.is_not(None),
            Subscription.trial_end_date >= today,
            Subscription.trial_end_date <= trial_end,
        )
    ).scalars().all()
    for s in subs:
        key = f"trial:{s.id}:{s.trial_end_date.isoformat()}"
        if key in existing_keys:
            continue
        days = (s.trial_end_date - today).days
        to_add.append(
            Notification(
                user_id=user_id,
                type="trial_ending",
                title="Deneme süresi bitiyor",
                message=f"{s.name} deneme süresi {days} gün sonra bitiyor, ücretli olacak",
                ref_key=key,
                date=today,
            )
        )

    # 4. Hedef tamamlandı
    goals = db.execute(select(Goal).where(Goal.user_id == user_id)).scalars().all()
    for g in goals:
        st = goal_status(db, g, today)
        if st.progress_ratio < Decimal("1"):
            continue
        key = f"goal:{g.id}"
        if key in existing_keys:
            continue
        to_add.append(
            Notification(
                user_id=user_id,
                type="goal_completed",
                title="Hedef tamamlandı!",
                message=f'"{g.name}" hedefine ulaştın.',
                ref_key=key,
                date=today,
            )
        )

    # 5. Abonelik yenilenmeden N gün önce (email'e özel, "yaklaşan ödeme"den
    # bağımsız bir uyarı — kullanıcının özellikle istediği bir bildirim)
    renewal_target = today + timedelta(days=SUBSCRIPTION_RENEWAL_EMAIL_DAYS)
    renewing_subs = db.execute(
        select(Subscription).where(
            Subscription.user_id == user_id,
            Subscription.is_active.is_(True),
            Subscription.next_billing_date == renewal_target,
        )
    ).scalars().all()
    for s in renewing_subs:
        key = f"renewal:{s.id}:{s.next_billing_date.isoformat()}"
        if key in existing_keys:
            continue
        to_add.append(
            Notification(
                user_id=user_id,
                type="subscription_renewal",
                title="Abonelik yenilenecek",
                message=(
                    f"{s.name} {SUBSCRIPTION_RENEWAL_EMAIL_DAYS} gün sonra yenilenecek "
                    f"({s.amount:.2f} ₺)"
                ),
                ref_key=key,
                date=today,
            )
        )

    if to_add:
        db.add_all(to_add)
        db.commit()

        to_email = [n for n in to_add if n.type in EMAIL_TYPES]
        if to_email:
            user = db.get(User, user_id)
            if user is not None:
                for n in to_email:
                    send_email(user.email, n.title, n.message)
