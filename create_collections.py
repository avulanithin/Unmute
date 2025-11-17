from __future__ import annotations

import os

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.server_api import ServerApi
from pymongo.errors import PyMongoError


def get_mongo_client() -> MongoClient:
    """Create and return a MongoClient using MONGO_URI from .env."""
    load_dotenv()

    uri = os.getenv("MONGO_URI")
    if not uri:
        raise RuntimeError("MONGO_URI is not set in .env")

    return MongoClient(uri, server_api=ServerApi("1"))


def ensure_collections(db) -> None:
    """Ensure required collections exist, printing status for each."""
    required_collections = [
        "dataset_urls",
        "model_metadata",
        "predictions",
        "users",
        "user_history",
    ]

    existing = set(db.list_collection_names())

    for name in required_collections:
        if name in existing:
            print(f"Exists: {name}")
        else:
            db.create_collection(name)
            print(f"Created: {name}")


def ensure_indexes(db) -> None:
    """Create required indexes on the collections."""
    # dataset_urls: index on "label" and "category"
    dataset_urls = db["dataset_urls"]
    dataset_urls.create_index("label", name="idx_label")
    dataset_urls.create_index("category", name="idx_category")

    # predictions: index on "timestamp"
    predictions = db["predictions"]
    predictions.create_index("timestamp", name="idx_timestamp")

    # user_history: index on "user_id"
    user_history = db["user_history"]
    user_history.create_index("user_id", name="idx_user_id")


def main() -> None:
    try:
        client = get_mongo_client()
    except Exception as e:  # noqa: BLE001
        print(f"Failed to create MongoDB client: {e}")
        return

    try:
        db = client["unmute_db"]

        ensure_collections(db)
        ensure_indexes(db)

        print("✔ All collections and indexes created successfully!")
    except PyMongoError as e:
        print(f"MongoDB error: {e}")
    except Exception as e:  # noqa: BLE001
        print(f"Unexpected error: {e}")
    finally:
        client.close()


if __name__ == "__main__":
    main()