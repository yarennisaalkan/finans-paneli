import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.calendar_note import CalendarNote
from app.models.user import User
from app.schemas.calendar_note import CalendarNoteCreate, CalendarNoteResponse

router = APIRouter(prefix="/api/calendar-notes", tags=["calendar-notes"])


@router.get("", response_model=list[CalendarNoteResponse])
def list_calendar_notes(
    date_from: datetime.date = Query(...),
    date_to: datetime.date = Query(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[CalendarNote]:
    return list(
        db.execute(
            select(CalendarNote).where(
                and_(
                    CalendarNote.user_id == user.id,
                    CalendarNote.date >= date_from,
                    CalendarNote.date <= date_to,
                )
            )
        )
        .scalars()
        .all()
    )


@router.post("", response_model=CalendarNoteResponse, status_code=status.HTTP_201_CREATED)
def create_calendar_note(
    data: CalendarNoteCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> CalendarNote:
    note = CalendarNote(user_id=user.id, date=data.date, title=data.title, color=data.color)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_calendar_note(
    note_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    note = db.get(CalendarNote, note_id)
    if note is None or note.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not bulunamadı")
    db.delete(note)
    db.commit()
