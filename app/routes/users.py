from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, require_admin
from app.core.security import hash_password
from app.database import get_db
from app.models.user import User
from app.schemas.user import UserOut, UserUpdate

USER_NOT_FOUND_DETAIL = "User not found"
FORBIDDEN_DETAIL = "Not enough permissions"
EMAIL_ALREADY_REGISTERED_DETAIL = "Email already registered"

router = APIRouter(prefix="/users", tags=["users"])


def _get_user_or_404(db: Session, user_id: int) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=USER_NOT_FOUND_DETAIL,
        )
    return user


def _ensure_user_access(current_user: User, target_user_id: int) -> None:
    if current_user.type != "admin" and current_user.id != target_user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=FORBIDDEN_DETAIL)


@router.get("", response_model=list[UserOut])
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> list[User]:
    users = db.query(User).order_by(User.id.asc()).all()
    return users


@router.put("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> User:
    user = _get_user_or_404(db, user_id)
    _ensure_user_access(current_user, user_id)

    updates = payload.model_dump(exclude_unset=True)

    if "email" in updates:
        user_by_email = (
            db.query(User)
            .filter(User.email == updates["email"], User.id != user_id)
            .first()
        )
        if user_by_email is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=EMAIL_ALREADY_REGISTERED_DETAIL,
            )

    if "password" in updates:
        user.hashed_password = hash_password(updates.pop("password"))

    for field_name, field_value in updates.items():
        setattr(user, field_name, field_value)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=EMAIL_ALREADY_REGISTERED_DETAIL,
        ) from exc

    db.refresh(user)
    return user


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict[str, str]:
    user = _get_user_or_404(db, user_id)
    _ensure_user_access(current_user, user_id)

    db.delete(user)
    db.commit()
    return {"detail": "User deleted successfully"}
