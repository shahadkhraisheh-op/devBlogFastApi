import os
import json
from pathlib import Path

DATA_FILE = Path(
    os.environ.get(
        "DATA_FILE",
        str(Path(__file__).resolve().parents[1] / "data" / "data.json"),
    )
).resolve()


def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def load_posts():
    data = load_data()
    return data["posts"]


def save_posts(posts):
    data = load_data()
    data["posts"] = posts
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )
def load_categories():
    return load_data()["categories"]

def load_about():
    return load_data()["about"]


def load_authors():
    return load_data()["authors"]