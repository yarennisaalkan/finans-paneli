from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import DateTime, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class PriceCache(Base):
    """Dış API'lerden çekilen son fiyatları tutar (kullanıcıdan bağımsız,

    tüm kullanıcılar aynı piyasa fiyatını paylaşır). API çağrısı başarısız
    olursa buradaki son değer fallback olarak kullanılır.
    """

    __tablename__ = "price_cache"

    asset_type: Mapped[str] = mapped_column(String(20), primary_key=True)
    price_try: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
