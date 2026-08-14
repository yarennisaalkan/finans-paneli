from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.card import Card
from app.models.card_payment import CardPayment
from app.models.transaction import Transaction


def card_debt(db: Session, card: Card) -> Decimal:
    """Kartın güncel borcu = harcamalar (taksit parent'ları hariç) - ödemeler.

    installment_count IS NOT NULL olan satırlar parent'tır (sadece
    görüntüleme amaçlı, gerçek para hareketi child satırlarda).
    """
    spent = db.execute(
        select(func.sum(Transaction.amount)).where(
            Transaction.card_id == card.id,
            Transaction.installment_count.is_(None),
        )
    ).scalar_one() or Decimal("0")

    paid = db.execute(
        select(func.sum(CardPayment.amount)).where(CardPayment.card_id == card.id)
    ).scalar_one() or Decimal("0")

    return spent - paid


def available_limit(db: Session, card: Card) -> Decimal:
    return card.credit_limit - card_debt(db, card)
