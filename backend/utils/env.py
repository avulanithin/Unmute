import os
from typing import Iterable, Optional

from dotenv import find_dotenv, load_dotenv


def load_env(verbose: bool = False, override: bool = False) -> Optional[str]:
	"""Load environment variables from the closest .env file.

	Returns the resolved .env path (if found). If verbose is True, prints a
	short status for key variables without revealing secrets.
	"""
	# Use current working directory so running from root finds root .env
	path = find_dotenv(usecwd=True)
	load_dotenv(dotenv_path=path if path else None, override=override)

	if verbose:
		keys = ("SUPABASE_URL", "SUPABASE_ANON_KEY", "BUCKET_NAME")
		print(f"[env] loaded: {path or '.env (implicit)'}")
		_print_env_status(keys)

	return path or None


def _print_env_status(keys: Iterable[str]) -> None:
	for k in keys:
		v = os.getenv(k)
		status = "SET" if v else "MISSING"
		print(f"[env] {k}: {status}")
