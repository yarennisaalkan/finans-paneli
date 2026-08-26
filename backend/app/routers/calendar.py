import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.user import User
from app.schemas.calendar import CalendarEventResponse
from app.services.calendar_events import get_events_in_range

router = APIRouter(prefix="/api/calendar", tags=["calendar"])


@router.get("/events", response_model=list[CalendarEventResponse])
def calendar_events(
    date_from: datetime.date = Query(...),
    date_to: datetime.date = Query(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[CalendarEventResponse]:
    return [
        CalendarEventResponse(
            date=e.date, type=e.type, label=e.label, amount=e.amount, category_color=e.category_color
        )
        for e in get_events_in_range(db, user.id, date_from, date_to)
    ]
