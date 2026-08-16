from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base

ASSET_TYPES = ("gold", "usd", "eur", "bitcoin")


class Investment(Base):
    """Kullanıcının takip ettiği bir varlık türü (örn. altın, USD, Bitcoin).

    Miktar/ortalama maliyet kolonu YOK — InvestmentTransaction kayıtlarından
    hesaplanır (Account bakiyesi/Goal ile aynı "kayıtlardan hesapla" kararı).
    """

    __tablename__ = "investments"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    asset_type: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
