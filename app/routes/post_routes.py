from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app.schemas import PostCreate, PostRead
from app.services import post_service
from app.core.dependencies import require_admin

router = APIRouter(
    tags=["POST Posts"],
    dependencies=[
        Depends(require_admin)
    ]
)
@router.post(
    "/posts",
    response_model=PostRead,
    status_code=status.HTTP_201_CREATED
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
