from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, ForeignKey, Numeric
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Budget(Base):
    """Kategori bazlı aylık harcama bütçesi. Ay bazlı ayrı kayıt YOK — tek

    kayıt her ay için tekrar eder, o ayki harcama runtime'da hesaplanır
    (bkz. services/budget.py), Account bakiyesindeki "her istekte hesapla"
    kararıyla tutarlı.
    """

    __tablename__ = "budgets"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), index=True)
    monthly_limit: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    # Açıksa, bir önceki ayın harcanmayan kısmı bu ayın limitine eklenir
    rollover_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
