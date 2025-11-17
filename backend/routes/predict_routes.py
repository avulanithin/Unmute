from flask import Blueprint, jsonify, request

predict_bp = Blueprint("predict_bp", __name__)


def _error(message: str, code: int = 400):
	return jsonify({"error": message}), code


@predict_bp.post("/api/predict")
def predict():  # type: ignore[override]
	try:
		_ = request.get_json(silent=True) or {}
		# Dummy payload for now
		return jsonify({"prediction": "A", "confidence": 0.99})
	except Exception as e:  # noqa: BLE001
		return _error(str(e))
