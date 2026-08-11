from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

# Hesap türleri — kredi kartı ayrı Card modeli (Gün 5-6), burada yok
ACCOUNT_TYPES = ("nakit", "vadesiz", "birikim")


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str] = mapped_column(String(100))
    type: Mapped[str] = mapped_column(String(20))
    # Başlangıç bakiyesi — güncel bakiye buna transaction toplamı eklenerek hesaplanır
    starting_balance: Mapped[Decimal] = mapped_column(
        Numeric(14, 2), default=Decimal("0")
    )
    currency: Mapped[str] = mapped_column(String(3), default="TRY")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
