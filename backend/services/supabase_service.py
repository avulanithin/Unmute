from dotenv import load_dotenv
import os
from typing import Optional

try:
	from supabase import create_client, Client  # type: ignore
except Exception:  # noqa: BLE001
	Client = object  # type: ignore
	def create_client(*_args, **_kwargs):  # type: ignore
		return None

load_dotenv()

_SUPABASE_URL = os.getenv("SUPABASE_URL")
_SUPABASE_KEY = os.getenv("SUPABASE_ANON_KEY")

supabase: Optional[Client] = None
if _SUPABASE_URL and _SUPABASE_KEY:
	try:
		supabase = create_client(_SUPABASE_URL, _SUPABASE_KEY)
	except Exception as e:  # noqa: BLE001
		print(f"Supabase init failed: {e}")
else:
	print("Supabase credentials missing; signed URLs will be unsafely returned as-is")


def _split_bucket(path: str) -> tuple[str, str]:
	parts = path.lstrip("/").split("/", 1)
	if len(parts) == 1:
		return parts[0], ""
	return parts[0], parts[1]


def get_bucket_url(path: str) -> str:
	"""Return a signed URL for a given storage path.
	If signing fails, returns original path.
	"""
	if not supabase:
		return path
	bucket, inner = _split_bucket(path)
	try:
		res = supabase.storage.from_(bucket).create_signed_url(inner, 60)  # type: ignore[attr-defined]
		if isinstance(res, dict):
			return res.get("signedURL") or path
		return path
	except Exception:  # noqa: BLE001
		return path


def sign_url(path: str) -> str:
	"""Alias for get_bucket_url for clarity in routes."""
	return get_bucket_url(path)
