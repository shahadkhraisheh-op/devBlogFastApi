import pytest

from contextlib import ExitStack
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session
from pwdlib import PasswordHash

from app.database import engine, get_db
from app.main import app
from app.models import Author, Category, Post, About
from app.models.users import User


# =========================
# DATABASE FIXTURE
# =========================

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


# =========================
# CLIENT FACTORY
# =========================

@pytest.fixture
def client_factory(db):

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with ExitStack() as stack:

            def create_client():
                return stack.enter_context(
                    TestClient(app)
                )

            yield create_client

    finally:
        app.dependency_overrides.pop(get_db, None)


# =========================
# UNAUTHENTICATED CLIENT
# =========================

@pytest.fixture
def client(client_factory):
    return client_factory()


# =========================
# AUTHENTICATED CLIENT
# =========================

@pytest.fixture
def authenticated_client(db, client_factory):

    def login_as(role: str):

        password = "TestPassword123!"

        user = User(
            name=f"Test {role}",
            email=f"{role}-{uuid4().hex}@example.com",
            password_hash=PasswordHash.recommended().hash(
                password
            ),
            role=role,
            status="approved"
        )

        db.add(user)
        db.commit()

        test_client = client_factory()

        response = test_client.post(
            "/auth/login",
            json={
                "email": user.email,
                "password": password
            }
        )

        assert response.status_code == 200, response.text

        token = response.json()["access_token"]

        test_client.headers.update({
            "Authorization": f"Bearer {token}"
        })

        return test_client

    return login_as


# =========================
# ROLE FIXTURES
# =========================

@pytest.fixture
def admin_client(authenticated_client):
    return authenticated_client("admin")


@pytest.fixture
def author_client(authenticated_client):
    return authenticated_client("author")


@pytest.fixture
def user_client(authenticated_client):
    return authenticated_client("user")


# =========================
# TEST DATA
# =========================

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

    db.add_all([
        post1,
        post2,
        about
    ])

    db.commit()

    return {
        "author_id": author.id,
        "second_author_id": second_author.id,
        "post_id": post1.id,
        "second_post_id": post2.id,
        "category": react.name
    }