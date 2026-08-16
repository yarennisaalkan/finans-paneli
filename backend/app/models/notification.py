from datetime import date, datetime, timezone

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

NOTIFICATION_TYPES = ("budget_exceeded", "upcoming_payment", "trial_ending", "goal_completed")


class Notification(Base):
    """Bildirim satırı. Kural tabanlı üretilir (bkz. services/notifications.py) —

    `ref_key` bir olayı benzersiz tanımlar (örn. "budget:3:2026-08"); aynı
    olay için tekrar tekrar satır üretilmesin diye `sync_notifications`
    çağrısında bu anahtar kontrol edilir (idempotent üretim).
    """

    __tablename__ = "notifications"
    __table_args__ = (UniqueConstraint("user_id", "ref_key", name="uq_notifications_user_ref"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    type: Mapped[str] = mapped_column(String(30))
    title: Mapped[str] = mapped_column(String(200))
    message: Mapped[str] = mapped_column(String(500))
    ref_key: Mapped[str] = mapped_column(String(150))
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    date: Mapped[date] = mapped_column(Date, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
