"""Kullanıcının kategori renk override'larını tek yerden okuma — GET /api/categories,

işlem listeleri, raporlar ve takvim olayları gibi kategori rengi gösteren her
endpoint bunu kullanır, böylece "her yerde tutarlı renk" ilkesi tek bir
kaynaktan besleniyor (design-tokens.md).
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.category import Category
from app.models.user_category_color import UserCategoryColor


def get_color_overrides(db: Session, user_id: int) -> dict[int, str]:
    return {
        row.category_id: row.color
        for row in db.execute(
            select(UserCategoryColor).where(UserCategoryColor.user_id == user_id)
        ).scalars().all()
    }


def effective_color(overrides: dict[int, str], category: Category | None) -> str | None:
    if category is None:
        return None
    return overrides.get(category.id, category.color)
