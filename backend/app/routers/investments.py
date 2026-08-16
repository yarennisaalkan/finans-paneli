from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.account import Account
from app.models.category import Category
from app.models.investment import ASSET_TYPES, Investment
from app.models.investment_transaction import InvestmentTransaction
from app.models.price_cache import PriceCache
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.investment import (
    ASSET_LABELS,
    InvestmentCreate,
    InvestmentResponse,
    InvestmentTransactionCreate,
    InvestmentTransactionResponse,
    PriceInfo,
)
from app.services.investment import compute_status
from app.services.prices import current_prices, get_cached_price

router = APIRouter(prefix="/api/investments", tags=["investments"])


def _get_owned_investment(db: Session, user: User, inv_id: int) -> Investment:
    inv = db.get(Investment, inv_id)
    if inv is None or inv.user_id != user.id:
        raise HTTPException(status_code=404, detail="Yatırım bulunamadı")
    return inv


def _to_response(db: Session, inv: Investment, price: Decimal) -> InvestmentResponse:
    st = compute_status(db, inv, price)
    return InvestmentResponse(
        id=inv.id,
        asset_type=inv.asset_type,
        asset_label=ASSET_LABELS.get(inv.asset_type, inv.asset_type),
        quantity=st.quantity,
        avg_cost=st.avg_cost,
        current_price=st.current_price,
        market_value=st.market_value,
        unrealized_pnl=st.unrealized_pnl,
        realized_pnl=st.realized_pnl,
    )


@router.get("/prices", response_model=list[PriceInfo])
def list_current_prices(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[PriceInfo]:
    """Kullanıcı henüz eklemese bile tüm varlıkların güncel (cache'teki) fiyatı."""
    rows = {row.asset_type: row for row in db.execute(select(PriceCache)).scalars().all()}
    return [
        PriceInfo(
            asset_type=asset_type,
            asset_label=ASSET_LABELS.get(asset_type, asset_type),
            price_try=rows[asset_type].price_try if asset_type in rows else Decimal("0"),
            fetched_at=rows[asset_type].fetched_at if asset_type in rows else None,
        )
        for asset_type in ASSET_TYPES
    ]


@router.get("", response_model=list[InvestmentResponse])
def list_investments(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> list[InvestmentResponse]:
    investments = db.execute(
        select(Investment).where(Investment.user_id == user.id).order_by(Investment.created_at)
    ).scalars().all()
    prices = current_prices(db)
    return [_to_response(db, inv, prices.get(inv.asset_type, 0)) for inv in investments]


@router.post("", response_model=InvestmentResponse, status_code=status.HTTP_201_CREATED)
def create_investment(
    data: InvestmentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> InvestmentResponse:
    existing = db.execute(
        select(Investment).where(
            Investment.user_id == user.id, Investment.asset_type == data.asset_type
        )
    ).scalar_one_or_none()
    if existing is not None:
        raise HTTPException(status_code=400, detail="Bu varlık için zaten bir kayıt var")

    inv = Investment(user_id=user.id, asset_type=data.asset_type)
    db.add(inv)
    db.commit()
    db.refresh(inv)
    price = get_cached_price(db, inv.asset_type) or 0
    return _to_response(db, inv, price)


@router.delete("/{inv_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_investment(
    inv_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    inv = _get_owned_investment(db, user, inv_id)
    tx_ids = [
        row[0]
        for row in db.execute(
            select(InvestmentTransaction.transaction_id).where(
                InvestmentTransaction.investment_id == inv.id,
                InvestmentTransaction.transaction_id.is_not(None),
            )
        ).all()
    ]
    db.query(InvestmentTransaction).filter(InvestmentTransaction.investment_id == inv.id).delete()
    if tx_ids:
        db.query(Transaction).filter(Transaction.id.in_(tx_ids)).delete(synchronize_session=False)
    db.delete(inv)
    db.commit()
    return None


def _investment_category_id(db: Session, tx_type: str) -> int | None:
    slug = "yatirim" if tx_type == "buy" else "yatirim-geliri"
    category = db.execute(
        select(Category).where(Category.slug == slug, Category.user_id.is_(None))
    ).scalar_one_or_none()
    return category.id if category is not None else None


@router.post(
    "/{inv_id}/transactions",
    response_model=InvestmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_investment_transaction(
    inv_id: int,
    data: InvestmentTransactionCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> InvestmentResponse:
    inv = _get_owned_investment(db, user, inv_id)

    account = db.get(Account, data.account_id)
    if account is None or account.user_id != user.id:
        raise HTTPException(status_code=404, detail="Hesap bulunamadı")

    if data.type == "sell":
        price = get_cached_price(db, inv.asset_type) or 0
        current_status = compute_status(db, inv, price)
        if data.quantity > current_status.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Elinizdeki miktar ({current_status.quantity}) satılmak istenenden az",
            )

    # Alım = hesaptan gider, satım = hesaba gelir — gerçek para hareketi,
    # Gelirler/Giderler/İşlemler'de otomatik görünür.
    asset_label = ASSET_LABELS.get(inv.asset_type, inv.asset_type)
    total_amount = data.quantity * data.price_per_unit
    tx = Transaction(
        user_id=user.id,
        account_id=account.id,
        category_id=_investment_category_id(db, data.type),
        type="expense" if data.type == "buy" else "income",
        amount=total_amount,
        date=data.date,
        note=f"{asset_label} {'alım' if data.type == 'buy' else 'satım'} ({data.quantity} adet)",
    )
    db.add(tx)
    db.flush()  # tx.id lazım

    db.add(
        InvestmentTransaction(
            investment_id=inv.id,
            type=data.type,
            quantity=data.quantity,
            price_per_unit=data.price_per_unit,
            date=data.date,
            account_id=account.id,
            transaction_id=tx.id,
        )
    )
    db.commit()

    price = get_cached_price(db, inv.asset_type) or 0
    return _to_response(db, inv, price)


@router.get("/{inv_id}/transactions", response_model=list[InvestmentTransactionResponse])
def list_investment_transactions(
    inv_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[InvestmentTransaction]:
    inv = _get_owned_investment(db, user, inv_id)
    return list(
        db.execute(
            select(InvestmentTransaction)
            .where(InvestmentTransaction.investment_id == inv.id)
            .order_by(InvestmentTransaction.date.desc())
        ).scalars().all()
    )
