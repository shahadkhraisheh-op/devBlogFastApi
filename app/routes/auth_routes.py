from fastapi import ( APIRouter,Depends,HTTPException)
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth_schemas import ( SignupRequest, LoginRequest, UserRead, TokenResponse)
from app.core.dependencies import get_current_user
from app.services import auth_service
from app.models.users import User
from app.core.rate_limiter import RateLimiter
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post(
    "/signup",
    status_code=201,
    response_model=UserRead,
    dependencies=[Depends(RateLimiter(requests_limit=3,time_window=60))]

)
def signup(
    payload: SignupRequest,
    db: Session = Depends(get_db)
):
    try:
        return auth_service.signup(
            db, payload
        )

    except auth_service.EmailAlreadyExists as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        ) from error

@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(RateLimiter(requests_limit=5,time_window=60))]
)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db)
):
    try:
        return auth_service.login(
            db, payload
        )
    except auth_service.InvalidCredentials as error:
        raise HTTPException(
            status_code=401,
            detail=str(error),
            headers={
                "WWW-Authenticate": "Bearer"
            }
        ) from error
    except auth_service.AccountNotApproved as error:
        raise HTTPException(
            status_code=403,
            detail=str(error)
        ) from error

@router.get(
    "/me",
    response_model=UserRead
)
def me(
    user: User = Depends(get_current_user)
):
    return user