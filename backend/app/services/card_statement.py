"""Kredi kartı ekstre dönemi matematiği.

Ekstre kesim tarihi (statement_day) ile son ödeme tarihi (due_day) farklı
kavramlar: bir harcama hangi ekstreye düşer, o ekstrenin son ödeme tarihi
ne zaman — bunu hesaplar. Taksitli harcamalarda her taksit bir sonraki
ekstre döngüsüne kayar (advance_due_date).
"""

from datetime import date

from app.services.date_utils import add_months


def _month_start(d: date) -> date:
    return date(d.year, d.month, 1)


def due_date_for_purchase(purchase_date: date, statement_day: int, due_day: int) -> date:
    """Bir harcamanın düşeceği ekstrenin son ödeme tarihini hesaplar.

    Kural: harcama günü kesim gününden önce/eşitse o ayın ekstresine düşer,
    sonraysa bir sonraki ayın ekstresine düşer. Son ödeme günü, kesim
    gününden sonraysa aynı ay, önceyse (veya eşitse) bir sonraki ay olur.
    """
    if purchase_date.day <= statement_day:
        statement_month = _month_start(purchase_date)
    else:
        statement_month = add_months(_month_start(purchase_date), 1)

    if due_day > statement_day:
        due_month = statement_month
    else:
        due_month = add_months(statement_month, 1)

    return date(due_month.year, due_month.month, due_day)


def advance_due_date(due_date: date, offset_months: int) -> date:
    """Taksitin N. ayı için son ödeme tarihini hesaplar (1. taksit offset=0)."""
    return add_months(due_date, offset_months)
