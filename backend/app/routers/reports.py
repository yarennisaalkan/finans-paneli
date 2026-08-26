import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.user import User
from app.schemas.reports import CategoryTotalResponse, MonthlyPointResponse
from app.services.category_colors import get_color_overrides
from app.services.reports import category_breakdown, monthly_series

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/monthly", response_model=list[MonthlyPointResponse])
def monthly(
    months: int = Query(default=6, ge=1, le=24),
    real: bool = Query(default=False),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[MonthlyPointResponse]:
    return [
        MonthlyPointResponse(year=p.year, month=p.month, income=p.income, expense=p.expense)
        for p in monthly_series(db, user.id, months, real=real)
    ]


@router.get("/category-breakdown", response_model=list[CategoryTotalResponse])
def category_breakdown_endpoint(
    year: int | None = Query(default=None),
    month: int | None = Query(default=None),
    kind: str = Query(default="expense", pattern="^(income|expense)$"),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[CategoryTotalResponse]:
    today = datetime.date.today()
    y = year or today.year
    m = month or today.month
    overrides = get_color_overrides(db, user.id)
    return [
        CategoryTotalResponse(
            category_id=c.category_id,
            name=c.name,
            color=overrides.get(c.category_id, c.color) if c.category_id else c.color,
            total=c.total,
        )
        for c in category_breakdown(db, user.id, y, m, kind)
    ]
