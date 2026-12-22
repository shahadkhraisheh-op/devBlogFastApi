from fastapi import APIRouter, Depends, HTTPException, Query,Security
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import PostRead, PostPage, Category
from app.services import post_service
from app.core.dependencies import get_current_user
from app.core.rate_limiter import RateLimiter

posts_limiter = Depends(
    RateLimiter(requests_limit=5, time_window=60)
)
router = APIRouter(
    tags=["GET Posts"],
    dependencies=[
        Depends(get_current_user)
    ]
)

@router.get(
    "/posts",
    response_model=PostPage,
    dependencies=[
        posts_limiter,
        Security(
            get_current_user,
            scopes=["post:read"]
        )
    ]
)
def get_posts(
    db: Session = Depends(get_db),
    search: str = "",
    category: Category | None = None,
    author: int | None = Query(default=None, ge=1),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=6, ge=1, le=100)
):
    return post_service.get_posts_db(
        db=db,
        search=search,
        category=category,
        author=author,
        page=page,
        page_size=page_size
    )
@router.get(
    "/posts/{post_id}",
    response_model=PostRead,
    dependencies=[
        posts_limiter,
        Security(
            get_current_user,
            scopes=["post:read"]
        )
    ]
)
def get_post(
    post_id: int,
    db: Session = Depends(get_db)
):
    post = post_service.get_post_by_id_db(
        db,
        post_id
    )
    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    return post

@router.get("/authors", dependencies=[
        posts_limiter,
        Security(
            get_current_user,
            scopes=["author:read"]
        )
    ])
def get_authors(
    db: Session = Depends(get_db)
):
    return post_service.get_authors_db(db)

@router.get("/authors/{author_id}", dependencies=[
        posts_limiter,
        Security(
            get_current_user,
            scopes=["author:read"]
        )
    ])
def get_author(
    author_id: int,
    db: Session = Depends(get_db)
):
    author = post_service.get_author_by_id_db(
        db,
        author_id
    )
    if author is None:
        raise HTTPException(
            status_code=404,
            detail="Author not found"
        )
    return author

@router.get("/categories", dependencies=[posts_limiter])
def get_categories(
    db: Session = Depends(get_db)
):
    return post_service.get_categories_db(db)

@router.get("/about")
def get_about(
    db: Session = Depends(get_db)
):
    about = post_service.get_about_db(db)
    if about is None:
        raise HTTPException(
            status_code=404,
            detail="About information not found"
        )
    return about
