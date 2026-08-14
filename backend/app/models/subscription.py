from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

BILLING_CYCLES = ("monthly", "yearly")


class Subscription(Base):
    __tablename__ = "subscriptions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str] = mapped_column(String(100))
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    billing_cycle: Mapped[str] = mapped_column(String(10))  # monthly | yearly
    next_billing_date: Mapped[date] = mapped_column(Date, index=True)
    # Deneme süresi bitiş tarihi — doluysa ve gelecekteyse "N gün sonra ücretli olacak" uyarısı
    trial_end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    # Tam olarak biri dolu: hangi hesaptan/karttan ödeniyor (Transaction ile aynı kısıt)
    account_id: Mapped[int | None] = mapped_column(
        ForeignKey("accounts.id"), nullable=True
    )
    card_id: Mapped[int | None] = mapped_column(ForeignKey("cards.id"), nullable=True)
    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id"), nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
