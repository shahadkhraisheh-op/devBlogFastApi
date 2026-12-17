import jwt
from fastapi import Depends, HTTPException
from fastapi.security import (HTTPBearer, HTTPAuthorizationCredentials)
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.security import decode_access_token
from app.repositories import user_repository
from app.models.users import User

bearer = HTTPBearer(auto_error=False)

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None
        = Depends(bearer),

    db: Session = Depends(get_db)
) -> User:
    unauthorized = HTTPException(
        status_code=401,
        detail="Invalid or expired session",
        headers={
            "WWW-Authenticate": "Bearer"
        }
    )
    if credentials is None:
        raise unauthorized
    try:
        claims = decode_access_token(
            credentials.credentials
        )
        user_id = int(claims["sub"])
        if not 0 < user_id <= 2147483647:
            raise ValueError("Invalid ID")
    except (
        jwt.InvalidTokenError,
        ValueError,
        TypeError,
        KeyError
    ) as error:
        raise unauthorized from error
    user = user_repository.get_user_by_id(
        db,
        user_id
    )
    if user is None:
        raise unauthorized
    if (
        user.status != "approved"
        or user.role not in ("admin", "user")
    ):
        raise HTTPException(
            status_code=403,
            detail="Account is not approved"
        )
    return user

def require_admin(
    user: User = Depends(get_current_user)
) -> User:
    if user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    return user