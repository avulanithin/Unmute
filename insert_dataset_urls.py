from __future__ import annotations

import json
import os
from typing import List, Dict, Any

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import PyMongoError


def get_mongo_client() -> MongoClient:
    """Create and return a MongoClient using MONGO_URI from .env."""
    load_dotenv()

    uri = os.getenv("MONGO_URI")
    if not uri:
        raise RuntimeError("MONGO_URI is not set in .env")

    return MongoClient(uri)


def load_dataset_urls(path: str) -> List[Dict[str, Any]]:
    """Load dataset URL records from a JSON file."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        raise ValueError("dataset_urls.json must contain a JSON list of records")

    return data


def main() -> None:
    json_path = os.path.join(os.getcwd(), "dataset_urls.json")

    try:
        records = load_dataset_urls(json_path)
    except FileNotFoundError:
        print(f"❌ File not found: {json_path}")
        return
    except ValueError as e:
        print(f"❌ Invalid JSON structure: {e}")
        return
    except Exception as e:  # noqa: BLE001
        print(f"❌ Unexpected error while reading dataset_urls.json: {e}")
        return

    if not records:
        print("❌ No records found in dataset_urls.json (list is empty).")
        return

    try:
        client = get_mongo_client()
    except Exception as e:  # noqa: BLE001
        print(f"❌ Failed to create MongoDB client: {e}")
        return

    try:
        db = client["unmute_db"]
        collection = db["dataset_urls"]

        # Clear existing documents
        collection.delete_many({})

        # Insert new records
        result = collection.insert_many(records)
        count = len(result.inserted_ids)

        print(f"✔ Inserted {count} dataset URL records successfully")
    except PyMongoError as e:
        print(f"❌ MongoDB error during insert: {e}")
    except Exception as e:  # noqa: BLE001
        print(f"❌ Unexpected error during insert: {e}")
    finally:
        client.close()


if __name__ == "__main__":
    main()