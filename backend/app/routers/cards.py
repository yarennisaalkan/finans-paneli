from decimal import ROUND_HALF_UP, Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.account import Account
from app.models.card import Card
from app.models.card_payment import CardPayment
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.card import (
    CardCreate,
    CardPaymentCreate,
    CardPaymentResponse,
    CardResponse,
    CardTransactionCreate,
    CardUpdate,
)
from app.schemas.transaction import TransactionResponse
from app.services.card import card_debt
from app.services.card_statement import advance_due_date, due_date_for_purchase
from app.services.categorization import auto_category_id

router = APIRouter(prefix="/api/cards", tags=["cards"])


def _get_owned_card(db: Session, user: User, card_id: int) -> Card:
    card = db.get(Card, card_id)
    if card is None or card.user_id != user.id:
        raise HTTPException(status_code=404, detail="Kart bulunamadı")
    return card


def _to_response(db: Session, card: Card) -> CardResponse:
    debt = card_debt(db, card)
    return CardResponse(
        id=card.id,
        name=card.name,
        credit_limit=card.credit_limit,
        statement_day=card.statement_day,
        due_day=card.due_day,
        current_debt=debt,
        available_limit=card.credit_limit - debt,
    )


@router.get("", response_model=list[CardResponse])
def list_cards(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[CardResponse]:
    cards = db.execute(
        select(Card).where(Card.user_id == user.id).order_by(Card.created_at)
    ).scalars().all()
    return [_to_response(db, c) for c in cards]


@router.post("", response_model=CardResponse, status_code=status.HTTP_201_CREATED)
def create_card(
    data: CardCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> CardResponse:
    card = Card(
        user_id=user.id,
        name=data.name,
        credit_limit=data.credit_limit,
        statement_day=data.statement_day,
        due_day=data.due_day,
    )
    db.add(card)
    db.commit()
    db.refresh(card)
    return _to_response(db, card)


@router.put("/{card_id}", response_model=CardResponse)
def update_card(
    card_id: int,
    data: CardUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> CardResponse:
    card = _get_owned_card(db, user, card_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(card, key, value)
    db.commit()
    db.refresh(card)
    return _to_response(db, card)


@router.delete("/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_card(
    card_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    card = _get_owned_card(db, user, card_id)
    db.execute(delete(Transaction).where(Transaction.card_id == card.id))
    db.execute(delete(CardPayment).where(CardPayment.card_id == card.id))
    db.delete(card)
    db.commit()
    return None


@router.get("/{card_id}/transactions", response_model=list[TransactionResponse])
def list_card_transactions(
    card_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    include_parents: bool = False,
) -> list[Transaction]:
    _get_owned_card(db, user, card_id)
    query = select(Transaction).where(Transaction.card_id == card_id)
    if not include_parents:
        query = query.where(Transaction.installment_count.is_(None))
    query = query.order_by(Transaction.date.desc(), Transaction.id.desc())
    return list(db.execute(query).scalars().all())


@router.post(
    "/{card_id}/transactions",
    response_model=list[TransactionResponse],
    status_code=status.HTTP_201_CREATED,
)
def create_card_transaction(
    card_id: int,
    data: CardTransactionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[Transaction]:
    card = _get_owned_card(db, user, card_id)

    category_id = data.category_id
    if category_id is not None:
        category = db.get(Category, category_id)
        if category is None or (
            category.user_id is not None and category.user_id != user.id
        ):
            raise HTTPException(status_code=404, detail="Kategori bulunamadı")
    else:
        category_id = auto_category_id(db, "expense", data.merchant, data.note)

    count = data.installment_count
    if count is None or count == 1:
        # Tek çekim — tek satır, kart harcaması olarak işaretlenir
        tx = Transaction(
            user_id=user.id,
            card_id=card.id,
            category_id=category_id,
            type="expense",
            amount=data.amount,
            date=data.date,
            note=data.note,
            merchant=data.merchant,
        )
        db.add(tx)
        db.commit()
        db.refresh(tx)
        return [tx]

    # Taksitli: parent (görüntüleme amaçlı, toplam tutar) + N child (gerçek harcama satırları)
    parent = Transaction(
        user_id=user.id,
        card_id=card.id,
        category_id=category_id,
        type="expense",
        amount=data.amount,
        date=data.date,
        note=data.note,
        merchant=data.merchant,
        installment_count=count,
    )
    db.add(parent)
    db.flush()  # parent.id lazım

    # Kuruş kaybı olmasın: son taksit kalanı üstlenir
    base_amount = (data.amount / count).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    remainder = data.amount - base_amount * count

    first_due = due_date_for_purchase(data.date, card.statement_day, card.due_day)
    base_note = data.note or data.merchant or ""

    children: list[Transaction] = []
    for i in range(1, count + 1):
        amount = base_amount + remainder if i == count else base_amount
        child = Transaction(
            user_id=user.id,
            card_id=card.id,
            category_id=category_id,
            type="expense",
            amount=amount,
            date=advance_due_date(first_due, i - 1),
            note=f"{base_note} ({i}/{count})".strip(),
            merchant=data.merchant,
            installment_parent_id=parent.id,
            installment_no=i,
        )
        db.add(child)
        children.append(child)

    db.commit()
    db.refresh(parent)
    for c in children:
        db.refresh(c)
    return [parent, *children]


@router.post(
    "/{card_id}/payments",
    response_model=CardPaymentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_card_payment(
    card_id: int,
    data: CardPaymentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> CardPayment:
    card = _get_owned_card(db, user, card_id)

    account = db.get(Account, data.account_id)
    if account is None or account.user_id != user.id:
        raise HTTPException(status_code=404, detail="Hesap bulunamadı")

    payment = CardPayment(
        user_id=user.id,
        card_id=card.id,
        account_id=account.id,
        amount=data.amount,
        date=data.date,
    )
    db.add(payment)
    db.flush()  # payment.id lazım

    # Hesaptan gider: kart ödemesi hesabın bakiyesini düşürür. Bu bir "gerçek"
    # gider değil (borç kapama) — card_payment_id ile işaretlenip Giderler
    # toplamlarından hariç tutulur (transfer_group_id ile aynı mantık).
    db.add(
        Transaction(
            user_id=user.id,
            account_id=account.id,
            type="expense",
            amount=data.amount,
            date=data.date,
            note=f"{card.name} kart ödemesi",
            card_payment_id=payment.id,
        )
    )
    db.commit()
    db.refresh(payment)
    return payment
