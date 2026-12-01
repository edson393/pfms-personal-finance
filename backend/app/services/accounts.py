from datetime import UTC, datetime, timedelta

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.deps import as_utc
from app.core.security import create_access_token, hash_password, hash_token, new_refresh_token, verify_password
from app.models import RefreshToken, User
from app.schemas.common import TokenPair
from app.services.seeding import provision_user_catalog


def issue_tokens(db: Session, user: User) -> TokenPair:
    raw_refresh = new_refresh_token()
    db.add(
        RefreshToken(
            user_id=user.id,
            token_hash=hash_token(raw_refresh),
            expires_at=datetime.now(UTC) + timedelta(days=settings.refresh_token_days),
        )
    )
    db.commit()
    return TokenPair(access_token=create_access_token(user.id), refresh_token=raw_refresh)


def register_user(db: Session, email: str, password: str, full_name: str) -> User:
    normalized = email.lower()
    if db.scalar(select(User).where(User.email == normalized)):
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    user = User(email=normalized, password_hash=hash_password(password), full_name=full_name.strip())
    db.add(user)
    db.flush()
    provision_user_catalog(db, user)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, email: str, password: str) -> User:
    user = db.scalar(select(User).where(User.email == email.lower()))
    if user is None or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    return user


def rotate_refresh_token(db: Session, raw_token: str) -> TokenPair:
    row = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == hash_token(raw_token)))
    if row is None or row.revoked or as_utc(row.expires_at) <= datetime.now(UTC):
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    row.revoked = True
    user = db.get(User, row.user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    return issue_tokens(db, user)


def revoke_refresh_token(db: Session, raw_token: str) -> None:
    row = db.scalar(select(RefreshToken).where(RefreshToken.token_hash == hash_token(raw_token)))
    if row is not None:
        row.revoked = True
        db.commit()
