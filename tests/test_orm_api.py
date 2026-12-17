from sqlalchemy import text
import pytest
from unittest.mock import patch
from app.database import get_db
from app.repositories import orm_repository
from app.services import post_service
from app.schemas import PostCreate
def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    
def test_database_connectiob(db):
    result = db.execute(text("SELECT 1"))
    assert result.scalar() == 1

def test_get_posts(client, test_data):
    response = client.get("/posts")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert data["total"] == 2
    assert len(data["items"]) == 2    

def test_get_post_by_id(client, test_data):
    post_id = test_data["post_id"]
    response = client.get(f"/posts/{post_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == post_id
    assert data["title"] == "React Hooks"

def test_create_post(client, test_data):
    payload = {
        "title": "Learning FastAPI",
        "body": "FastAPI testing with pytest",
        "authorId": test_data["author_id"],
        "category": "React",
        "coverImage": None
    }
    response = client.post("/posts", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["authorId"] == payload["authorId"]
    assert data["category"] == "React"
    assert "id" in data
    assert "createdAt" in data
    result = client.get(f"/posts/{data['id']}")
    assert result.status_code == 200

def test_search_posts(client, test_data):
    response = client.get(
        "/posts",
        params={"search": "react"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["title"] == "React Hooks"

def test_filter_by_category(client, test_data):
    response = client.get(
        "/posts",
        params={"category": "React"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    for post in data["items"]:
        assert post["category"] == "React"

def test_filter_by_author(client, test_data):
    author_id = test_data["author_id"]
    response = client.get(
        "/posts",
        params={"author": author_id}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    for post in data["items"]:
        assert post["authorId"] == author_id

def test_combined_filters(client, test_data):
    response = client.get(
        "/posts",
        params={
            "search": "react",
            "category": "React",
            "author": test_data["author_id"]
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert len(data["items"]) == 1

def test_pagination(client, test_data):
    response = client.get(
        "/posts",
        params={
            "page": 1,
            "page_size": 1
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert data["page"] == 1
    assert data["page_size"] == 1
    assert len(data["items"]) == 1
    second_page = client.get(
        "/posts",
        params={
            "page": 2,
            "page_size": 1
        }
    ).json()
    assert (
        second_page["items"][0]["id"]
        != data["items"][0]["id"]
    )

def test_post_not_found(client):
    response = client.get("/posts/999999")
    assert response.status_code == 404

def test_invalid_pagination(client):
    response = client.get("/posts?page=0")
    assert response.status_code == 422

def test_invalid_title(client, test_data):
    payload = {
        "title": "",
        "body": "Testing validation",
        "authorId": test_data["author_id"],
        "category": "React"
    }
    response = client.post("/posts", json=payload)
    assert response.status_code == 422


def test_invalid_author(client, test_data):
    payload = {
        "title": "Invalid Author Test",
        "body": "Testing validation",
        "authorId": 999999,
        "category": "React"
    }
    response = client.post("/posts", json=payload)
    assert response.status_code == 422

def test_author_post_count(client, test_data):
    response = client.get("/authors")
    assert response.status_code == 200
    authors = response.json()
    author = next(
        item for item in authors
        if item["id"] == test_data["author_id"]
    )
    assert author["postCount"] == 2

def test_get_categories(client, test_data):
    response = client.get("/categories")
    assert response.status_code == 200
    categories = response.json()
    assert "React" in categories
    assert "CSS" in categories
    assert len(categories) == 2

def test_about_statistics(client, test_data):
    response = client.get("/about")
    assert response.status_code == 200
    data = response.json()
    stats = {
        item["label"]: item["value"]
        for item in data["stats"]
    }
    assert stats["Posts"] == 2
    assert stats["Authors"] == 2
    assert stats["Categories"] == 2

def test_delete_post(client, test_data):
    post_id = test_data["post_id"]

    response = client.delete(f"/posts/{post_id}")

    assert response.status_code == 200

    assert response.json() == {
        "message": "Post deleted successfully"
    }

    response = client.get(f"/posts/{post_id}")

    assert response.status_code == 404
def test_delete_post_not_found(client):
    response = client.delete("/posts/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Post not found"
def test_update_post(client, test_data):
    post_id = test_data["post_id"]

    payload = {
        "title": "Updated Post",
        "body": "Updated content",
        "authorId": test_data["author_id"],
        "category": "React",
        "coverImage": None
    }

    response = client.put(
        f"/posts/{post_id}",
        json=payload
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Post"

    result = client.get(f"/posts/{post_id}")

    assert result.json()["title"] == "Updated Post"
def test_update_post_not_found(client, test_data):
    payload = {
        "title": "Updated Post",
        "body": "Updated content",
        "authorId": test_data["author_id"],
        "category": "React",
        "coverImage": None
    }

    response = client.put(
        "/posts/999999",
        json=payload
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Post not found"