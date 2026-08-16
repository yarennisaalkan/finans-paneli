from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.account import Account
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.user import User
from app.schemas.csv_import import (
    ConfirmImportRequest,
    ConfirmImportResponse,
    DraftTransactionResponse,
    SniffResponse,
)
from app.services.categorization import auto_category_id
from app.services.csv_import import build_drafts, mark_duplicates, parse_csv_file

router = APIRouter(prefix="/api/csv-import", tags=["csv-import"])

MAX_PREVIEW_SAMPLE_ROWS = 5


@router.post("/sniff", response_model=SniffResponse)
async def sniff(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
) -> SniffResponse:
    content = await file.read()
    parsed = parse_csv_file(content)
    if not parsed.headers:
        raise HTTPException(status_code=400, detail="CSV boş veya okunamadı")
    return SniffResponse(
        headers=parsed.headers,
        row_count=len(parsed.rows),
        suggested_date_col=parsed.suggested_date_col,
        suggested_desc_col=parsed.suggested_desc_col,
        suggested_amount_col=parsed.suggested_amount_col,
        sample_rows=parsed.rows[:MAX_PREVIEW_SAMPLE_ROWS],
    )


@router.post("/preview", response_model=list[DraftTransactionResponse])
async def preview(
    file: UploadFile = File(...),
    date_col: int = Form(...),
    desc_col: int = Form(...),
    amount_col: int = Form(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> list[DraftTransactionResponse]:
    content = await file.read()
    parsed = parse_csv_file(content)
    if not parsed.headers:
        raise HTTPException(status_code=400, detail="CSV boş veya okunamadı")

    def categorize_fn(description: str, tx_type: str) -> tuple[int | None, str | None]:
        cat_id = auto_category_id(db, tx_type, description, None)
        if cat_id is None:
            return None, None
        category = db.get(Category, cat_id)
        return cat_id, category.name if category else None

    drafts = build_drafts(parsed.rows, date_col, desc_col, amount_col, categorize_fn)

    existing = set(
        db.execute(
            select(Transaction.date, Transaction.amount, Transaction.type, Transaction.note).where(
                Transaction.user_id == user.id
            )
        ).all()
    )
    mark_duplicates(drafts, existing)

    return [
        DraftTransactionResponse(
            row_index=d.row_index,
            date=d.date,
            description=d.description,
            amount=d.amount,
            type=d.type,
            category_id=d.category_id,
            category_name=d.category_name,
            error=d.error,
            is_duplicate=d.is_duplicate,
        )
        for d in drafts
    ]


@router.post("/confirm", response_model=ConfirmImportResponse, status_code=status.HTTP_201_CREATED)
def confirm(
    data: ConfirmImportRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ConfirmImportResponse:
    account = db.get(Account, data.account_id)
    if account is None or account.user_id != user.id:
        raise HTTPException(status_code=404, detail="Hesap bulunamadı")

    if data.drafts:
        category_ids = {d.category_id for d in data.drafts if d.category_id is not None}
        valid_ids = set(
            db.execute(
                select(Category.id).where(
                    Category.id.in_(category_ids),
                    Category.user_id.is_(None),
                    Category.kind.in_(("income", "expense")),
                )
            ).scalars().all()
        )
        for d in data.drafts:
            if d.category_id is not None and d.category_id not in valid_ids:
                raise HTTPException(status_code=400, detail=f"Geçersiz kategori: {d.category_id}")

    transactions = [
        Transaction(
            user_id=user.id,
            account_id=account.id,
            category_id=d.category_id,
            type=d.type,
            amount=d.amount,
            date=d.date,
            note=d.description or None,
        )
        for d in data.drafts
    ]
    db.add_all(transactions)
    db.commit()
    return ConfirmImportResponse(imported_count=len(transactions))
