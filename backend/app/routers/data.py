from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.db import get_db
from app.models.account import Account
from app.models.user import User
from app.schemas.data_management import DeleteResultResponse
from app.services.csv_export import export_transactions_csv
from app.services.data_management import delete_account_transactions, delete_all_transactions

router = APIRouter(prefix="/api/data", tags=["data"])


@router.get("/export/transactions")
def export_transactions(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> PlainTextResponse:
    csv_text = export_transactions_csv(db, user.id)
    return PlainTextResponse(
        content=csv_text,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=islemler.csv"},
    )


@router.delete("/transactions", response_model=DeleteResultResponse)
def reset_all_transactions(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> DeleteResultResponse:
    count = delete_all_transactions(db, user.id)
    return DeleteResultResponse(deleted_count=count)


@router.delete("/accounts/{account_id}/transactions", response_model=DeleteResultResponse)
def reset_account_transactions(
    account_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)
) -> DeleteResultResponse:
    account = db.get(Account, account_id)
    if account is None or account.user_id != user.id:
        raise HTTPException(status_code=404, detail="Hesap bulunamadı")
    count = delete_account_transactions(db, user.id, account_id)
    return DeleteResultResponse(deleted_count=count)
