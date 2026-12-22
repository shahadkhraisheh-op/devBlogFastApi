from fastapi import (APIRouter,HTTPException, Depends ,Security)
from sqlalchemy.orm import Session
from app.database import get_db
from app.services import post_service
from app.core.dependencies import require_admin
from app.core.rate_limiter import RateLimiter
from app.core.dependencies import get_current_user
router = APIRouter(
    tags=["DELETE Posts"],
    dependencies=[Depends(require_admin)]
)

@router.delete("/posts/{post_id}",
               dependencies=[
                Depends(RateLimiter(requests_limit=2,time_window=60)),
                Security(
            get_current_user,
            scopes=["post:delete"]
        )
    ]
               )
def delete_post(
    post_id: int,
    db: Session = Depends(get_db)
):
    deleted = post_service.delete_post_db(
        db,
        post_id
    )
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    return {
        "message": "Post deleted successfully"
    }