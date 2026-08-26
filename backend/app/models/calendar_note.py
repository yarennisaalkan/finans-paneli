import datetime
from datetime import datetime as dt, timezone

from sqlalchemy import Date, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class CalendarNote(Base):
    """Kullanıcının takvimde bir güne eklediği serbest not/hatırlatıcı.

    Otomatik event'lerden (taksit, abonelik, tekrarlayan işlem, hedef) farklı
    olarak tamamen kullanıcı tarafından oluşturulur ve silinebilir.
    """

    __tablename__ = "calendar_notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    date: Mapped[datetime.date] = mapped_column(Date, index=True)
    title: Mapped[str] = mapped_column(String(200))
    color: Mapped[str] = mapped_column(String(7))
    created_at: Mapped[dt] = mapped_column(
        DateTime(timezone=True), default=lambda: dt.now(timezone.utc)
    )
