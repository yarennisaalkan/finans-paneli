"""Abonelik yıllık maliyet ve deneme süresi hesaplamaları."""

from datetime import date
from decimal import Decimal

from app.models.subscription import Subscription


def annual_cost(sub: Subscription) -> Decimal:
    return sub.amount * 12 if sub.billing_cycle == "monthly" else sub.amount


def trial_days_remaining(sub: Subscription, today: date | None = None) -> int | None:
    """Deneme süresi yoksa veya bitmişse None. Bitecekse kalan gün sayısı (0 = bugün biter)."""
    if sub.trial_end_date is None:
        return None
    today = today or date.today()
    remaining = (sub.trial_end_date - today).days
    return remaining if remaining >= 0 else None
