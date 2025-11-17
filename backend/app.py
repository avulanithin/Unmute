from flask import Flask, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

from .routes.dataset_routes import dataset_bp  # type: ignore
from .routes.predict_routes import predict_bp  # type: ignore
from .routes.user_routes import user_bp  # type: ignore
from .services.mongo_service import get_db  # type: ignore  # noqa: F401 imported for side effects (connection)


def create_app() -> Flask:
	load_dotenv()
	app = Flask(__name__)
	CORS(app)

	# Register blueprints
	app.register_blueprint(dataset_bp)
	app.register_blueprint(predict_bp)
	app.register_blueprint(user_bp)

	# Root route
	@app.get("/")
	def root():  # type: ignore[override]
		return "Unmute API Running"

	# Health route
	@app.get("/health")
	def health():  # type: ignore[override]
		return jsonify({"status": "ok"})

	return app


app = create_app()

if __name__ == "__main__":
	app.run(host="127.0.0.1", port=5000)

