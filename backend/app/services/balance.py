from decimal import Decimal

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.account import Account
from app.models.transaction import Transaction

# Bakiye = starting_balance + SUM(income) - SUM(expense)
# Account'ta balance kolonu yok; her istekte transaction'lardan hesaplanır (Karar B).

_signed_amount = func.sum(
    case(
        (Transaction.type == "income", Transaction.amount),
        else_=-Transaction.amount,
    )
)


def account_balance(db: Session, account: Account) -> Decimal:
    """Tek bir hesabın güncel bakiyesi."""
    total = db.execute(
        select(_signed_amount).where(Transaction.account_id == account.id)
    ).scalar_one()
    return account.starting_balance + (total or Decimal("0"))


def balances_for_user(db: Session, user_id: int) -> dict[int, Decimal]:
    """Kullanıcının tüm hesapları için {account_id: bakiye} — tek sorguda."""
    accounts = db.execute(
        select(Account).where(Account.user_id == user_id)
    ).scalars().all()

    sums = dict(
        db.execute(
            select(Transaction.account_id, _signed_amount)
            .where(Transaction.user_id == user_id)
            .group_by(Transaction.account_id)
        ).all()
    )

    return {
        acc.id: acc.starting_balance + (sums.get(acc.id) or Decimal("0"))
        for acc in accounts
    }
