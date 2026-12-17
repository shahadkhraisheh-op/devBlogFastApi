from getpass import getpass
from pydantic import EmailStr, TypeAdapter
from app.database import SessionLocal
from app.models.users import User
from app.repositories import user_repository
from app.core.security import hash_password

def main():
    email = str(
        TypeAdapter(EmailStr).validate_python(
            input("Admin email: ").strip()
        )
    ).lower()
    password = getpass(
        "Admin password (12-128 characters): "
    )
    if not 12 <= len(password) <= 128:
        raise ValueError("Invalid password length")
    confirm_password = getpass(
        "Confirm password: "
    )
    if password != confirm_password:
        raise ValueError("Passwords do not match")
    with SessionLocal() as db:
        existing_user = (
            user_repository.get_user_by_email(
                db, email
            )
        )
        if existing_user:
            raise ValueError("Account already exists")
        admin = User(
            name="Administrator",
            email=email,
            password_hash=hash_password(password),
            role="admin",
            status="approved"
        )
        db.add(admin)
        db.commit()
    print("Administrator created successfully")

if __name__ == "__main__":
    main()