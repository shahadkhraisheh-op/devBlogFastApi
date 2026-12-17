import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database import engine, get_db
from app.main import app
from app.models import Author, Category, Post, About


@pytest.fixture
def db():

    if engine.url.database != "blog_test":
        pytest.fail("Tests must use the blog_test database")
    connection = engine.connect()
    database_name = connection.scalar(
        text("SELECT current_database()")
    )
    connection.rollback()
    if database_name != "blog_test":
        connection.close()
        pytest.fail("Incorrect test database")
    transaction = connection.begin()
    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint"
    )
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()

@pytest.fixture
def client(db):

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(get_db, None)

@pytest.fixture
def test_data(db):
    author = Author(
        name="Test Author",
        role="Developer"
    )
    second_author = Author(
        name="Second Author",
        role="QA Engineer"
    )
    react = Category(name="React")
    css = Category(name="CSS")
    db.add_all([
        author,
        second_author,
        react,
        css
    ])
    db.flush()
    post1 = Post(
        title="React Hooks",
        body="Learning React hooks",
        author_id=author.id,
        category_id=react.id
    )
    post2 = Post(
        title="CSS Grid",
        body="Learning CSS Grid",
        author_id=author.id,
        category_id=css.id
    )
    about = About(
        title="About DevBlog",
        description="Testing DevBlog",
        mission="Learning development",
        review_note="Reviewed by the team"
    )
    db.add_all([post1, post2, about])
    db.commit()
    return {
        "author_id": author.id,
        "second_author_id": second_author.id,
        "post_id": post1.id,
        "second_post_id": post2.id,
        "category": react.name
    }
