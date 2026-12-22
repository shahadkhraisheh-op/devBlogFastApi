import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app
from app.core.dependencies import require_admin

def make_post(
    post_id: int,
    title: str,
    category: str,
    author_id: int,
) -> dict[str, object]:
    return {
        "id": post_id,
        "title": title,
        "body": f"Body for {title}",
        "category": category,
        "authorId": author_id,
        "coverImage": f"https://picsum.photos/seed/{post_id}/800/450",
        "createdAt": f"2026-01-{post_id:02d}T09:00:00Z",
    }


class DevBlogApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.data_path = Path(self.temp_dir.name) / "data.json"
        fixture = {
            "posts": [
                make_post(1, "React intro", "React", 1),
                make_post(2, "CSS intro", "CSS", 2),
                make_post(3, "React patterns", "React", 1),
                make_post(4, "Advanced React", "React", 2),
            ],
            "authors": [
                {"id": 1, "name": "Author One", "role": "Developer"},
                {"id": 2, "name": "Author Two", "role": "Reviewer"},
            ],
            "categories": ["React", "CSS"],
            "about": {
                "title": "About DevBlog",
                "description": "Written by developers, for developers.",
                "mission": "Help developers learn.",
                "reviewNote": "Reviewed before publication.",
            },
            "siteSettings": {"theme": "dark"},
        }
        fixture["posts"][0]["customProperty"] = {"keep": True}
        self.data_path.write_text(json.dumps(fixture), encoding="utf-8")

        data_file_patch = patch(
            "app.repositories.post_repository.DATA_FILE",
            self.data_path,
        )
        data_file_patch.start()
        self.addCleanup(data_file_patch.stop)

        self.client = TestClient(app)

    def read_data(self) -> dict[str, object]:
        return json.loads(self.data_path.read_text(encoding="utf-8"))

    def test_posts_filter_before_pagination(self) -> None:
        response = self.client.get(
            "/posts",
            params={
                "search": "react",
                "category": "React",
                "author": "1",
                "page": 2,
                "page_size": 1,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "items": [
                    {
                        **make_post(3, "React patterns", "React", 1),
                    }
                ],
                "total": 2,
                "page": 2,
                "page_size": 1,
            },
        )
    def test_large_page_is_clamped_to_last_page(self) -> None:
        response = self.client.get("/posts", params={"page": 99, "page_size": 3})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["page"], 2)
        self.assertEqual(response.json()["total"], 4)
        self.assertEqual(len(response.json()["items"]), 1)

    def test_author_lookup_and_missing_author(self) -> None:
        found = self.client.get("/authors/1")
        missing = self.client.get("/authors/99")
        author_list = self.client.get("/authors")

        self.assertEqual(found.status_code, 200)
        self.assertEqual(found.json()["name"], "Author One")
        self.assertEqual(missing.status_code, 404)
        self.assertEqual(len(author_list.json()), 2)

    def test_post_details_and_category_list(self) -> None:
        post = self.client.get("/posts/1")
        missing_post = self.client.get("/posts/99")
        categories = self.client.get("/categories")

        self.assertEqual(post.status_code, 200)
        self.assertEqual(post.json()["authorId"], 1)
        self.assertEqual(missing_post.status_code, 404)
        self.assertEqual(categories.json(), ["React", "CSS"])

    def test_about_statistics_are_calculated_from_json(self) -> None:
        response = self.client.get("/about")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["stats"],
            [
                {"value": 4, "label": "Posts"},
                {"value": 2, "label": "Authors"},
                {"value": 2, "label": "Categories"},
            ],
        )

    def test_update_preserves_unrelated_json_properties(self) -> None:
        response = self.client.put(
            "/posts/1",
            json={
                "title": "Updated React intro",
                "body": "Updated body",
                "category": "React",
                "authorId": 1,
            },
        )

        self.assertEqual(response.status_code, 200)
        updated_data = self.read_data()
        updated_post = next(
            post for post in updated_data["posts"] if post["id"] == 1
        )
        self.assertEqual(updated_post["customProperty"], {"keep": True})
        self.assertEqual(updated_data["siteSettings"], {"theme": "dark"})
        self.assertEqual(updated_post["createdAt"], "2026-01-01T09:00:00Z")

    def test_create_and_delete_keep_other_root_data(self) -> None:
        created = self.client.post(
            "/posts",
            json={
                "title": "New post",
                "body": "New body",
                "category": "CSS",
                "authorId": 1,
            },
        )

        self.assertEqual(created.status_code, 201)
        self.assertIsNone(created.json()["coverImage"])
        post_id = created.json()["id"]

        deleted = self.client.delete(f"/posts/{post_id}")

        self.assertEqual(deleted.status_code, 200)
        saved_data = self.read_data()
        self.assertEqual(saved_data["siteSettings"], {"theme": "dark"})
        self.assertEqual(len(saved_data["posts"]), 4)

    def test_invalid_post_input_returns_validation_error(self) -> None:
        app.dependency_overrides[require_admin] = lambda: None
        self.addCleanup(app.dependency_overrides.pop, require_admin, None)

        response = self.client.post(
            "/posts",
            json={
                "title": "x",
                "body": "",
                "category": "Unknown",
                "authorId": 0,
            },
        )

        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
