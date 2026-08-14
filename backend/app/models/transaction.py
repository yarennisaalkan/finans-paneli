from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.models.category import Category


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    # Tam olarak biri dolu olmalı: hesap hareketi (account_id) ya da kart hareketi (card_id)
    account_id: Mapped[int | None] = mapped_column(
        ForeignKey("accounts.id"), nullable=True, index=True
    )
    card_id: Mapped[int | None] = mapped_column(
        ForeignKey("cards.id"), nullable=True, index=True
    )
    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id"), nullable=True
    )
    type: Mapped[str] = mapped_column(String(10))  # income | expense
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2))
    date: Mapped[date] = mapped_column(Date, index=True)
    note: Mapped[str | None] = mapped_column(String(255), nullable=True)
    # Kategorizasyon için ham metin (örn. "MIGROS ATASEHIR")
    merchant: Mapped[str | None] = mapped_column(String(255), nullable=True)
    # Transfer çiftini bağlar; NULL = normal gelir/gider, dolu = transfer bacağı
    transfer_group_id: Mapped[str | None] = mapped_column(
        String(36), nullable=True, index=True
    )
    # Taksit: parent = installment_count dolu + installment_parent_id NULL (görüntüleme amaçlı,
    # toplam tutarı taşır, harcama/bakiye toplamlarından hariç tutulur — bkz. services/balance.py).
    # child = installment_parent_id dolu + installment_no dolu (gerçek harcama satırı).
    installment_parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("transactions.id"), nullable=True, index=True
    )
    installment_no: Mapped[int | None] = mapped_column(Integer, nullable=True)
    installment_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # Bu satır bir kart ödemesiyse dolu — gerçek gider değil, borç kapamadır
    # (transfer gibi), gelir/gider toplamlarından hariç tutulur.
    card_payment_id: Mapped[int | None] = mapped_column(
        ForeignKey("card_payments.id"), nullable=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    # Response'ta kategori bilgisini taşımak için — küçük tablo, joined yükle
    category: Mapped[Category | None] = relationship(lazy="joined")
