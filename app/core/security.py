import os
from datetime import datetime, timedelta, timezone
import jwt
from pwdlib import PasswordHash

SECRET_KEY = os.environ["JWT_SECRET_KEY"]
if len(SECRET_KEY.encode()) < 32:
    raise RuntimeError(
        "JWT_SECRET_KEY must be at least 32 bytes"
    )
ALGORITHM = "HS256"
ISSUER = "devblog-api"
AUDIENCE = "devblog"
TOKEN_SECONDS = 30 * 60
hasher = PasswordHash.recommended()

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
    payload = {
        "sub": str(user_id),
        "role": role,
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