import jwt
from fastapi import Depends, HTTPException
from fastapi.security import (
    HTTPBearer,
    HTTPAuthorizationCredentials,
    SecurityScopes
)
from sqlalchemy.orm import Session
from app.database import get_db
from app.core.security import decode_access_token
from app.repositories import user_repository
from app.models.users import User
from app.core.permissions import get_permissions

bearer = HTTPBearer(auto_error=False)

def get_current_user(
    security_scope: SecurityScopes,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db)
) -> User:
    unauthorized = HTTPException(
        status_code=401,
        detail="Invalid or expired session",
        headers={"WWW-Authenticate": "Bearer"}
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
    if user.status != "approved":
        raise HTTPException(
            status_code=403,
            detail="Account is not approved"
        )
    current_permissions = get_permissions(user.role)
    if not current_permissions:
        raise HTTPException(
            status_code=403,
            detail="Invalid role"
        )
    token_scope = claims.get("scope", "")

    if not isinstance(token_scope, str):
        raise unauthorized
    token_permissions = set(token_scope.split())
    effective_permissions = (
        token_permissions & current_permissions
    )
    for required_scope in security_scope.scopes:
        if required_scope not in effective_permissions:
            raise HTTPException(
                status_code=403,
                detail=f"Missing permission: {required_scope}"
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