"""Flask REST API for Soil Grain AI image inference."""

from __future__ import annotations

import logging
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from datetime import datetime, timezone

from flask import Flask, jsonify, request
from flask_cors import CORS
from PIL import Image, UnidentifiedImageError
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename

from app.api_adapter import ModelUnavailableError, predict_image
from app.prediction_history import (
    clear_history_records,
    create_history_record,
    delete_history_record,
    get_history_record,
    initialize_prediction_history,
    list_history_records,
)
from app.preprocessing import ImagePreprocessingError


LOGGER = logging.getLogger("soil_grain_api")
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_IMAGE_BYTES = 10 * 1024 * 1024


def error_response(status: int, code: str, message: str):
    return jsonify({"error": {"code": code, "message": message}}), status


def _allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def _validate_image(path: Path) -> None:
    try:
        with Image.open(path) as image:
            image.verify()
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValueError("The uploaded file is not a readable image.") from exc


def create_app() -> Flask:
    app = Flask(__name__, static_folder="uploads", static_url_path="/uploads")
    app.config["MAX_CONTENT_LENGTH"] = MAX_IMAGE_BYTES
    origins = os.environ.get("SOIL_GRAIN_CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
    CORS(app, resources={r"/(predict|history).*": {"origins": [origin.strip() for origin in origins]}})
    initialize_prediction_history()

    @app.errorhandler(RequestEntityTooLarge)
    def handle_large_upload(_error):
        return error_response(413, "file_too_large", "Image files must be 10 MB or smaller.")

    @app.post("/predict")
    def predict():
        if "image" not in request.files:
            return error_response(400, "missing_image", "Provide one image using the multipart field named 'image'.")
        uploaded_file = request.files["image"]
        if not uploaded_file.filename:
            return error_response(400, "missing_filename", "Choose an image file to upload.")
        if not _allowed_file(uploaded_file.filename):
            return error_response(415, "unsupported_media_type", "Supported image types are JPEG, PNG, and WebP.")

        filename = secure_filename(uploaded_file.filename) or "upload.png"
        LOGGER.info("Prediction request received for %s", filename)
        try:
            with TemporaryDirectory(prefix="soil-grain-api-") as temporary_directory:
                image_path = Path(temporary_directory) / filename
                uploaded_file.save(image_path)
                _validate_image(image_path)
                result = predict_image(image_path)
                result["timestamp"] = datetime.now(timezone.utc).isoformat()
                try:
                    create_history_record(
                        image_path,
                        prediction_datetime=result["timestamp"],
                        model_used=str(result["model_name"]),
                        grain_size_distribution=result["grain_size_distribution"],
                    )
                except Exception:
                    LOGGER.exception("Prediction succeeded but could not be saved to history.")
            LOGGER.info("Prediction completed for %s", filename)
            return jsonify(result), 200
        except ValueError as exc:
            return error_response(422, "invalid_image", str(exc))
        except ImagePreprocessingError as exc:
            LOGGER.warning("Image preprocessing failed for %s: %s", filename, exc)
            return error_response(422, "invalid_image", "The image could not be processed.")
        except ModelUnavailableError as exc:
            LOGGER.error("Prediction unavailable: %s", exc)
            return error_response(503, "model_unavailable", str(exc))
        except Exception:
            LOGGER.exception("Prediction failed for %s", filename)
            return error_response(500, "prediction_failed", "The prediction could not be completed.")

    @app.get("/history")
    def history():
        return jsonify({"records": list_history_records()}), 200

    @app.get("/history/<prediction_id>")
    def history_detail(prediction_id: str):
        record = get_history_record(prediction_id)
        if not record:
            return error_response(404, "history_not_found", "Prediction history record was not found.")
        return jsonify(record), 200

    @app.delete("/history/<prediction_id>")
    def delete_history(prediction_id: str):
        if not delete_history_record(prediction_id):
            return error_response(404, "history_not_found", "Prediction history record was not found.")
        return jsonify({"deleted": prediction_id}), 200

    @app.delete("/history")
    def clear_history():
        return jsonify({"deleted_count": clear_history_records()}), 200

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"})

    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(name)s | %(message)s")
    LOGGER.info("Starting Soil Grain AI API at http://127.0.0.1:5000")
    create_app().run(host="127.0.0.1", port=5000, debug=False)
