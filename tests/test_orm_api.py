from sqlalchemy import text


# =========================
# ROOT AND DATABASE
# =========================

def test_root(client):
    response = client.get("/")

    assert response.status_code == 200


def test_database_connection(db):
    result = db.execute(text("SELECT 1"))

    assert result.scalar() == 1


# =========================
# GET POSTS
# =========================

def test_get_posts(user_client, test_data):
    response = user_client.get("/posts")

    assert response.status_code == 200

    data = response.json()

    assert "items" in data
    assert data["total"] == 2
    assert len(data["items"]) == 2


def test_get_post_by_id(user_client, test_data):
    post_id = test_data["post_id"]

    response = user_client.get(f"/posts/{post_id}")

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == post_id
    assert data["title"] == "React Hooks"


def test_post_not_found(user_client):
    response = user_client.get("/posts/999999")

    assert response.status_code == 404


# =========================
# CREATE POST
# =========================

def test_create_post(author_client, test_data):
    payload = {
        "title": "Learning FastAPI",
        "body": "FastAPI testing with pytest",
        "authorId": test_data["author_id"],
        "category": "React",
        "coverImage": None
    }

    response = author_client.post(
        "/posts",
        json=payload
    )

    assert response.status_code == 201, response.text
    data = response.json()
    assert data["title"] == payload["title"]
    assert data["authorId"] == payload["authorId"]
    assert data["category"] == "React"
    assert "id" in data
    assert "createdAt" in data

    result = author_client.get(
        f"/posts/{data['id']}"
    )

    assert result.status_code == 200


# =========================
# SEARCH AND FILTERS
# =========================

def test_search_posts(user_client, test_data):
    response = user_client.get(
        "/posts",
        params={"search": "react"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1
    assert data["items"][0]["title"] == "React Hooks"


def test_filter_by_category(user_client, test_data):
    response = user_client.get(
        "/posts",
        params={"category": "React"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 1

    for post in data["items"]:
        assert post["category"] == "React"


def test_filter_by_author(user_client, test_data):
    author_id = test_data["author_id"]

    response = user_client.get(
        "/posts",
        params={"author": author_id}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total"] == 2

    for post in data["items"]:
        assert post["authorId"] == author_id


def test_combined_filters(user_client, test_data):
    response = user_client.get(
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


# =========================
# PAGINATION
# =========================

def test_pagination(user_client, test_data):
    response = user_client.get(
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

    second_response = user_client.get(
        "/posts",
        params={
            "page": 2,
            "page_size": 1
        }
    )

    assert second_response.status_code == 200

    second_page = second_response.json()

    assert len(second_page["items"]) == 1

    assert (
        second_page["items"][0]["id"]
        != data["items"][0]["id"]
    )


def test_invalid_pagination(user_client):
    response = user_client.get("/posts?page=0")

    assert response.status_code == 422


# =========================
# VALIDATION
# =========================

def test_invalid_title(author_client, test_data):
    payload = {
        "title": "",
        "body": "Testing validation",
        "authorId": test_data["author_id"],
        "category": "React"
    }

    response = author_client.post(
        "/posts",
        json=payload
    )

    assert response.status_code == 422


def test_invalid_author(author_client, test_data):
    payload = {
        "title": "Invalid Author Test",
        "body": "Testing validation",
        "authorId": 999999,
        "category": "React"
    }

    response = author_client.post(
        "/posts",
        json=payload
    )

    assert response.status_code == 422


# =========================
# AUTHORS
# =========================

def test_author_post_count(user_client, test_data):
    response = user_client.get("/authors")

    assert response.status_code == 200

    authors = response.json()

    author = next(
        item for item in authors
        if item["id"] == test_data["author_id"]
    )

    assert author["postCount"] == 2


# =========================
# CATEGORIES
# =========================

def test_get_categories(user_client, test_data):
    response = user_client.get("/categories")

    assert response.status_code == 200

    categories = response.json()

    assert "React" in categories
    assert "CSS" in categories
    assert len(categories) == 2


# =========================
# ABOUT
# =========================

def test_about_statistics(user_client, test_data):
    response = user_client.get("/about")

    assert response.status_code == 200

    data = response.json()

    stats = {
        item["label"]: item["value"]
        for item in data["stats"]
    }

    assert stats["Posts"] == 2
    assert stats["Authors"] == 2
    assert stats["Categories"] == 2


# =========================
# DELETE POSTS
# =========================

def test_delete_post(admin_client, test_data):
    post_id = test_data["post_id"]

    response = admin_client.delete(
        f"/posts/{post_id}"
    )

    assert response.status_code == 200

    assert response.json() == {
        "message": "Post deleted successfully"
    }

    response = admin_client.get(
        f"/posts/{post_id}"
    )

    assert response.status_code == 404


def test_delete_post_not_found(admin_client):
    response = admin_client.delete(
        "/posts/999999"
    )

    assert response.status_code == 404

    assert response.json()["detail"] == "Post not found"


# =========================
# UPDATE POSTS
# =========================

def test_update_post(author_client, test_data):
    post_id = test_data["post_id"]

    payload = {
        "title": "Updated Post",
        "body": "Updated content",
        "authorId": test_data["author_id"],
        "category": "React",
        "coverImage": None
    }

    response = author_client.put(
        f"/posts/{post_id}",
        json=payload
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated Post"

    result = author_client.get(
        f"/posts/{post_id}"
    )

    assert result.status_code == 200
    assert result.json()["title"] == "Updated Post"


def test_update_post_not_found(author_client, test_data):
    payload = {
        "title": "Updated Post",
        "body": "Updated content",
        "authorId": test_data["author_id"],
        "category": "React",
        "coverImage": None
    }

    response = author_client.put(
        "/posts/999999",
        json=payload
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Post not found"