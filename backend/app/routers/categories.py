from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.category import Category
from app.models.user import User
from app.models.user_category_color import UserCategoryColor
from app.schemas.category import CategoryColorUpdate, CategoryCreate, CategoryResponse
from app.services.category_colors import get_color_overrides
from app.services.slug import slugify

router = APIRouter(prefix="/api/categories", tags=["categories"])


@router.get("", response_model=list[CategoryResponse])
def list_categories(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[CategoryResponse]:
    # Sistem geneli (user_id NULL) + kullanıcının kendi kategorileri
    categories = db.execute(
        select(Category)
        .where(or_(Category.user_id.is_(None), Category.user_id == user.id))
        .order_by(Category.is_custom, Category.name)
    ).scalars().all()

    overrides = get_color_overrides(db, user.id)

    return [
        CategoryResponse(
            id=c.id,
            slug=c.slug,
            name=c.name,
            kind=c.kind,
            color=overrides.get(c.id, c.color),
            default_color=c.color,
            is_custom=c.is_custom,
        )
        for c in categories
    ]


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    data: CategoryCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> CategoryResponse:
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
    return CategoryResponse(
        id=category.id,
        slug=category.slug,
        name=category.name,
        kind=category.kind,
        color=category.color,
        default_color=category.color,
        is_custom=category.is_custom,
    )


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


def _assert_category_visible(db: Session, user: User, category_id: int) -> Category:
    category = db.get(Category, category_id)
    if category is None or (category.user_id is not None and category.user_id != user.id):
        raise HTTPException(status_code=404, detail="Kategori bulunamadı")
    return category


@router.put("/{category_id}/color", response_model=CategoryResponse)
def set_category_color(
    category_id: int,
    data: CategoryColorUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> CategoryResponse:
    category = _assert_category_visible(db, user, category_id)

    existing = db.execute(
        select(UserCategoryColor).where(
            UserCategoryColor.user_id == user.id, UserCategoryColor.category_id == category_id
        )
    ).scalar_one_or_none()
    if existing is None:
        db.add(UserCategoryColor(user_id=user.id, category_id=category_id, color=data.color))
    else:
        existing.color = data.color
    db.commit()

    return CategoryResponse(
        id=category.id,
        slug=category.slug,
        name=category.name,
        kind=category.kind,
        color=data.color,
        default_color=category.color,
        is_custom=category.is_custom,
    )


@router.delete("/{category_id}/color", response_model=CategoryResponse)
def reset_category_color(
    category_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> CategoryResponse:
    category = _assert_category_visible(db, user, category_id)

    db.query(UserCategoryColor).filter(
        UserCategoryColor.user_id == user.id, UserCategoryColor.category_id == category_id
    ).delete()
    db.commit()

    return CategoryResponse(
        id=category.id,
        slug=category.slug,
        name=category.name,
        kind=category.kind,
        color=category.color,
        default_color=category.color,
        is_custom=category.is_custom,
    )
