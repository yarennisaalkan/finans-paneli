from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    # NULL = sistem geneli (predefined), dolu = kullanıcıya özel kategori
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True, index=True
    )
    slug: Mapped[str] = mapped_column(String(40), index=True)
    name: Mapped[str] = mapped_column(String(60))
    kind: Mapped[str] = mapped_column(String(10))  # income | expense
    color: Mapped[str] = mapped_column(String(7))  # #RRGGBB
    is_custom: Mapped[bool] = mapped_column(Boolean, default=False)

    @property
    def default_color(self) -> str:
        """`color` kolonunun kendisi — CategoryResponse'un her yerde (nested

        embed'ler dahil) sorunsuz serialize olması için. Kullanıcının
        UserCategoryColor override'ı burada YOK; onu ihtiyaç duyan endpoint'ler
        (routers/categories.py, transactions.py) ayrıca uygular.
        """
        return self.color
