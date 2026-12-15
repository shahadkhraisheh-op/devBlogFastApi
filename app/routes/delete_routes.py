from fastapi import APIRouter, HTTPException
from app.services import post_service

router = APIRouter(tags=["DELETE Posts"])

@router.delete("/posts/{post_id}")
def delete_post(post_id: int):
    deleted = post_service.delete_post(post_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    return {
        "message": "Post deleted successfully"
    }