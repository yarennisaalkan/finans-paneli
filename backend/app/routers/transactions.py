import uuid
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.account import Account
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.category import CategoryResponse
from app.schemas.transaction import (
    TransactionCreate,
    TransactionResponse,
    TransactionUpdate,
    TransferCreate,
)
from app.services.categorization import auto_category_id
from app.services.category_colors import get_color_overrides

router = APIRouter(prefix="/api/transactions", tags=["transactions"])


def _assert_account_owned(db: Session, user: User, account_id: int) -> None:
    account = db.get(Account, account_id)
    if account is None or account.user_id != user.id:
        raise HTTPException(status_code=404, detail="Hesap bulunamadı")


def _assert_category_valid(db: Session, user: User, category_id: int) -> None:
    category = db.get(Category, category_id)
    # Sistem geneli (user_id NULL) veya kullanıcının kendi kategorisi olmalı
    if category is None or (
        category.user_id is not None and category.user_id != user.id
    ):
        raise HTTPException(status_code=404, detail="Kategori bulunamadı")


def _to_response(tx: Transaction, overrides: dict[int, str]) -> TransactionResponse:
    category = None
    if tx.category is not None:
        category = CategoryResponse(
            id=tx.category.id,
            slug=tx.category.slug,
            name=tx.category.name,
            kind=tx.category.kind,
            color=overrides.get(tx.category.id, tx.category.color),
            default_color=tx.category.color,
            is_custom=tx.category.is_custom,
        )
    return TransactionResponse(
        id=tx.id,
        account_id=tx.account_id,
        card_id=tx.card_id,
        category_id=tx.category_id,
        category=category,
        type=tx.type,
        amount=tx.amount,
        date=tx.date,
        note=tx.note,
        merchant=tx.merchant,
        transfer_group_id=tx.transfer_group_id,
        installment_parent_id=tx.installment_parent_id,
        installment_no=tx.installment_no,
        installment_count=tx.installment_count,
        card_payment_id=tx.card_payment_id,
    )


@router.get("", response_model=list[TransactionResponse])
def list_transactions(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    account_id: int | None = None,
    category_id: int | None = None,
    type: str | None = None,
    search: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    exclude_transfers: bool = False,
) -> list[TransactionResponse]:
    query = select(Transaction).where(Transaction.user_id == user.id)

    if account_id is not None:
        query = query.where(Transaction.account_id == account_id)
    if category_id is not None:
        query = query.where(Transaction.category_id == category_id)
    if type is not None:
        query = query.where(Transaction.type == type)
    if search:
        like = f"%{search}%"
        query = query.where(
            or_(Transaction.note.ilike(like), Transaction.merchant.ilike(like))
        )
    if date_from is not None:
        query = query.where(Transaction.date >= date_from)
    if date_to is not None:
        query = query.where(Transaction.date <= date_to)
    if exclude_transfers:
        query = query.where(Transaction.transfer_group_id.is_(None))

    query = query.order_by(Transaction.date.desc(), Transaction.id.desc())
    transactions = db.execute(query).scalars().all()
    overrides = get_color_overrides(db, user.id)
    return [_to_response(t, overrides) for t in transactions]


@router.post("", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
def create_transaction(
    data: TransactionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> TransactionResponse:
    _assert_account_owned(db, user, data.account_id)

    category_id = data.category_id
    if category_id is not None:
        _assert_category_valid(db, user, category_id)
    else:
        category_id = auto_category_id(db, data.type, data.merchant, data.note)

    transaction = Transaction(
        user_id=user.id,
        account_id=data.account_id,
        category_id=category_id,
        type=data.type,
        amount=data.amount,
        date=data.date,
        note=data.note,
        merchant=data.merchant,
    )
    db.add(transaction)
    db.commit()
    db.refresh(transaction)
    return _to_response(transaction, get_color_overrides(db, user.id))


@router.post(
    "/transfer",
    response_model=list[TransactionResponse],
    status_code=status.HTTP_201_CREATED,
)
def create_transfer(
    data: TransferCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[TransactionResponse]:
    if data.from_account_id == data.to_account_id:
        raise HTTPException(status_code=400, detail="Kaynak ve hedef hesap aynı olamaz")
    _assert_account_owned(db, user, data.from_account_id)
    _assert_account_owned(db, user, data.to_account_id)

    # Transfer = kaynak hesapta gider + hedef hesapta gelir, ortak group_id (Karar A)
    group_id = str(uuid.uuid4())
    outgoing = Transaction(
        user_id=user.id,
        account_id=data.from_account_id,
        type="expense",
        amount=data.amount,
        date=data.date,
        note=data.note,
        transfer_group_id=group_id,
    )
    incoming = Transaction(
        user_id=user.id,
        account_id=data.to_account_id,
        type="income",
        amount=data.amount,
        date=data.date,
        note=data.note,
        transfer_group_id=group_id,
    )
    db.add_all([outgoing, incoming])
    db.commit()
    db.refresh(outgoing)
    db.refresh(incoming)
    overrides = get_color_overrides(db, user.id)
    return [_to_response(outgoing, overrides), _to_response(incoming, overrides)]


@router.put("/{transaction_id}", response_model=TransactionResponse)
def update_transaction(
    transaction_id: int,
    data: TransactionUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> TransactionResponse:
    transaction = db.get(Transaction, transaction_id)
    if transaction is None or transaction.user_id != user.id:
        raise HTTPException(status_code=404, detail="İşlem bulunamadı")

    updates = data.model_dump(exclude_unset=True)
    if "account_id" in updates:
        _assert_account_owned(db, user, updates["account_id"])
    if updates.get("category_id") is not None:
        _assert_category_valid(db, user, updates["category_id"])

    for key, value in updates.items():
        setattr(transaction, key, value)
    db.commit()
    db.refresh(transaction)
    return _to_response(transaction, get_color_overrides(db, user.id))


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    transaction_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    transaction = db.get(Transaction, transaction_id)
    if transaction is None or transaction.user_id != user.id:
        raise HTTPException(status_code=404, detail="İşlem bulunamadı")
    db.delete(transaction)
    db.commit()
    return None
