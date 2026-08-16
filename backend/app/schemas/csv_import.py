import datetime
from decimal import Decimal

from pydantic import BaseModel


class SniffResponse(BaseModel):
    headers: list[str]
    row_count: int
    suggested_date_col: int | None
    suggested_desc_col: int | None
    suggested_amount_col: int | None
    sample_rows: list[list[str]]


class DraftTransactionResponse(BaseModel):
    row_index: int
    date: datetime.date | None
    description: str
    amount: Decimal | None
    type: str
    category_id: int | None
    category_name: str | None
    error: str | None
    is_duplicate: bool


class ConfirmDraftInput(BaseModel):
    date: datetime.date
    description: str
    amount: Decimal
    type: str
    category_id: int | None = None


class ConfirmImportRequest(BaseModel):
    account_id: int
    drafts: list[ConfirmDraftInput]


class ConfirmImportResponse(BaseModel):
    imported_count: int
