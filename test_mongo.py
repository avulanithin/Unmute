from __future__ import annotations

import os
from urllib.parse import urlparse

from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
from dotenv import load_dotenv
from pymongo.errors import ConfigurationError, ServerSelectionTimeoutError, PyMongoError


def get_db_name_from_uri(uri: str, fallback: str = "unmute_db") -> str:
    """
    Extract the database name from a MongoDB URI, if present.
    If none is provided (like your current URI), fall back to `fallback`.
    """
    # mongodb+srv://user:pass@host/dbname?options
    # After '@', the first path segment is the db name (may be empty)
    parsed = urlparse(uri)
    # parsed.path is like '/dbname' or '' or '/'
    path = (parsed.path or "").lstrip("/")
    return path if path else fallback


def get_mongo_client() -> MongoClient:
    """Create and return a MongoClient using MONGO_URI from .env."""
    load_dotenv()

    uri = os.getenv("MONGO_URI")
    if not uri:
        raise RuntimeError("MONGO_URI is not set in .env")

    return MongoClient(uri, server_api=ServerApi("1"))


def ensure_collections(db) -> List[str]:
    """Ensure required collections exist, printing status for each."""
    required_collections = [
        "dataset_urls",
        "model_metadata",
        "predictions",
        "users",
        "user_history",
    ]

    existing = set(db.list_collection_names())
    created_or_existing: List[str] = []

    for name in required_collections:
        if name in existing:
            print(f"Exists: {name}")
        else:
            db.create_collection(name)
            print(f"Created: {name}")
        created_or_existing.append(name)

    return created_or_existing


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
    load_dotenv()

    uri = os.getenv("MONGO_URI")
    if not uri:
        print("❌ MONGO_URI is not set in .env")
        return

    print(f"[mongo] Using URI: {uri}")

    # Create a new client and connect to the server using Server API v1
    client = MongoClient(
        uri,
        server_api=ServerApi("1"),
        serverSelectionTimeoutMS=20000,
    )

    try:
        # First, ping the deployment to verify connectivity
        client.admin.command("ping")
        print("✅ Successfully connected to MongoDB cluster!")

        # Determine which database to use
        db_name = get_db_name_from_uri(uri, fallback="unmute_db")
        print(f"[mongo] Using database: {db_name}")
        db = client[db_name]

        # Simple test: list collections (will be empty on a new DB)
        print(f"[mongo] Collections: {db.list_collection_names()}")
    except ConfigurationError as e:
        print(f"❌ ConfigurationError (check URI / SRV DNS): {e}")
    except ServerSelectionTimeoutError as e:
        print(f"❌ ServerSelectionTimeoutError (network / firewall / DNS): {e}")
    except PyMongoError as e:
        print(f"❌ General PyMongoError: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
    finally:
        client.close()


if __name__ == "__main__":
    main()