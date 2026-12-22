from fastapi import APIRouter, Depends, HTTPException, status,Security
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.schemas import PostCreate, PostRead
from app.services import post_service
from app.core.dependencies import require_admin
from app.core.rate_limiter import RateLimiter
from app.core.dependencies import get_current_user

post_limiter = Depends(
    RateLimiter(requests_limit=5, time_window=60)
)
router = APIRouter(
    tags=["POST Posts"]
)
@router.post(
    "/posts",
    response_model=PostRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Security(
            get_current_user,
            scopes=["post:create"]
        ),post_limiter
    ]
)
def create_post(
    payload: PostCreate,
    db: Session = Depends(get_db)
):
    try:
        return post_service.create_post_db(
            db,
            payload
        )
    except post_service.InvalidPostReference as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error
    except IntegrityError as error:
        raise HTTPException(
            status_code=409,
            detail="Post conflicts with database constraints"
        ) from error
