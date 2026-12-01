from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.domain.constants import CURRENCIES, LANGUAGES
from app.models import User
from app.schemas.common import LoginRequest, RefreshRequest, RegisterRequest, TokenPair, UserRead, UserUpdate
from app.services.accounts import authenticate, issue_tokens, register_user, revoke_refresh_token, rotate_refresh_token

router = APIRouter(tags=["Account"])


@router.post("/auth/register", response_model=TokenPair, status_code=201)
def register(body: RegisterRequest, db: Annotated[Session, Depends(get_db)]) -> TokenPair:
    user = register_user(db, body.email, body.password, body.full_name)
    return issue_tokens(db, user)


@router.post("/auth/login", response_model=TokenPair)
def login(body: LoginRequest, db: Annotated[Session, Depends(get_db)]) -> TokenPair:
    return issue_tokens(db, authenticate(db, body.email, body.password))


@router.post("/auth/refresh", response_model=TokenPair)
def refresh(body: RefreshRequest, db: Annotated[Session, Depends(get_db)]) -> TokenPair:
    return rotate_refresh_token(db, body.refresh_token)


@router.post("/auth/logout", status_code=204)
def logout(body: RefreshRequest, db: Annotated[Session, Depends(get_db)]) -> None:
    revoke_refresh_token(db, body.refresh_token)


@router.get("/me", response_model=UserRead)
def me(user: Annotated[User, Depends(get_current_user)]) -> User:
    return user


@router.patch("/me", response_model=UserRead)
def update_me(
    body: UserUpdate,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    changes = body.model_dump(exclude_unset=True)
    if "currency" in changes and changes["currency"] not in CURRENCIES:
        raise HTTPException(status_code=422, detail="Unsupported currency")
    if "language" in changes and changes["language"] not in LANGUAGES:
        raise HTTPException(status_code=422, detail="Unsupported language")
    for key, value in changes.items():
        setattr(user, key, value.strip() if key == "full_name" and isinstance(value, str) else value)
    db.commit()
    db.refresh(user)
    return user
