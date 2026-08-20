import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.config import settings
from app.db import get_db
from app.models.password_reset_token import PasswordResetToken
from app.models.refresh_token import RefreshToken
from app.models.user import User
from app.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    LogoutRequest,
    PasswordChangeRequest,
    ProfileUpdateRequest,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserResponse,
)
from app.services.email import send_email

router = APIRouter(prefix="/api/auth", tags=["auth"])

PASSWORD_RESET_EXPIRE_HOURS = 1


def _issue_tokens(db: Session, user_id: int, remember_me: bool) -> TokenResponse:
    expire_days = (
        settings.refresh_token_remember_me_expire_days
        if remember_me
        else settings.refresh_token_expire_days
    )
    access_token = create_access_token(user_id)
    refresh_token, jti, expires_at = create_refresh_token(user_id, expire_days)

    db.add(
        RefreshToken(
            user_id=user_id, jti=jti, expires_at=expires_at, remember_me=remember_me
        )
    )
    db.commit()

    return TokenResponse(access_token=access_token, refresh_token=refresh_token)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, db: Session = Depends(get_db)) -> User:
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Bu email zaten kayıtlı")

    user = User(email=data.email, hashed_password=hash_password(data.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.query(User).filter(User.email == data.email).first()
    if user is None or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Email veya şifre hatalı")

    return _issue_tokens(db, user.id, data.remember_me)


@router.post("/refresh", response_model=TokenResponse)
def refresh(data: RefreshRequest, db: Session = Depends(get_db)) -> TokenResponse:
    unauthorized = HTTPException(status_code=401, detail="Geçersiz refresh token")
    try:
        payload = decode_token(data.refresh_token)
    except ValueError as e:
        raise unauthorized from e

    if payload.get("type") != "refresh":
        raise unauthorized

    stored = db.query(RefreshToken).filter(RefreshToken.jti == payload["jti"]).first()
    if stored is None or stored.revoked:
        raise unauthorized
    expires_at = stored.expires_at.replace(tzinfo=timezone.utc)
    if expires_at < datetime.now(timezone.utc):
        raise unauthorized

    stored.revoked = True
    remember_me = stored.remember_me
    db.commit()

    return _issue_tokens(db, int(payload["sub"]), remember_me)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(data: LogoutRequest, db: Session = Depends(get_db)) -> None:
    try:
        payload = decode_token(data.refresh_token)
    except ValueError:
        return None

    stored = db.query(RefreshToken).filter(RefreshToken.jti == payload.get("jti")).first()
    if stored is not None:
        stored.revoked = True
        db.commit()
    return None


@router.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.put("/me", response_model=UserResponse)
def update_profile(
    data: ProfileUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> User:
    if data.name is not None:
        current_user.name = data.name or None
    if data.currency is not None:
        current_user.currency = data.currency.upper()
    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    data: PasswordChangeRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    if not verify_password(data.current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Mevcut şifre hatalı")
    current_user.hashed_password = hash_password(data.new_password)
    db.commit()
    return None


@router.post("/forgot-password", status_code=status.HTTP_204_NO_CONTENT)
def forgot_password(
    data: ForgotPasswordRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> None:
    # Email kayıtlı olsun olmasın aynı cevabı döneriz — hangi email'lerin
    # sistemde olduğunu dışarıya sızdırmamak için (kullanıcı numaralandırma saldırısı).
    user = db.query(User).filter(User.email == data.email).first()
    if user is not None:
        token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(hours=PASSWORD_RESET_EXPIRE_HOURS)
        db.add(PasswordResetToken(user_id=user.id, token=token, expires_at=expires_at))
        db.commit()

        reset_link = f"{settings.frontend_url}/sifre-sifirla?token={token}"
        body = (
            f"Merhaba,\n\nŞifreni sıfırlamak için aşağıdaki bağlantıya tıkla:\n{reset_link}\n\n"
            f"Bu bağlantı {PASSWORD_RESET_EXPIRE_HOURS} saat geçerlidir. Bu isteği sen yapmadıysan "
            "bu maili yok sayabilirsin."
        )
        background_tasks.add_task(send_email, user.email, "Şifre Sıfırlama — Finans Paneli", body)
    return None


@router.post("/reset-password", status_code=status.HTTP_204_NO_CONTENT)
def reset_password(data: ResetPasswordRequest, db: Session = Depends(get_db)) -> None:
    reset = db.query(PasswordResetToken).filter(PasswordResetToken.token == data.token).first()
    invalid = HTTPException(status_code=400, detail="Geçersiz veya süresi dolmuş bağlantı")
    if reset is None or reset.used:
        raise invalid
    if reset.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise invalid

    user = db.get(User, reset.user_id)
    if user is None:
        raise invalid

    user.hashed_password = hash_password(data.new_password)
    reset.used = True
    db.commit()
    return None
