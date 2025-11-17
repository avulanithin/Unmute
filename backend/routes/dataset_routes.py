from flask import Blueprint, jsonify, request
from ..services.mongo_service import get_db  # type: ignore
from ..services.supabase_service import sign_url  # type: ignore

dataset_bp = Blueprint("dataset_bp", __name__)

db = get_db()


def _error(message: str, code: int = 400):
	return jsonify({"error": message}), code


@dataset_bp.get("/api/labels")
def get_labels():  # type: ignore[override]
	try:
		labels = sorted(db.dataset_urls.distinct("label"))  # type: ignore[attr-defined]
		return jsonify({"labels": labels})
	except Exception as e:  # noqa: BLE001
		return _error(str(e))


@dataset_bp.get("/api/random-sample")
def random_sample():  # type: ignore[override]
	label = request.args.get("label")
	if not label:
		return _error("label query parameter required")
	label = label.lower().strip()
	try:
		pipeline = [
			{"$match": {"label": label}},
			{"$sample": {"size": 1}},
		]
		cursor = db.dataset_urls.aggregate(pipeline)  # type: ignore[attr-defined]
		doc = next(cursor, None)
		if not doc:
			return jsonify({"error": f"No sample found for label '{label}'"}), 400
		return jsonify({
			"label": doc["label"],
			"category": doc.get("category"),
			"url": doc["signed_url"],
		})
	except Exception as e:  # noqa: BLE001
		return _error(str(e))


@dataset_bp.get("/api/all-urls")
def all_urls():  # type: ignore[override]
	try:
		cursor = db.dataset_urls.find({}, {"_id": 0}).limit(100)  # type: ignore[attr-defined]
		items = list(cursor)
		return jsonify({"items": items})
	except Exception as e:  # noqa: BLE001
		return _error(str(e))
