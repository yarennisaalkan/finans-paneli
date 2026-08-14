import calendar
from datetime import date


def add_months(d: date, months: int) -> date:
    """Ay ekler; ayın son gününü aşan durumları son güne kırpar (31 Ocak + 1 ay = 28/29 Şubat)."""
    month_index = d.month - 1 + months
    year = d.year + month_index // 12
    month = month_index % 12 + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(d.day, last_day))
