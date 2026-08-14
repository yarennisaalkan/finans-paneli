from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.budget import Budget
from app.models.category import Category
from app.models.user import User
from app.schemas.budget import BudgetCreate, BudgetResponse, BudgetUpdate
from app.services.budget import budget_status

router = APIRouter(prefix="/api/budgets", tags=["budgets"])


def _get_owned_budget(db: Session, user: User, budget_id: int) -> Budget:
    budget = db.get(Budget, budget_id)
    if budget is None or budget.user_id != user.id:
        raise HTTPException(status_code=404, detail="Bütçe bulunamadı")
    return budget


def _to_response(db: Session, budget: Budget, category: Category) -> BudgetResponse:
    status_ = budget_status(db, budget)
    return BudgetResponse(
        id=budget.id,
        category_id=budget.category_id,
        category_name=category.name,
        category_color=category.color,
        monthly_limit=budget.monthly_limit,
        rollover_enabled=budget.rollover_enabled,
        spent=status_.spent,
        rollover_amount=status_.rollover_amount,
        effective_limit=status_.effective_limit,
        progress_ratio=status_.progress_ratio,
        state=status_.state,
    )


@router.get("", response_model=list[BudgetResponse])
def list_budgets(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[BudgetResponse]:
    rows = db.execute(
        select(Budget, Category)
        .join(Category, Budget.category_id == Category.id)
        .where(Budget.user_id == user.id)
        .order_by(Category.name)
    ).all()
    return [_to_response(db, budget, category) for budget, category in rows]


@router.post("", response_model=BudgetResponse, status_code=status.HTTP_201_CREATED)
def create_budget(
    data: BudgetCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> BudgetResponse:
    category = db.get(Category, data.category_id)
    if category is None or (
        category.user_id is not None and category.user_id != user.id
    ):
        raise HTTPException(status_code=404, detail="Kategori bulunamadı")
    if category.kind != "expense":
        raise HTTPException(status_code=400, detail="Bütçe yalnızca gider kategorilerine tanımlanabilir")

    existing = db.execute(
        select(Budget).where(Budget.user_id == user.id, Budget.category_id == data.category_id)
    ).scalar_one_or_none()
    if existing is not None:
        raise HTTPException(status_code=400, detail="Bu kategori için zaten bir bütçe var")

    budget = Budget(
        user_id=user.id,
        category_id=data.category_id,
        monthly_limit=data.monthly_limit,
        rollover_enabled=data.rollover_enabled,
    )
    db.add(budget)
    db.commit()
    db.refresh(budget)
    return _to_response(db, budget, category)


@router.put("/{budget_id}", response_model=BudgetResponse)
def update_budget(
    budget_id: int,
    data: BudgetUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> BudgetResponse:
    budget = _get_owned_budget(db, user, budget_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(budget, key, value)
    db.commit()
    db.refresh(budget)
    category = db.get(Category, budget.category_id)
    return _to_response(db, budget, category)


@router.delete("/{budget_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_budget(
    budget_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    budget = _get_owned_budget(db, user, budget_id)
    db.delete(budget)
    db.commit()
    return None
