"""Yerel geliştirme için gerçekçi demo veri seti oluşturur.

test@example.com kullanıcısı için 6 aylık gelir/gider geçmişi, taksitli bir
kart harcaması (geçmişten başlayan, bazı taksitleri zaten geçmiş), bir kart
ödemesi ve birkaç tekrarlayan işlem ekler. Idempotent DEĞİLDİR — tekrar
çalıştırmadan önce DB'yi sıfırlamak (finans.db sil + alembic upgrade head)
önerilir, aksi halde veriler ikilenir.

Çalıştırma: venv/Scripts/python scripts/seed_demo.py
"""

import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.auth.security import hash_password  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.models.account import Account  # noqa: E402
from app.models.budget import Budget  # noqa: E402
from app.models.card import Card  # noqa: E402
from app.models.card_payment import CardPayment  # noqa: E402
from app.models.category import Category  # noqa: E402
from app.models.goal import Goal  # noqa: E402
from app.models.goal_contribution import GoalContribution  # noqa: E402
from app.models.recurring_transaction import RecurringTransaction  # noqa: E402
from app.models.subscription import Subscription  # noqa: E402
from app.models.transaction import Transaction  # noqa: E402
from app.models.user import User  # noqa: E402
from app.services.card_statement import advance_due_date, due_date_for_purchase  # noqa: E402
from app.services.seed import seed_predefined_categories  # noqa: E402

db = SessionLocal()

# ── Kullanıcı ──
user = db.query(User).filter_by(email="test@example.com").first()
if user is None:
    user = User(email="test@example.com", hashed_password=hash_password("sifre1234"))
    db.add(user)
    db.commit()
    db.refresh(user)
    print("Kullanıcı oluşturuldu: test@example.com / sifre1234")
else:
    print("Kullanıcı zaten var, üzerine ekleniyor.")

# ── Kategoriler (predefined) ──
seed_predefined_categories(db)
cat = {
    c.slug: c
    for c in db.query(Category).filter(Category.user_id.is_(None)).all()
}

# ── Hesaplar ──
vadesiz = Account(
    user_id=user.id, name="Vadesiz", type="vadesiz", starting_balance=Decimal("8000")
)
birikim = Account(
    user_id=user.id, name="Birikim", type="birikim", starting_balance=Decimal("25000")
)
db.add_all([vadesiz, birikim])
db.commit()
db.refresh(vadesiz)
db.refresh(birikim)

# ── 6 aylık düzenli gelir/gider (Mart-Ağustos 2026) ──
months = [(2026, 3), (2026, 4), (2026, 5), (2026, 6), (2026, 7), (2026, 8)]
for y, m in months:
    db.add(Transaction(
        user_id=user.id, account_id=vadesiz.id, category_id=cat["maas"].id,
        type="income", amount=Decimal("32000"), date=date(y, m, 1), note="Maaş",
    ))
    db.add(Transaction(
        user_id=user.id, account_id=vadesiz.id, category_id=cat["kira"].id,
        type="expense", amount=Decimal("12000"), date=date(y, m, 5), note="Kira",
    ))
    db.add(Transaction(
        user_id=user.id, account_id=vadesiz.id, category_id=cat["market"].id,
        type="expense", amount=Decimal("850.50"), date=date(y, m, 10), merchant="Migros",
    ))
    db.add(Transaction(
        user_id=user.id, account_id=vadesiz.id, category_id=cat["market"].id,
        type="expense", amount=Decimal("620.00"), date=date(y, m, 22), merchant="BIM",
    ))
    db.add(Transaction(
        user_id=user.id, account_id=vadesiz.id, category_id=cat["fatura"].id,
        type="expense", amount=Decimal("450.00"), date=date(y, m, 15), note="Elektrik + Su",
    ))
    db.add(Transaction(
        user_id=user.id, account_id=vadesiz.id, category_id=cat["yemek"].id,
        type="expense", amount=Decimal("380.00"), date=date(y, m, 18), merchant="Yemeksepeti",
    ))
    db.add(Transaction(
        user_id=user.id, account_id=vadesiz.id, category_id=cat["ulasim"].id,
        type="expense", amount=Decimal("300.00"), date=date(y, m, 20), note="İstanbulkart dolum",
    ))

# Düzensiz gelirler
db.add(Transaction(
    user_id=user.id, account_id=birikim.id, category_id=cat["freelance"].id,
    type="income", amount=Decimal("6500"), date=date(2026, 5, 12), note="Freelance proje",
))
db.add(Transaction(
    user_id=user.id, account_id=birikim.id, category_id=cat["freelance"].id,
    type="income", amount=Decimal("4200"), date=date(2026, 7, 20), note="Freelance proje",
))
db.add(Transaction(
    user_id=user.id, account_id=birikim.id, category_id=cat["faiz"].id,
    type="income", amount=Decimal("310.25"), date=date(2026, 6, 1), note="Vadeli faiz",
))
db.commit()

# ── Kart: geçmişten başlayan taksitli harcama ──
card = Card(
    user_id=user.id, name="Bonus Kart", credit_limit=Decimal("25000"),
    statement_day=20, due_day=5,
)
db.add(card)
db.commit()
db.refresh(card)

purchase_date = date(2026, 4, 10)
total = Decimal("9600")
count = 12
first_due = due_date_for_purchase(purchase_date, card.statement_day, card.due_day)
per = (total / count).quantize(Decimal("0.01"))
remainder = total - per * count

parent = Transaction(
    user_id=user.id, card_id=card.id, category_id=cat["ev"].id, type="expense",
    amount=total, date=purchase_date, note="Buzdolabı", installment_count=count,
)
db.add(parent)
db.flush()
for i in range(1, count + 1):
    amount = per + remainder if i == count else per
    db.add(Transaction(
        user_id=user.id, card_id=card.id, category_id=cat["ev"].id, type="expense",
        amount=amount, date=advance_due_date(first_due, i - 1),
        note=f"Buzdolabı ({i}/{count})",
        installment_parent_id=parent.id, installment_no=i,
    ))

# Tek çekim, yakın tarihli kart harcaması
db.add(Transaction(
    user_id=user.id, card_id=card.id, category_id=cat["yemek"].id, type="expense",
    amount=Decimal("410.00"), date=date(2026, 8, 8), merchant="Starbucks",
))
db.commit()

# Kısmi kart ödemesi (borcun bir kısmı kapatılmış)
payment = CardPayment(
    user_id=user.id, card_id=card.id, account_id=vadesiz.id,
    amount=Decimal("800.00"), date=date(2026, 7, 5),
)
db.add(payment)
db.flush()
db.add(Transaction(
    user_id=user.id, account_id=vadesiz.id, type="expense", amount=Decimal("800.00"),
    date=date(2026, 7, 5), note=f"{card.name} kart ödemesi", card_payment_id=payment.id,
))
db.commit()

# ── Tekrarlayan işlemler ──
db.add(RecurringTransaction(
    user_id=user.id, account_id=birikim.id, category_id=cat["kira-geliri"].id,
    type="income", amount=Decimal("7500"), frequency="monthly",
    next_due_date=date(2026, 9, 1), note="Daire kira geliri",
))
db.commit()

# ── Bütçeler ──
db.add(Budget(
    user_id=user.id, category_id=cat["market"].id,
    monthly_limit=Decimal("1000"), rollover_enabled=False,
))
db.add(Budget(
    user_id=user.id, category_id=cat["kira"].id,
    monthly_limit=Decimal("15000"), rollover_enabled=False,
))
db.add(Budget(
    user_id=user.id, category_id=cat["yemek"].id,
    monthly_limit=Decimal("2000"), rollover_enabled=True,
))
db.commit()

# ── Finansal hedef ──
goal = Goal(user_id=user.id, name="Tatil fonu", target_amount=Decimal("50000"), linked_account_id=birikim.id)
db.add(goal)
db.commit()
db.refresh(goal)
db.add(GoalContribution(goal_id=goal.id, amount=Decimal("8000"), date=date(2026, 4, 14), note="İlk birikim"))
db.add(GoalContribution(goal_id=goal.id, amount=Decimal("8000"), date=date(2026, 8, 14), note="Ağustos"))
db.commit()

# ── Abonelikler ──
# Netflix: geçmişten başlıyor, ilk açılışta cron birkaç ay fatura keser
db.add(Subscription(
    user_id=user.id, name="Netflix", amount=Decimal("149.99"), billing_cycle="monthly",
    next_billing_date=date(2026, 5, 1), account_id=vadesiz.id, category_id=cat["abonelik"].id,
))
# Spotify: kartla ödeniyor
db.add(Subscription(
    user_id=user.id, name="Spotify", amount=Decimal("59.99"), billing_cycle="monthly",
    next_billing_date=date(2026, 6, 14), card_id=card.id, category_id=cat["abonelik"].id,
))
# Disney+: deneme süresinde, yakında ücretli olacak
db.add(Subscription(
    user_id=user.id, name="Disney+", amount=Decimal("89.99"), billing_cycle="monthly",
    next_billing_date=date(2026, 8, 21), trial_end_date=date(2026, 8, 21),
    account_id=vadesiz.id, category_id=cat["abonelik"].id,
))
db.commit()
db.close()

print(
    "Seed tamamlandı: 2 hesap, 6 ay gelir/gider, 1 kart (12 taksitli + tek çekim + kısmi ödeme), "
    "1 tekrarlayan işlem, 3 bütçe (aşım/uyarı/rollover), 1 finansal hedef, 3 abonelik (biri deneme süresinde)."
)
