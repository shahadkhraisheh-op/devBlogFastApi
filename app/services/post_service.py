from sqlalchemy.orm import Session
from app.models import Post, Author
from app.repositories import orm_repository
from app.schemas import PostCreate

def map_post(post: Post):
    return {
        "id": post.id,
        "title": post.title,
        "body": post.body,
        "authorId": post.author_id,
        "category": post.category.name,
        "coverImage": post.cover_image,
        "createdAt": post.created_at.isoformat()
    }

def map_author(author: Author):
    return {
        "id": author.id,
        "name": author.name,
        "role": author.role
    }

def get_posts_db(
    db: Session,
    search: str = "",
    category: str | None = None,
    author: int | None = None,
    page: int = 1,
    page_size: int = 6
):
    posts, total = orm_repository.get_filtered_posts(
        db=db,
        search=search,
        category=category,
        author=author,
        page=page,
        page_size=page_size
    )
    return {
        "items": [map_post(post) for post in posts],
        "total": total,
        "page": page,
        "page_size": page_size
    }

def get_post_by_id_db(db: Session, post_id: int):
    post = orm_repository.get_post_by_id(db, post_id)
    if post is None:
        return None
    return map_post(post)

def get_author_by_id_db(db: Session, author_id: int):
    author = orm_repository.get_author_by_id(db, author_id)
    if author is None:
        return None
    return map_author(author)

def get_categories_db(db: Session):
    categories = orm_repository.get_all_categories(db)
    return [category.name for category in categories]

def get_about_db(db: Session):
    about = orm_repository.get_about(db)
    if about is None:
        return None
    posts, authors, categories = (
        orm_repository.get_statistics(db)
    )
    return {
        "description": about.description,
        "authors": get_authors_db(db),
        "stats": [
            {
                "value": posts,
                "label": "Posts"
            },
            {
                "value": authors,
                "label": "Authors"
            },
            {
                "value": categories,
                "label": "Categories"
            }
        ],
        "reviewNote": about.review_note
    }

class InvalidPostReference(ValueError):
    pass

def create_post_db(db: Session, payload: PostCreate):
    data = payload.model_dump(
        by_alias=True,
        mode="json"
    )
    try:
        author = orm_repository.get_author_by_id(
            db,
            data["authorId"]
        )
        if author is None:
            raise InvalidPostReference(
                "Author not found"
            )
        category = orm_repository.get_category_by_name(
            db,
            data["category"]
        )
        if category is None:
            raise InvalidPostReference(
                "Category not found"
            )
        post = Post(
            title=data["title"],
            body=data["body"],
            author_id=author.id,
            category_id=category.id,
            cover_image=data.get("coverImage")
        )
        new_post = orm_repository.add_post(db, post)
        result = map_post(new_post)
        db.commit()
        return result
    except Exception:
        db.rollback()
        raise

def get_authors_db(db :Session):
    authors=orm_repository.get_all_authors(db)
    return [
        {
            "id": author.id,
            "name": author.name,
            "role": author.role,
            "postCount": author.post_count
        }
        for author in authors
    ]


def delete_post_db(db: Session, post_id: int):
    try:
        post = orm_repository.get_post_by_id(
            db, post_id
        )

        if post is None:
            return False

        orm_repository.delete_post(db, post)

        db.commit()

        return True

    except Exception:
        db.rollback()
        raise

def update_post_db(
    db: Session,
    post_id: int,
    payload: PostCreate
):
    data = payload.model_dump(
        by_alias=True,
        mode="json"
    )

    try:
        post = orm_repository.get_post_by_id(
            db, post_id
        )

        if post is None:
            return None

        author = orm_repository.get_author_by_id(
            db, data["authorId"]
        )

        if author is None:
            raise InvalidPostReference(
                "Author not found"
            )

        category = orm_repository.get_category_by_name(
            db, data["category"]
        )

        if category is None:
            raise InvalidPostReference(
                "Category not found"
            )

        updated_data = {
            "title": data["title"],
            "body": data["body"],
            "author_id": author.id,
            "category_id": category.id,
            "cover_image": data.get("coverImage")
        }

        updated_post = orm_repository.update_post(
            db,
            post,
            updated_data
        )

        db.expire(updated_post, ["author", "category"])

        result = map_post(updated_post)

        db.commit()

        return result

    except Exception:
        db.rollback()
        raise
