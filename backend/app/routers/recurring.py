from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.jobs.recurring import process_due_recurring
from app.models.account import Account
from app.models.recurring_transaction import RecurringTransaction
from app.models.user import User
from app.schemas.recurring import RecurringCreate, RecurringResponse, RecurringUpdate

router = APIRouter(prefix="/api/recurring", tags=["recurring"])


def _assert_account_owned(db: Session, user: User, account_id: int) -> None:
    account = db.get(Account, account_id)
    if account is None or account.user_id != user.id:
        raise HTTPException(status_code=404, detail="Hesap bulunamadı")


def _get_owned(db: Session, user: User, rec_id: int) -> RecurringTransaction:
    rec = db.get(RecurringTransaction, rec_id)
    if rec is None or rec.user_id != user.id:
        raise HTTPException(status_code=404, detail="Tekrarlayan işlem bulunamadı")
    return rec


@router.get("", response_model=list[RecurringResponse])
def list_recurring(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[RecurringTransaction]:
    return list(
        db.execute(
            select(RecurringTransaction)
            .where(RecurringTransaction.user_id == user.id)
            .order_by(RecurringTransaction.next_due_date)
        ).scalars().all()
    )


@router.post("", response_model=RecurringResponse, status_code=status.HTTP_201_CREATED)
def create_recurring(
    data: RecurringCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> RecurringTransaction:
    _assert_account_owned(db, user, data.account_id)
    rec = RecurringTransaction(
        user_id=user.id,
        account_id=data.account_id,
        category_id=data.category_id,
        type=data.type,
        amount=data.amount,
        frequency=data.frequency,
        next_due_date=data.next_due_date,
        note=data.note,
        merchant=data.merchant,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return rec


@router.put("/{rec_id}", response_model=RecurringResponse)
def update_recurring(
    rec_id: int,
    data: RecurringUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> RecurringTransaction:
    rec = _get_owned(db, user, rec_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(rec, key, value)
    db.commit()
    db.refresh(rec)
    return rec


@router.delete("/{rec_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recurring(
    rec_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    rec = _get_owned(db, user, rec_id)
    db.delete(rec)
    db.commit()
    return None


@router.post("/run-due", status_code=status.HTTP_200_OK)
def run_due_now(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> dict[str, int]:
    """Due olan tekrarlayanları hemen işler (manuel tetikleme / test için)."""
    created = process_due_recurring(db)
    return {"created": created}
