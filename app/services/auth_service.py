from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.auth_schemas import (SignupRequest, LoginRequest,  UserRead)
from app.models.users import User
from app.repositories import (user_repository as repo)
from app.core.security import (hash_password,verify_password, create_access_token, TOKEN_SECONDS)
from app.core.permissions import get_permissions
class EmailAlreadyExists(ValueError):
    pass

class InvalidCredentials(ValueError):
    pass

class AccountNotApproved(ValueError):
    pass

def signup(
    db: Session,
    payload: SignupRequest
):
    email = str(payload.email).lower()
    try:
        existing_user = repo.get_user_by_email(
            db, email
        )
        if existing_user is not None:
            raise EmailAlreadyExists(
                "Email already registered"
            )
        user = User(
            name=payload.name,
            email=email,
            password_hash=hash_password(
                payload.password
            ),
            role=None,
            status="pending"
        )
        repo.add_user(db, user)
        result = UserRead.model_validate(user)
        db.commit()
        return result
    except IntegrityError as error:
        db.rollback()
        if getattr(
            error.orig,
            "sqlstate",
            None
        ) == "23505":
            raise EmailAlreadyExists(
                "Email already registered"
            ) from error
        raise
    except Exception:
        db.rollback()
        raise
def login(
    db: Session,
    payload: LoginRequest
):
    user = repo.get_user_by_email(
        db,
        str(payload.email).lower()
    )
    if user is None:
        raise InvalidCredentials(
            "Invalid email or password"
        )
    valid = verify_password(
        payload.password,
        user.password_hash
    )
    if not valid:
        raise InvalidCredentials(
            "Invalid email or password"
        )
    if user.status != "approved":

        raise AccountNotApproved(
            "Account is not approved"
        )

    if not get_permissions(user.role):

        raise AccountNotApproved(
            "Account does not have a valid role"
        )
    token = create_access_token(
        user.id,
        user.role
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": TOKEN_SECONDS,
        "user": UserRead.model_validate(user)
    }