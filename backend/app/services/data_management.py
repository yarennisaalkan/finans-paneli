"""Veri silme (Ayarlar sayfası) — "tüm işlemleri sil" ve "hesabı sıfırla".

Transaction, birçok özelliğin (kart ödemesi, yatırım alım/satımı) altında
yatan tek tablo — bir Transaction'ı silmeden önce ona bağlı CardPayment ve
InvestmentTransaction kayıtlarını da silmek gerekiyor, yoksa "borç"/"yatırım
miktarı" hesapları (CardPayment/InvestmentTransaction tablolarından okunuyor)
öksüz kayıtlarla yanlış sonuç verir.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.card_payment import CardPayment
from app.models.investment_transaction import InvestmentTransaction
from app.models.transaction import Transaction


def delete_all_transactions(db: Session, user_id: int) -> int:
    """Kullanıcının tüm işlem geçmişini siler (hesaplar/kartlar/kategoriler kalır)."""
    tx_ids = list(
        db.execute(select(Transaction.id).where(Transaction.user_id == user_id)).scalars().all()
    )
    if not tx_ids:
        return 0

    db.query(InvestmentTransaction).filter(
        InvestmentTransaction.transaction_id.in_(tx_ids)
    ).delete(synchronize_session=False)

    payment_ids = list(
        db.execute(
            select(Transaction.card_payment_id).where(
                Transaction.id.in_(tx_ids), Transaction.card_payment_id.is_not(None)
            )
        ).scalars().all()
    )

    count = db.query(Transaction).filter(Transaction.id.in_(tx_ids)).delete(synchronize_session=False)

    if payment_ids:
        db.query(CardPayment).filter(CardPayment.id.in_(payment_ids)).delete(synchronize_session=False)

    db.commit()
    return count


def delete_account_transactions(db: Session, user_id: int, account_id: int) -> int:
    """Tek bir hesabın işlem geçmişini siler (hesap kendisi kalır, bakiyesi starting_balance'a döner)."""
    tx_ids = list(
        db.execute(
            select(Transaction.id).where(
                Transaction.user_id == user_id, Transaction.account_id == account_id
            )
        ).scalars().all()
    )
    if not tx_ids:
        return 0

    db.query(InvestmentTransaction).filter(
        InvestmentTransaction.transaction_id.in_(tx_ids)
    ).delete(synchronize_session=False)

    payment_ids = list(
        db.execute(
            select(Transaction.card_payment_id).where(
                Transaction.id.in_(tx_ids), Transaction.card_payment_id.is_not(None)
            )
        ).scalars().all()
    )

    count = db.query(Transaction).filter(Transaction.id.in_(tx_ids)).delete(synchronize_session=False)

    if payment_ids:
        db.query(CardPayment).filter(CardPayment.id.in_(payment_ids)).delete(synchronize_session=False)

    db.commit()
    return count
