import os
import json
from pathlib import Path
from datetime import datetime, timezone
from sqlalchemy import select, func, text
from app.database import SessionLocal
from app.models import Author, Category, Post, About

DATA_FILE = Path(os.environ('DATA_FILE')).resolve().parent 

def seed_database():
    print("Starting database seeding...")

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    with SessionLocal() as db:
        try:
            for model in [Author, Category, Post, About]:
                count = db.scalar(
                    select(func.count()).select_from(model)
                )
                if count:
                    print("Database already contains data.")
                    return
            print("Inserting authors...")
            for item in data["authors"]:
                author = Author(
                    id=item["id"],
                    name=item["name"],
                    role=item["role"]
                )
                db.add(author)
            print("Inserting categories...")
            categories = {}
            for item in data["categories"]:
                if isinstance(item, str):
                    category = Category(name=item)
                else:
                    category = Category(
                        id=item.get("id"),
                        name=item["name"]
                    )
                db.add(category)
                categories[category.name] = category
            db.flush()
            print("Inserting posts...")
            for item in data["posts"]:
                created_at = datetime.fromisoformat(
                    item["createdAt"].replace("Z", "+00:00")
                )
                if created_at.tzinfo is None:
                    created_at = created_at.replace(
                        tzinfo=timezone.utc
                    )
                post = Post(
                    id=item["id"],
                    title=item["title"],
                    body=item["body"],
                    author_id=item["authorId"],
                    category_id=categories[item["category"]].id,
                    cover_image=item.get("coverImage"),
                    created_at=created_at
                )
                db.add(post)
            print("Inserting about information...")
            about_data = data["about"]
            about = About(
                title=about_data.get("title", "About DevBlog"),
                description=about_data["description"],
                mission=about_data.get("mission", ""),
                review_note=about_data["reviewNote"]
            )
            db.add(about)
            db.flush()
            for model in [Author, Category, Post, About]:
                max_id = db.scalar(
                    select(func.max(model.id))
                )
                if max_id is not None:
                    db.execute(
                        text("""
                            SELECT setval(
                                CAST(
                                    pg_get_serial_sequence(
                                        :table_name, 'id'
                                    ) AS regclass
                                ),
                                :max_id,
                                true
                            )
                        """),
                        {
                            "table_name": model.__tablename__,
                            "max_id": max_id
                        }
                    )
            db.commit()
            print("-----------------------------")
            print("Database seeded successfully!")
            print("Authors:", len(data["authors"]))
            print("Categories:", len(data["categories"]))
            print("Posts:", len(data["posts"]))
            print("About: 1")
            print("-----------------------------")
        except Exception as error:
            db.rollback()
            print("Seeding failed:", error)
            raise
if __name__ == "__main__":
    seed_database()
