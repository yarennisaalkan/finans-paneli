from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Goal(Base):
    """Finansal hedef. `current_amount` kolonu YOK — GoalContribution

    kayıtlarının toplamından hesaplanır (Account bakiyesiyle aynı
    "her istekte hesapla" mantığı). `linked_account_id` yalnızca
    görüntüleme amaçlıdır, bakiyeyi otomatik yansıtmaz (bkz. PLAN.md karar 4).
    """

    __tablename__ = "goals"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str] = mapped_column(String(100))
    target_amount: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    linked_account_id: Mapped[int | None] = mapped_column(
        ForeignKey("accounts.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
