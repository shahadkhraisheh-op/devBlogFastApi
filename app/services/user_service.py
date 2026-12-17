from sqlalchemy.orm import Session
from app.auth_schemas import Role, UserRead
from app.repositories import (user_repository as repo)

class UserNotFound(ValueError):
    pass

class UserConflict(ValueError):
    pass

class UserDeletionNotAllowed(ValueError):
    pass

def change_pending_status(
    db: Session,
    user_id: int,
    role: Role | None
):
    try:
        user = repo.get_user_for_update(
            db, user_id
        )
        if user is None:
            raise UserNotFound(
                "User not found"
            )
        if user.status != "pending":
            raise UserConflict(
                "Account is not pending"
            )
        user.role = role
        user.status = (
            "approved"
            if role is not None
            else "rejected"
        )
        db.flush()
        result = UserRead.model_validate(user)
        db.commit()
        return result
    except Exception:
        db.rollback()
        raise

def delete_user_db(
    db: Session,
    user_id: int,
    current_admin_id: int
):
    try:
        user = repo.get_user_for_update(
            db, user_id
        )
        if user is None:
            raise UserNotFound(
                "User not found"
           )
        if user.id == current_admin_id:
            raise UserDeletionNotAllowed(
                "You cannot delete your own account"
            )
        if user.role == "admin":
            raise UserDeletionNotAllowed(
                "Administrator accounts are protected"
            )
        repo.delete_user(db, user)
        db.commit()
    except Exception:
        db.rollback()
        raise