from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class UserCategoryColor(Base):
    """Kullanıcının bir kategori için seçtiği özel renk — varsayılan (Category.color)

    üzerine yazar. Kayıt yoksa varsayılan renk kullanılır (bkz.
    routers/categories.py — GET /api/categories bu tabloyu otomatik uygular,
    böylece uygulamanın hiçbir yerinde ek kod gerekmeden her yerde tutarlı
    görünür: dashboard, takvim, raporlar, işlem listeleri).
    """

    __tablename__ = "user_category_colors"
    __table_args__ = (UniqueConstraint("user_id", "category_id", name="uq_user_category_color"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), index=True)
    color: Mapped[str] = mapped_column(String(7))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
