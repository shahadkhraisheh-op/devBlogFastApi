from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field

Category = Literal[
    "CSS",
    "React",
    "Testing",
    "TypeScript",
    "Performance",
    "Career"
]

class Author(BaseModel):
    id: int
    name: str
    role: str

class PostCreate(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    body: str = Field(min_length=1)
    category: Category
    author_id: int = Field(gt=0, alias="authorId")
    cover_image: str | None = Field(
        default=None,
        alias="coverImage"
    )

class PostRead(PostCreate):
    id: int
    created_at: datetime = Field(alias="createdAt")

class PostPage(BaseModel):
    items: list[PostRead]
    total: int
    page: int
    page_size: int
    
class AuthorRead(BaseModel):
    id: int
    name: str
    role: str
    post_count:int | None =0 


class AboutStat(BaseModel):
    value: int
    label: str


class AboutRead(BaseModel):
    description: str
    authors: list[AuthorRead]
    stats: list[AboutStat]
    reviewNote: str