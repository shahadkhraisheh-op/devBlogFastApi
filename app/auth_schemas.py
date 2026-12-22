from typing import Literal, Annotated
from pydantic import ( BaseModel, ConfigDict, EmailStr,Field,StringConstraints)

Role = Literal["admin", "user","author"]
Status = Literal[
    "pending",
    "approved",
    "rejected"
]
Name = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=2,
        max_length=100
    )
]
class SignupRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Name
    email: EmailStr
    password: str = Field(
        min_length=12,
        max_length=128
    )

class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    email: EmailStr
    password: str = Field(
        min_length=1,
        max_length=128
    )

class UserRead(BaseModel):
    model_config = ConfigDict(
        from_attributes=True
    )
    id: int
    name: str
    email: EmailStr
    role: Role | None
    status: Status

class ApproveRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Role

class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
    user: UserRead
    