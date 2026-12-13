import json
from pathlib import Path
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, status ,Query
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import PostCreate,PostPage,PostRead, Author, Category


app = FastAPI(title="DevBlog API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

DATA_FILE = Path("data.json").resolve().parent.parent / "data.json"

def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )
def load_posts():
    return load_data()["posts"]


def load_authors():
    return load_data()["Authors"]


def load_categories():
    return load_data()["categories"]

@app.get("/")
def home():
    return {"message": "Welcome to DevBlog API"}

@app.get("/authors", response_model=list[Author])
def get_authors():
    return load_authors()


@app.get("/authors/{author_id}", response_model=Author)
def get_author(author_id: int):

    authors = load_authors()

    for author in authors:
        if author["id"] == author_id:
            return author

    raise HTTPException(
        status_code=404,
        detail="Author not found"
    )


@app.get("/categories", response_model=list[Category])
def get_categories():
    return load_categories()


@app.get("/posts", response_model=PostPage)
def get_posts(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=6, ge=1, le=100),
    category: str | None = None,
    search: str | None = None,
    author: int | None = None
):
    posts = load_posts()

    if category:
        posts = [
            post for post in posts
            if post["category"] == category
        ]

    if search:
        posts = [
            post for post in posts
            if search.strip().lower()
            in post["title"].lower()
        ]

    if author is not None:
        posts = [
            post for post in posts
            if post["authorId"] == author
        ]

    total = len(posts)

    total_pages = max(
        1,
        (total + page_size - 1) // page_size
    )

    page = min(page, total_pages)

    start = (page - 1) * page_size
    end = start + page_size
    items = posts[start:end]

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@app.get("/posts/{post_id}", response_model=PostRead)
def get_post(post_id: int):

    posts = load_posts()

    for post in posts:
        if post["id"] == post_id:
            return post

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Post not found"
    )



@app.post(
    "/posts",
    response_model=PostRead,
    status_code=status.HTTP_201_CREATED
)
def create_post(post: PostCreate):

    data = load_data()

    posts = data["posts"]
    authors = data["Authors"]

    author_exists = any(
        author["id"] == post.author_id
        for author in authors
    )

    if not author_exists:
        raise HTTPException(
            status_code=422,
            detail="Author does not exist"
        )

    if len(post.title.strip()) < 3 or not post.body.strip():
        raise HTTPException(
            status_code=422,
            detail="Enter a valid title and post content"
        )

    new_id = max(
        (p["id"] for p in posts),
        default=0
    ) + 1

    new_post = {
        "id": new_id,
        **post.model_dump(by_alias=True),
        "createdAt": datetime.now(timezone.utc).isoformat()
    }

    new_post["title"] = post.title.strip()
    new_post["body"] = post.body.strip()

    if not new_post["coverImage"]:
        new_post["coverImage"] = (
            f"https://picsum.photos/seed/devblog-{new_id}/800/450"
        )

    posts.insert(0, new_post)

    data["posts"] = posts

    save_data(data)

    return new_post



@app.put(
    "/posts/{post_id}",
    response_model=PostRead
)
def update_post(post_id: int, post: PostCreate):

    data = load_data()

    posts = data["posts"]

    if not any(
        author["id"] == post.author_id
        for author in data["Authors"]
    ):
        raise HTTPException(
            status_code=422,
            detail="Author does not exist"
        )

    if len(post.title.strip()) < 3 or not post.body.strip():
        raise HTTPException(
            status_code=422,
            detail="Enter a valid title and post content"
        )

    for index, existing_post in enumerate(posts):

        if existing_post["id"] == post_id:

            updated_post = {
                "id": post_id,
                **post.model_dump(by_alias=True),
                "createdAt": existing_post["createdAt"]
            }

            updated_post["title"] = post.title.strip()
            updated_post["body"] = post.body.strip()

            if not updated_post["coverImage"]:
                updated_post["coverImage"] = (
                    existing_post.get("coverImage")
                    or f"https://picsum.photos/seed/devblog-{post_id}/800/450"
                )

            posts[index] = updated_post

            data["posts"] = posts

            save_data(data)

            return updated_post

    raise HTTPException(
        status_code=404,
        detail="Post not found"
    )



@app.get("/about")
def get_about():

    data = load_data()

    return {
        "description": (
            "devblog is a small blog where our team shares "
            "what we learn about CSS, React, TypeScript, "
            "testing and performance."
        ),

        "authors": data["Authors"],

        "stats": [
            {
                "value": len(data["posts"]),
                "label": "posts published"
            },
            {
                "value": len(data["Authors"]),
                "label": "authors"
            },
            {
                "value": len(data["categories"]),
                "label": "topics"
            },
            {
                "value": 2024,
                "label": "founded"
            }
        ],

        "reviewNote": (
            "Every post is reviewed by another team member "
            "before it goes live, and code samples are tested."
        )
    }