"""İşlemleri CSV olarak dışa aktarma (Ayarlar sayfası)."""

import csv
import io

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.account import Account
from app.models.card import Card
from app.models.transaction import Transaction

HEADER = ["Tarih", "Hesap/Kart", "Kategori", "Açıklama", "Tür", "Tutar"]


def export_transactions_csv(db: Session, user_id: int) -> str:
    accounts = {a.id: a.name for a in db.execute(select(Account).where(Account.user_id == user_id)).scalars()}
    cards = {c.id: c.name for c in db.execute(select(Card).where(Card.user_id == user_id)).scalars()}

    transactions = db.execute(
        select(Transaction)
        .where(Transaction.user_id == user_id)
        .order_by(Transaction.date.desc(), Transaction.id.desc())
    ).scalars().all()

    buffer = io.StringIO()
    writer = csv.writer(buffer, delimiter=";")
    writer.writerow(HEADER)
    for t in transactions:
        source = accounts.get(t.account_id) if t.account_id else cards.get(t.card_id, "—")
        writer.writerow(
            [
                t.date.isoformat(),
                source or "—",
                t.category.name if t.category else "—",
                t.note or t.merchant or "",
                "Gelir" if t.type == "income" else "Gider",
                str(t.amount).replace(".", ","),
            ]
        )
    return buffer.getvalue()
