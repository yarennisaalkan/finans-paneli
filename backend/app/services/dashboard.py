"""Dashboard KPI'ları, kural tabanlı finansal sağlık skoru, yaklaşan ödemeler.

Sağlık skoru 5 eşit ağırlıklı (0-20 puan) metrikten oluşur — kural tabanlı,
ML değil (basit çözüm > akıllı çözüm):
1. Tasarruf oranı (bu ay)
2. Bütçe uyumu (tanımlı bütçelerin aşılmayan yüzdesi)
3. Likidite (toplam bakiye / son 3 ayın ortalama gideri, ay cinsinden)
4. Borç yükü (toplam kart borcu / toplam kart limiti)
5. Hedef ilerlemesi (hedeflerin ortalama tamamlanma yüzdesi)

Veri yoksa (bütçe/kart/hedef tanımlanmamışsa) o metrik ne ödüllendirilir ne
cezalandırılır — nötr puan (15/20) verilir, tam puan (20) sadece kartlar için
"borç yoksa risk yok" mantığıyla doğal sonuç.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.budget import Budget
from app.models.card import Card
from app.models.goal import Goal
from app.models.recurring_transaction import RecurringTransaction
from app.models.subscription import Subscription
from app.models.transaction import Transaction
from app.services.balance import balances_for_user
from app.services.budget import budget_status
from app.services.card import card_debt
from app.services.date_utils import add_months
from app.services.goal import goal_status


def _month_income_expense(db: Session, user_id: int, year: int, month: int) -> tuple[Decimal, Decimal]:
    start = date(year, month, 1)
    end = add_months(start, 1)
    rows = db.execute(
        select(Transaction.type, func.sum(Transaction.amount))
        .where(
            Transaction.user_id == user_id,
            Transaction.date >= start,
            Transaction.date < end,
            Transaction.transfer_group_id.is_(None),
            Transaction.installment_count.is_(None),
            Transaction.card_payment_id.is_(None),
        )
        .group_by(Transaction.type)
    ).all()
    income = Decimal("0")
    expense = Decimal("0")
    for t, total in rows:
        if t == "income":
            income = total or Decimal("0")
        elif t == "expense":
            expense = total or Decimal("0")
    return income, expense


def _pct_delta(current: Decimal, previous: Decimal) -> Decimal | None:
    if previous == 0:
        return None
    return ((current - previous) / previous) * 100


@dataclass
class HealthMetric:
    key: str
    label: str
    score: Decimal  # 0-20
    detail: str


def _savings_rate_score(income: Decimal, expense: Decimal) -> HealthMetric:
    if income <= 0:
        return HealthMetric("savings_rate", "Tasarruf Oranı", Decimal("0"), "Bu ay gelir kaydı yok")
    rate_pct = (income - expense) / income * 100
    # %0 → 0 puan, %20+ → 20 puan (tam), negatifse 0
    score = max(Decimal("0"), min(Decimal("20"), rate_pct))
    return HealthMetric("savings_rate", "Tasarruf Oranı", score, f"Bu ay %{rate_pct:.0f} tasarruf")


def _budget_score(db: Session, budgets: list[Budget]) -> HealthMetric:
    if not budgets:
        return HealthMetric("budget", "Bütçe Uyumu", Decimal("15"), "Tanımlı bütçe yok")
    compliant = sum(1 for b in budgets if budget_status(db, b).state != "danger")
    ratio = Decimal(compliant) / Decimal(len(budgets))
    return HealthMetric(
        "budget", "Bütçe Uyumu", ratio * 20, f"{compliant}/{len(budgets)} bütçe limit içinde"
    )


def _liquidity_score(total_balance: Decimal, avg_monthly_expense: Decimal) -> HealthMetric:
    if avg_monthly_expense <= 0:
        return HealthMetric("liquidity", "Likidite (Acil Durum Fonu)", Decimal("20"), "Aylık gider kaydı yok")
    months_covered = total_balance / avg_monthly_expense
    score = max(Decimal("0"), min(Decimal("20"), months_covered / Decimal("3") * 20))
    return HealthMetric(
        "liquidity", "Likidite (Acil Durum Fonu)", score, f"{months_covered:.1f} aylık gideri karşılıyor"
    )


def _debt_score(db: Session, cards: list[Card]) -> HealthMetric:
    if not cards:
        return HealthMetric("debt", "Borç Yükü", Decimal("20"), "Kredi kartı yok")
    total_limit = sum((c.credit_limit for c in cards), Decimal("0"))
    if total_limit <= 0:
        return HealthMetric("debt", "Borç Yükü", Decimal("20"), "Kredi kartı yok")
    total_debt = sum((card_debt(db, c) for c in cards), Decimal("0"))
    ratio = max(Decimal("0"), total_debt / total_limit)
    score = max(Decimal("0"), Decimal("20") - min(ratio, Decimal("1")) * 20)
    return HealthMetric("debt", "Borç Yükü", score, f"Limit kullanımı %{(ratio * 100):.0f}")


def _goal_score(db: Session, goals: list[Goal], today: date) -> HealthMetric:
    if not goals:
        return HealthMetric("goals", "Hedef İlerlemesi", Decimal("15"), "Tanımlı hedef yok")
    ratios = [min(Decimal("1"), goal_status(db, g, today).progress_ratio) for g in goals]
    avg = sum(ratios, Decimal("0")) / Decimal(len(ratios))
    return HealthMetric("goals", "Hedef İlerlemesi", avg * 20, f"Ortalama %{(avg * 100):.0f} tamamlandı")


@dataclass
class UpcomingPayment:
    source: str  # recurring | subscription | installment
    label: str
    amount: Decimal
    date: date
    days_until: int


def get_upcoming_payments(
    db: Session, user_id: int, today: date, horizon_days: int = 30
) -> list[UpcomingPayment]:
    end = today + timedelta(days=horizon_days)
    items: list[UpcomingPayment] = []

    for r in db.execute(
        select(RecurringTransaction).where(
            RecurringTransaction.user_id == user_id,
            RecurringTransaction.active.is_(True),
            RecurringTransaction.next_due_date >= today,
            RecurringTransaction.next_due_date <= end,
        )
    ).scalars().all():
        items.append(
            UpcomingPayment(
                "recurring", r.note or "Tekrarlayan işlem", r.amount, r.next_due_date,
                (r.next_due_date - today).days,
            )
        )

    for s in db.execute(
        select(Subscription).where(
            Subscription.user_id == user_id,
            Subscription.is_active.is_(True),
            Subscription.next_billing_date >= today,
            Subscription.next_billing_date <= end,
        )
    ).scalars().all():
        items.append(
            UpcomingPayment(
                "subscription", s.name, s.amount, s.next_billing_date,
                (s.next_billing_date - today).days,
            )
        )

    for t in db.execute(
        select(Transaction).where(
            Transaction.user_id == user_id,
            Transaction.installment_parent_id.is_not(None),
            Transaction.date >= today,
            Transaction.date <= end,
        )
    ).scalars().all():
        items.append(
            UpcomingPayment("installment", t.note or "Taksit", t.amount, t.date, (t.date - today).days)
        )

    items.sort(key=lambda i: i.date)
    return items[:10]


@dataclass
class DashboardSummary:
    total_balance: Decimal
    month_income: Decimal
    month_expense: Decimal
    savings_rate: Decimal
    income_delta_pct: Decimal | None
    expense_delta_pct: Decimal | None
    health_score: int
    health_breakdown: list[HealthMetric]
    upcoming_payments: list[UpcomingPayment]


def get_summary(db: Session, user_id: int, today: date | None = None) -> DashboardSummary:
    today = today or date.today()

    balances = balances_for_user(db, user_id)
    total_balance = sum(balances.values(), Decimal("0"))

    month_income, month_expense = _month_income_expense(db, user_id, today.year, today.month)
    prev = add_months(date(today.year, today.month, 1), -1)
    prev_income, prev_expense = _month_income_expense(db, user_id, prev.year, prev.month)
    savings_rate = ((month_income - month_expense) / month_income * 100) if month_income > 0 else Decimal("0")

    budgets = list(db.execute(select(Budget).where(Budget.user_id == user_id)).scalars().all())
    cards = list(db.execute(select(Card).where(Card.user_id == user_id)).scalars().all())
    goals = list(db.execute(select(Goal).where(Goal.user_id == user_id)).scalars().all())

    # Likidite için son 3 ayın (bu ay dahil) ortalama gideri
    three_month_expenses = []
    for i in range(3):
        m = add_months(date(today.year, today.month, 1), -i)
        _, exp = _month_income_expense(db, user_id, m.year, m.month)
        three_month_expenses.append(exp)
    avg_monthly_expense = sum(three_month_expenses, Decimal("0")) / Decimal("3")

    metrics = [
        _savings_rate_score(month_income, month_expense),
        _budget_score(db, budgets),
        _liquidity_score(total_balance, avg_monthly_expense),
        _debt_score(db, cards),
        _goal_score(db, goals, today),
    ]
    health_score = max(0, min(100, int(round(sum(m.score for m in metrics)))))

    return DashboardSummary(
        total_balance=total_balance,
        month_income=month_income,
        month_expense=month_expense,
        savings_rate=savings_rate,
        income_delta_pct=_pct_delta(month_income, prev_income),
        expense_delta_pct=_pct_delta(month_expense, prev_expense),
        health_score=health_score,
        health_breakdown=metrics,
        upcoming_payments=get_upcoming_payments(db, user_id, today),
    )
