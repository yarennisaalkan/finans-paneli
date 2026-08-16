"""Ağırlıklı ortalama maliyet + gerçekleşen/kağıt üstü kâr-zarar hesaplamaları.

Yöntem: weighted-average-cost. Her satışta o ana kadarki ortalama maliyet
üzerinden gerçekleşen k/z hesaplanır ve maliyet tabanından düşülür; kalan
miktarın ortalama maliyeti değişmez (yeni alımlar dışında). FIFO/LIFO değil.
"""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

_CENT = Decimal("0.01")


def _round(value: Decimal) -> Decimal:
    return value.quantize(_CENT, rounding=ROUND_HALF_UP)

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.investment import Investment
from app.models.investment_transaction import InvestmentTransaction


@dataclass
class InvestmentStatus:
    quantity: Decimal
    avg_cost: Decimal
    current_price: Decimal
    market_value: Decimal
    unrealized_pnl: Decimal
    realized_pnl: Decimal


def compute_status(
    db: Session, investment: Investment, current_price: Decimal
) -> InvestmentStatus:
    transactions = db.execute(
        select(InvestmentTransaction)
        .where(InvestmentTransaction.investment_id == investment.id)
        .order_by(InvestmentTransaction.date, InvestmentTransaction.id)
    ).scalars().all()

    quantity = Decimal("0")
    cost_basis = Decimal("0")  # kalan miktarın toplam maliyeti
    realized_pnl = Decimal("0")

    for tx in transactions:
        if tx.type == "buy":
            quantity += tx.quantity
            cost_basis += tx.quantity * tx.price_per_unit
        else:  # sell
            if quantity > 0:
                avg_cost_before = cost_basis / quantity
                sell_qty = min(tx.quantity, quantity)  # elde olandan fazlası satılamaz varsayımı
                realized_pnl += (tx.price_per_unit - avg_cost_before) * sell_qty
                cost_basis -= avg_cost_before * sell_qty
                quantity -= sell_qty

    avg_cost = (cost_basis / quantity) if quantity > 0 else Decimal("0")
    market_value = quantity * current_price
    unrealized_pnl = quantity * (current_price - avg_cost) if quantity > 0 else Decimal("0")

    return InvestmentStatus(
        quantity=quantity,
        avg_cost=_round(avg_cost),
        current_price=current_price,
        market_value=_round(market_value),
        unrealized_pnl=_round(unrealized_pnl),
        realized_pnl=_round(realized_pnl),
    )
