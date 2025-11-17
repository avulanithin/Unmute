import os
from typing import Optional

from supabase import Client, create_client

from .env import load_env

_client: Optional[Client] = None


def get_supabase() -> Client:
	"""Return a singleton Supabase client initialized from env variables.

	Requires env vars: SUPABASE_URL, SUPABASE_ANON_KEY.
	"""
	global _client
	if _client is not None:
		return _client

	load_env()  # ensure .env is loaded if not already
	url = (os.getenv("SUPABASE_URL") or "").strip()
	key = (os.getenv("SUPABASE_ANON_KEY") or "").strip()
	if not url or not key:
		raise RuntimeError(
			"Missing SUPABASE_URL or SUPABASE_ANON_KEY. Set them in the root .env."
		)

	_client = create_client(url, key)
	return _client


def get_bucket_name() -> str:
	name = (os.getenv("BUCKET_NAME") or "").strip()
	if not name:
		raise RuntimeError("Missing BUCKET_NAME in .env")
	return name
