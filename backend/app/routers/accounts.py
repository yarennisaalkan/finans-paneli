from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.account import Account
from app.models.recurring_transaction import RecurringTransaction
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.account import AccountCreate, AccountResponse, AccountUpdate
from app.services.balance import account_balance, balances_for_user

router = APIRouter(prefix="/api/accounts", tags=["accounts"])


def _get_owned_account(db: Session, user: User, account_id: int) -> Account:
    account = db.get(Account, account_id)
    if account is None or account.user_id != user.id:
        raise HTTPException(status_code=404, detail="Hesap bulunamadı")
    return account


def _to_response(account: Account, balance) -> AccountResponse:
    return AccountResponse(
        id=account.id,
        name=account.name,
        type=account.type,
        starting_balance=account.starting_balance,
        currency=account.currency,
        balance=balance,
    )


@router.get("", response_model=list[AccountResponse])
def list_accounts(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[AccountResponse]:
    accounts = db.execute(
        select(Account).where(Account.user_id == user.id).order_by(Account.created_at)
    ).scalars().all()
    balances = balances_for_user(db, user.id)
    return [_to_response(acc, balances.get(acc.id, acc.starting_balance)) for acc in accounts]


@router.post("", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def create_account(
    data: AccountCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AccountResponse:
    account = Account(
        user_id=user.id,
        name=data.name,
        type=data.type,
        starting_balance=data.starting_balance,
        currency=data.currency,
    )
    db.add(account)
    db.commit()
    db.refresh(account)
    return _to_response(account, account.starting_balance)


@router.get("/{account_id}", response_model=AccountResponse)
def get_account(
    account_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AccountResponse:
    account = _get_owned_account(db, user, account_id)
    return _to_response(account, account_balance(db, account))


@router.put("/{account_id}", response_model=AccountResponse)
def update_account(
    account_id: int,
    data: AccountUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> AccountResponse:
    account = _get_owned_account(db, user, account_id)
    updates = data.model_dump(exclude_unset=True)
    for key, value in updates.items():
        setattr(account, key, value)
    db.commit()
    db.refresh(account)
    return _to_response(account, account_balance(db, account))


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(
    account_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    account = _get_owned_account(db, user, account_id)
    # SQLite FK zorlamadığı için bağımlı kayıtları elle sil (öksüz transaction kalmasın)
    db.execute(delete(Transaction).where(Transaction.account_id == account.id))
    db.execute(
        delete(RecurringTransaction).where(
            RecurringTransaction.account_id == account.id
        )
    )
    db.delete(account)
    db.commit()
    return None
