from fastapi import APIRouter, HTTPException
from app.schemas import PostCreate, PostRead
from app.services import post_service

router = APIRouter(tags=["PUT Posts"])

@router.put(
    "/posts/{post_id}",
    response_model=PostRead
)
def update_post(post_id: int, post: PostCreate):
    updated_post = post_service.update_post(
        post_id,
        post
    )
    if updated_post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    return updated_post