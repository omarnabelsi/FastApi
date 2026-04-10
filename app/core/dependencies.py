from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.database import get_db
from app.models.user import User

VALID_USER_TYPES = {"admin", "client"}
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")


def _credentials_exception() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    credentials_exception = _credentials_exception()

    try:
        payload = decode_access_token(token)
        user_id_raw = payload.get("user_id")
        user_type = payload.get("user_type")

        if isinstance(user_id_raw, int):
            user_id = user_id_raw
        elif isinstance(user_id_raw, str) and user_id_raw.isdigit():
            user_id = int(user_id_raw)
        else:
            raise credentials_exception

        if user_type not in VALID_USER_TYPES:
            raise credentials_exception
    except ValueError as exc:
        raise credentials_exception from exc

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception

    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.type != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user
