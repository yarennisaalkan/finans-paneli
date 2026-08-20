"""Günlük bildirim/email senkronizasyonu — kullanıcı uygulamayı açmasa bile

abonelik yenileme / bütçe aşımı email'leri zamanında gitsin diye. Aynı
`sync_notifications` fonksiyonu `GET /api/notifications` isteğinde de
çalışıyor (idempotent, ref_key ile), bu cron sadece uygulamayı hiç açmayan
kullanıcılar için bir güvence.
"""

from sqlalchemy import select

from app.db import SessionLocal
from app.models.user import User
from app.services.notifications import sync_notifications


def run_notification_sync_job() -> None:
    db = SessionLocal()
    try:
        user_ids = db.execute(select(User.id)).scalars().all()
        for user_id in user_ids:
            sync_notifications(db, user_id)
    finally:
        db.close()
