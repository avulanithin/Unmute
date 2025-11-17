"""Root-level convenience entrypoint for running the Unmute backend.

Allows: `python app.py` from the project root instead of
`python backend/app.py`.
"""

from backend.app import app  # type: ignore

if __name__ == "__main__":
	app.run(host="127.0.0.1", port=5000)
