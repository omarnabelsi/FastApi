from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token,
    hash_password,
    verify_password,
)
from app.database import get_db
from app.models.user import User
from app.schemas.user import Token, UserCreate, UserLogin, UserOut

EMAIL_ALREADY_REGISTERED_DETAIL = "Email already registered"
INVALID_CREDENTIALS_DETAIL = "Invalid email or password"

router = APIRouter(tags=["auth"])


def _email_already_registered_exception() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail=EMAIL_ALREADY_REGISTERED_DETAIL,
    )


def _access_token_response(user: User) -> dict[str, str | int]:
    expires_delta = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        claims={"user_id": user.id, "user_type": user.type},
        expires_delta=expires_delta,
    )
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: Session = Depends(get_db)) -> User:
    user_by_email = db.query(User).filter(User.email == payload.email).first()
    if user_by_email is not None:
        raise _email_already_registered_exception()

    new_user = User(
        first_name=payload.first_name,
        last_name=payload.last_name,
        email=payload.email,
        phone=payload.phone,
        city=payload.city,
        age=payload.age,
        type=payload.type,
        hashed_password=hash_password(payload.password),
    )

    db.add(new_user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise _email_already_registered_exception() from exc

    db.refresh(new_user)
    return new_user


@router.post("/login", response_model=Token)
def login(payload: UserLogin, db: Session = Depends(get_db)) -> dict[str, str | int]:
    user_by_email = db.query(User).filter(User.email == payload.email).first()
    if user_by_email is None or not verify_password(
        payload.password,
        user_by_email.hashed_password,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=INVALID_CREDENTIALS_DETAIL,
            headers={"WWW-Authenticate": "Bearer"},
        )

    return _access_token_response(user_by_email)
