import datetime

from pydantic import BaseModel, Field


class CalendarNoteCreate(BaseModel):
    date: datetime.date
    title: str = Field(min_length=1, max_length=200)
    color: str = Field(pattern=r"^#[0-9A-Fa-f]{6}$")


class CalendarNoteResponse(BaseModel):
    id: int
    date: datetime.date
    title: str
    color: str

    model_config = {"from_attributes": True}
