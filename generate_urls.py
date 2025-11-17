"""
Generate long-lived signed URLs for all images in the Supabase Storage bucket

Expected folder structure in the bucket (BUCKET_NAME = "unmute-dataset"):

unmute-dataset/
    india/
        alphabets/
            a/
            b/
            c/
            ...
        numbers/
            1/
            2/
            3/
            4/
            ...

This script:
    - Loads configuration from .env
    - Connects to Supabase (SDK v2)
    - Scans all subfolders under india/alphabets and india/numbers
    - Generates 1-year signed URLs for .jpg/.jpeg/.png files
    - Writes pretty JSON to dataset_urls.json
    - Prints detailed progress logs
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

from dotenv import find_dotenv, load_dotenv
from supabase import Client, create_client


# -------------------- Config & Validation --------------------
def load_config() -> Dict[str, str]:
    # Load nearest .env from the current working directory (root-level expected)
    env_path = find_dotenv(usecwd=True)
    load_dotenv(env_path if env_path else None)
    if env_path:
        print(f"[env] loaded: {env_path}")

    cfg = {
        "SUPABASE_URL": os.getenv("SUPABASE_URL", "").strip(),
        "SUPABASE_ANON_KEY": os.getenv("SUPABASE_ANON_KEY", "").strip(),
        "BUCKET_NAME": os.getenv("BUCKET_NAME", "").strip(),
    }

    missing = [k for k, v in cfg.items() if not v]
    if missing:
        msg = (
            "Missing required environment variables: "
            + ", ".join(missing)
            + "\nCreate a .env file next to generate_urls.py with:\n\n"
            "SUPABASE_URL=YOUR_SUPABASE_PROJECT_URL\n"
            "SUPABASE_ANON_KEY=YOUR_PUBLIC_ANON_KEY\n"
            "BUCKET_NAME=unmute-dataset\n"
        )
        raise EnvironmentError(msg)

    # Basic URL validation
    u = urlparse(cfg["SUPABASE_URL"])
    if u.scheme not in {"https", "http"} or not u.netloc:
        raise ValueError(
            f"Invalid SUPABASE_URL: {cfg['SUPABASE_URL']} — expected 'https://*.supabase.co'"
        )

    if not cfg["SUPABASE_URL"].endswith("supabase.co") and ".supabase.co" not in cfg["SUPABASE_URL"]:
        print(
            f"Warning: SUPABASE_URL '{cfg['SUPABASE_URL']}' does not look like a Supabase domain.",
            file=sys.stderr,
        )

    return cfg


def create_supabase_client(url: str, key: str) -> Client:
    try:
        client: Client = create_client(url, key)
        return client
    except Exception as e:  # noqa: BLE001
        raise ConnectionError(f"Failed to create Supabase client: {e}")


# -------------------- Storage Helpers --------------------
def _entry_name(entry: Any) -> Optional[str]:
    """Return the 'name' attribute from a storage list entry (supports dict or object)."""
    if isinstance(entry, dict):
        return entry.get("name")
    return getattr(entry, "name", None)


def list_objects(client: Client, bucket: str, prefix: str) -> List[Any]:
    """List objects for a given prefix. Attempts pagination if supported by SDK, with robust error handling."""
    items: List[Any] = []
    offset = 0
    limit = 1000
    while True:
        try:
            batch = client.storage.from_(bucket).list(prefix, {"limit": limit, "offset": offset})
        except TypeError:
            if offset > 0:
                break
            try:
                batch = client.storage.from_(bucket).list(prefix)
            except Exception as e:  # noqa: BLE001
                print(f"    ! List error for prefix '{prefix}': {e}")
                break
        except Exception as e:  # noqa: BLE001
            print(f"    ! List error for prefix '{prefix}': {e}")
            break

        if not batch:
            break
        if isinstance(batch, dict):
            # Unexpected shape; stop to avoid errors
            print(f"    ! Unexpected response shape when listing '{prefix}' (dict encountered).")
            break
        items.extend(batch)
        if len(batch) < limit:
            break
        offset += limit
    return items


def list_subfolders(client: Client, bucket: str, base_path: str) -> List[str]:
    entries = list_objects(client, bucket, base_path)
    subfolders: List[str] = []
    for e in entries:
        name = _entry_name(e)
        if not name:
            continue
        if "." not in name:
            subfolders.append(name)
    return sorted(subfolders)


def list_image_files(client: Client, bucket: str, folder_path: str) -> List[str]:
    entries = list_objects(client, bucket, folder_path)
    files: List[str] = []
    exts = {".jpg", ".jpeg", ".png"}
    for e in entries:
        name = _entry_name(e)
        if not name:
            continue
        lower = name.lower()
        if any(lower.endswith(ext) for ext in exts):
            files.append(f"{folder_path}/{name}")
    return sorted(files)


def create_signed_url(client: Client, bucket: str, path: str, seconds: int) -> Optional[str]:
    try:
        data = client.storage.from_(bucket).create_signed_url(path, seconds)
        if not data:
            return None
        # Support both 'signed_url' and 'signedURL' keys depending on SDK
        url = data.get("signed_url") or data.get("signedURL")
        if not url:
            return None
        # If relative, prefix with SUPABASE_URL
        if not url.startswith("http://") and not url.startswith("https://"):
            base = os.getenv("SUPABASE_URL", "").rstrip("/")
            if base:
                if not url.startswith("/"):
                    url = "/" + url
                url = base + url
        return url
    except Exception as e:  # noqa: BLE001
        print(f"    ! Failed to create signed URL for {path}: {e}")
        return None


# -------------------- Main Flow --------------------
def main() -> None:
    try:
        cfg = load_config()
    except Exception as e:  # noqa: BLE001
        print(f"Configuration error: {e}")
        sys.exit(1)

    try:
        client = create_supabase_client(cfg["SUPABASE_URL"], cfg["SUPABASE_ANON_KEY"])
    except Exception as e:  # noqa: BLE001
        print(f"Supabase client error: {e}")
        sys.exit(1)

    bucket = cfg["BUCKET_NAME"]
    categories = {
        "alphabet": "india/alphabets",
        "number": "india/numbers",
    }

    all_records: List[Dict[str, str]] = []
    one_year_seconds = 365 * 24 * 60 * 60

    for category, base_path in categories.items():
        print(f"\n[scan] Category: {category} (base path: {base_path})")
        try:
            subfolders = list_subfolders(client, bucket, base_path)
        except Exception as e:  # noqa: BLE001
            print(f"  ! Error listing subfolders in '{base_path}': {e}")
            continue

        if not subfolders:
            print(f"  → No subfolders found under {base_path} (empty or missing)")
            continue

        for label in subfolders:
            folder_path = f"{base_path}/{label}"
            print(f"  → Folder: {folder_path}")
            try:
                images = list_image_files(client, bucket, folder_path)
            except Exception as e:  # noqa: BLE001
                print(f"    ! Error listing files in '{folder_path}': {e}")
                continue

            if not images:
                print("    → Found 0 image files (skipping)")
                continue
            print(f"    → Found {len(images)} image files")

            for img_path in images:
                url = create_signed_url(client, bucket, img_path, one_year_seconds)
                if url:
                    print(f"    ✔ Signed URL generated: {img_path}")
                    all_records.append(
                        {
                            "label": label,
                            "category": category,
                            "image_path": img_path,
                            "signed_url": url,
                        }
                    )
                else:
                    print(f"    ! Failed to sign: {img_path}")

    out_path = os.path.join(os.getcwd(), "dataset_urls.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(all_records, f, indent=2, ensure_ascii=False)

    print(f"\n✔ DONE — wrote {len(all_records)} records to {out_path}")


if __name__ == "__main__":
    main()
