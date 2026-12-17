from sqlalchemy import select, func
from sqlalchemy.orm import Session, joinedload
from app.models import Post, Author, Category, About

def get_all_posts(db: Session):
    statement = (
        select(Post)
        .options(joinedload(Post.category))
        .order_by(Post.id.desc())
    )
    return db.scalars(statement).all()
def get_post_by_id(db: Session, post_id: int):
    return db.get(Post, post_id)

def get_all_authors(db:Session):
    statement = (
        select(
            Author.id,
            Author.name,
            Author.role,
            func.count(Post.id).label("post_count")
        )
        .outerjoin(Post, Author.id == Post.author_id)
        .group_by(
            Author.id,
            Author.name,
            Author.role
        )
        .order_by(Author.id)
    )
    return db.execute(statement).all()

def get_author_by_id(db: Session, author_id: int):
    return db.get(Author, author_id)

def get_all_categories(db: Session):
    statement = select(Category).order_by(Category.id)
    return db.scalars(statement).all()

def get_about(db: Session):
    statement = select(About).order_by(About.id).limit(1)
    return db.scalars(statement).first()

def get_filtered_posts(
    db: Session,
    search: str = "",
    category: str | None = None,
    author: int | None = None,
    page: int = 1,
    page_size: int = 6
):
    statement = select(Post)
    if search.strip():
        statement = statement.where(
            Post.title.icontains(
                search.strip(),
                autoescape=True
            )
        )
    if category:
        statement = statement.join(Post.category).where(
            Category.name == category
        )
    if author is not None:
        statement = statement.where(
            Post.author_id == author
        )
    count_statement = select(func.count()).select_from(
        statement.subquery()
    )
    total = db.scalar(count_statement) or 0
    offset = (page - 1) * page_size
    statement = (
        statement
        .options(joinedload(Post.category))
        .order_by(Post.id.desc())
        .offset(offset)
        .limit(page_size)
    )
    posts = db.scalars(statement).all()
    return posts, total

def get_statistics(db: Session):
    posts_count = db.scalar(
        select(func.count()).select_from(Post)
    ) or 0
    authors_count = db.scalar(
        select(func.count()).select_from(Author)
    ) or 0
    categories_count = db.scalar(
        select(func.count()).select_from(Category)
    ) or 0
    return posts_count, authors_count, categories_count

def get_category_by_name(db: Session, name: str):
    statement = select(Category).where(
        Category.name == name
    )
    return db.scalars(statement).first()

def add_post(db: Session, post: Post):
    db.add(post)
    db.flush()
    db.refresh(post)
    return post

def update_post(
    db: Session,
    post: Post,
    payload: dict
):
    for key, value in payload.items():
        setattr(post, key, value)

    db.flush()
    db.refresh(post)

    return post


def delete_post(db: Session, post: Post):
    db.delete(post)
    db.flush()