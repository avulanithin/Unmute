from flask import Blueprint, jsonify, request
from ..services.mongo_service import get_db  # type: ignore

user_bp = Blueprint("user_bp", __name__)
db = get_db()


def _error(message: str, code: int = 400):
	return jsonify({"error": message}), code


@user_bp.post("/api/user/create")
def create_user():  # type: ignore[override]
	data = request.get_json(silent=True) or {}
	name = data.get("name")
	email = data.get("email")
	if not name or not email:
		return _error("name and email required")
	try:
		res = db.users.insert_one({"name": name, "email": email})  # type: ignore[attr-defined]
		return jsonify({"id": str(res.inserted_id)})
	except Exception as e:  # noqa: BLE001
		return _error(str(e))


@user_bp.get("/api/user/history/<user_id>")
def user_history(user_id: str):  # type: ignore[override]
	try:
		cursor = db.user_history.find({"user_id": user_id}, {"_id": 0}).limit(50)  # type: ignore[attr-defined]
		items = list(cursor)
		return jsonify({"history": items})
	except Exception as e:  # noqa: BLE001
		return _error(str(e))
