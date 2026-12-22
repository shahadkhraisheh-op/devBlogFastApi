import os
from datetime import datetime, timedelta, timezone
import jwt
from pwdlib import PasswordHash
from app.core.permissions import get_permissions
from pwdlib.hashers.argon2 import Argon2Hasher

SECRET_KEY = os.environ["JWT_SECRET_KEY"]
if len(SECRET_KEY.encode()) < 32:
    raise RuntimeError(
        "JWT_SECRET_KEY must be at least 32 bytes"
    )
ALGORITHM = os.environ["ALGORITHM"]
ISSUER = os.environ["ISSUER"]
AUDIENCE = os.environ["AUDIENCE"]
TOKEN_SECONDS = int(os.environ["TOKEN_SECONDS"])
hasher = PasswordHash(
    (Argon2Hasher(),)
)
def hash_password(password: str) -> str:
    return hasher.hash(password)

def verify_password(
    password: str,
    password_hash: str
) -> bool:
    return hasher.verify(
        password,
        password_hash
    )

def create_access_token(
    user_id: int,
    role: str
) -> str:
    now = datetime.now(timezone.utc)
    permission=get_permissions(role)
    payload = {
        "sub": str(user_id),
        "role": role,
        "scope":" ".join(sorted(permission)),
        "iat": now,
        "exp": now + timedelta(
            seconds=TOKEN_SECONDS
        ),
        "iss": ISSUER,
        "aud": AUDIENCE
    }
    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

def decode_access_token(token: str) -> dict:
    return jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM],
        issuer=ISSUER,
        audience=AUDIENCE,
        options={
            "require": [
                "sub",
                "iat",
                "exp",
                "iss",
                "aud"
            ]
        }
    )