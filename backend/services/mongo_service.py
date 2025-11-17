from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError
import os

load_dotenv()

_MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
_client: MongoClient | None = None

def _init_client() -> MongoClient | None:
	global _client
	if _client is not None:
		return _client
	try:
		_client = MongoClient(_MONGO_URI, serverSelectionTimeoutMS=4000)
		# Trigger a server selection to verify connectivity
		_client.admin.command("ping")
		print("MongoDB connected")
		return _client
	except ServerSelectionTimeoutError as e:  # noqa: BLE001
		print(f"MongoDB connection failed: {e}")
		_client = None
		return None


def get_db():  # type: ignore[override]
	client = _init_client()
	if client is None:
		# Return a lightweight mock that raises on attribute access
		class _DeadDB:
			def __getattr__(self, item):  # noqa: D401
				raise RuntimeError("MongoDB not available")
		return _DeadDB()
	return client["unmute_db"]
