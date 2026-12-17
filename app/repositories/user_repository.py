from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.users import User

def get_user_by_email(
    db: Session,
    email: str
):
    statement = select(User).where(
        User.email == email
    )
    return db.scalars(statement).one_or_none()

def get_user_by_id(
    db: Session,
    user_id: int
):
    return db.get(User, user_id)

def get_all_users(db: Session):
    statement = select(User).order_by(
        User.id.desc()
    )
    return db.scalars(statement).all()

def get_user_for_update(
    db: Session,
    user_id: int
):
    statement = (
        select(User)
        .where(User.id == user_id)
        .with_for_update()
        .execution_options(
            populate_existing=True
        )
    )
    return db.scalars(statement).one_or_none()

def add_user(
    db: Session,
    user: User
):
    db.add(user)
    db.flush()
    return user

def delete_user(
    db: Session,
    user: User
):
    db.delete(user)
    db.flush()