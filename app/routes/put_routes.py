from fastapi import ( APIRouter, HTTPException, Depends ,Security)
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import PostCreate, PostRead
from app.services import post_service
from app.core.dependencies import require_admin
from app.core.rate_limiter import RateLimiter
from app.core.dependencies import get_current_user



router = APIRouter(
    tags=["PUT Posts"],
    dependencies=[Depends(require_admin)]
)
@router.put(
    "/posts/{post_id}",
    response_model=PostRead,
    dependencies=[
        Depends(RateLimiter(requests_limit=2, time_window=60)),
        Security(
            get_current_user,
            scopes=["post:update"]
        )
    ]
)
def update_post(
    post_id: int,
    post: PostCreate,
    db: Session = Depends(get_db)
):
    try:
        updated_post = post_service.update_post_db(
            db,
            post_id,
            post
        )

    except post_service.InvalidPostReference as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    if updated_post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    return updated_post