from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.account import Account
from app.models.card import Card
from app.models.category import Category
from app.models.subscription import Subscription
from app.models.user import User
from app.schemas.subscription import (
    SubscriptionCreate,
    SubscriptionResponse,
    SubscriptionUpdate,
)
from app.services.subscription import annual_cost, trial_days_remaining

router = APIRouter(prefix="/api/subscriptions", tags=["subscriptions"])


def _get_owned_subscription(db: Session, user: User, sub_id: int) -> Subscription:
    sub = db.get(Subscription, sub_id)
    if sub is None or sub.user_id != user.id:
        raise HTTPException(status_code=404, detail="Abonelik bulunamadı")
    return sub


def _assert_payment_source(db: Session, user: User, account_id: int | None, card_id: int | None) -> None:
    if (account_id is None) == (card_id is None):
        raise HTTPException(
            status_code=400, detail="Tam olarak bir hesap veya kart seçilmeli"
        )
    if account_id is not None:
        account = db.get(Account, account_id)
        if account is None or account.user_id != user.id:
            raise HTTPException(status_code=404, detail="Hesap bulunamadı")
    if card_id is not None:
        card = db.get(Card, card_id)
        if card is None or card.user_id != user.id:
            raise HTTPException(status_code=404, detail="Kart bulunamadı")


def _to_response(sub: Subscription) -> SubscriptionResponse:
    return SubscriptionResponse(
        id=sub.id,
        name=sub.name,
        amount=sub.amount,
        billing_cycle=sub.billing_cycle,
        next_billing_date=sub.next_billing_date,
        trial_end_date=sub.trial_end_date,
        account_id=sub.account_id,
        card_id=sub.card_id,
        category_id=sub.category_id,
        is_active=sub.is_active,
        annual_cost=annual_cost(sub),
        trial_days_remaining=trial_days_remaining(sub),
    )


@router.get("", response_model=list[SubscriptionResponse])
def list_subscriptions(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[SubscriptionResponse]:
    subs = db.execute(
        select(Subscription)
        .where(Subscription.user_id == user.id)
        .order_by(Subscription.next_billing_date)
    ).scalars().all()
    return [_to_response(s) for s in subs]


@router.post("", response_model=SubscriptionResponse, status_code=status.HTTP_201_CREATED)
def create_subscription(
    data: SubscriptionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> SubscriptionResponse:
    _assert_payment_source(db, user, data.account_id, data.card_id)

    category_id = data.category_id
    if category_id is not None:
        category = db.get(Category, category_id)
        if category is None or (
            category.user_id is not None and category.user_id != user.id
        ):
            raise HTTPException(status_code=404, detail="Kategori bulunamadı")
    else:
        default_cat = db.execute(
            select(Category).where(Category.slug == "abonelik", Category.user_id.is_(None))
        ).scalar_one_or_none()
        category_id = default_cat.id if default_cat is not None else None

    sub = Subscription(
        user_id=user.id,
        name=data.name,
        amount=data.amount,
        billing_cycle=data.billing_cycle,
        next_billing_date=data.next_billing_date,
        trial_end_date=data.trial_end_date,
        account_id=data.account_id,
        card_id=data.card_id,
        category_id=category_id,
    )
    db.add(sub)
    db.commit()
    db.refresh(sub)
    return _to_response(sub)


@router.put("/{sub_id}", response_model=SubscriptionResponse)
def update_subscription(
    sub_id: int,
    data: SubscriptionUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> SubscriptionResponse:
    sub = _get_owned_subscription(db, user, sub_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(sub, key, value)
    db.commit()
    db.refresh(sub)
    return _to_response(sub)


@router.delete("/{sub_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subscription(
    sub_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    sub = _get_owned_subscription(db, user, sub_id)
    db.delete(sub)
    db.commit()
    return None
