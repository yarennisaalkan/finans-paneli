from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.category import Category
from app.models.user import User
from app.schemas.category import CategoryCreate, CategoryResponse
from app.services.slug import slugify

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.get("", response_model=list[CategoryResponse])
def list_categories(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[Category]:
    # Sistem geneli (user_id NULL) + kullanıcının kendi kategorileri
    return list(
        db.execute(
            select(Category)
            .where(or_(Category.user_id.is_(None), Category.user_id == user.id))
            .order_by(Category.is_custom, Category.name)
        ).scalars().all()
    )


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    data: CategoryCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> Category:
    category = Category(
        user_id=user.id,
        slug=slugify(data.name),
        name=data.name,
        kind=data.kind,
        color=data.color,
        is_custom=True,
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    category = db.get(Category, category_id)
    # Sadece kullanıcının kendi custom kategorisi silinebilir
    if category is None or category.user_id != user.id:
        raise HTTPException(status_code=404, detail="Kategori bulunamadı")
    db.delete(category)
    db.commit()
    return None
