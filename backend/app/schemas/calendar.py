import datetime
from decimal import Decimal

from pydantic import BaseModel


class CalendarEventResponse(BaseModel):
    date: datetime.date
    type: str
    label: str
    amount: Decimal | None
    category_color: str | None
