"""SQLite persistence for successful prediction history entries."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import sqlite3
from typing import Any
from uuid import uuid4


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "instance" / "prediction_history.sqlite3"
UPLOAD_DIRECTORY = PROJECT_ROOT / "uploads" / "history"


def _connection() -> sqlite3.Connection:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_prediction_history() -> None:
    """Create the history table when the application starts."""
    with _connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS prediction_history (
                prediction_id TEXT PRIMARY KEY,
                uploaded_image_path TEXT NOT NULL,
                prediction_datetime TEXT NOT NULL,
                model_used TEXT NOT NULL,
                grain_size_distribution TEXT NOT NULL,
                csv_file_path TEXT,
                created_at TEXT NOT NULL
            )
            """
        )


def _record(row: sqlite3.Row) -> dict[str, Any]:
    record = dict(row)
    record["grain_size_distribution"] = json.loads(record["grain_size_distribution"])
    record["image_url"] = f"/uploads/history/{Path(record['uploaded_image_path']).name}"
    return record


def create_history_record(
    source_image_path: str | Path,
    *,
    prediction_datetime: str,
    model_used: str,
    grain_size_distribution: list[dict[str, Any]],
    csv_file_path: str | None = None,
) -> dict[str, Any]:
    """Copy a successful upload and persist its immutable prediction result."""
    initialize_prediction_history()
    source = Path(source_image_path)
    if not source.is_file():
        raise FileNotFoundError(f"Prediction image was not found: {source}")

    prediction_id = str(uuid4())
    destination = UPLOAD_DIRECTORY / f"{prediction_id}{source.suffix.lower()}"
    UPLOAD_DIRECTORY.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
    created_at = datetime.now(timezone.utc).isoformat()
    try:
        with _connection() as connection:
            connection.execute(
                """
                INSERT INTO prediction_history (
                    prediction_id, uploaded_image_path, prediction_datetime, model_used,
                    grain_size_distribution, csv_file_path, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    prediction_id,
                    str(destination.relative_to(PROJECT_ROOT)).replace("\\", "/"),
                    prediction_datetime,
                    model_used,
                    json.dumps(grain_size_distribution),
                    csv_file_path,
                    created_at,
                ),
            )
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    return get_history_record(prediction_id)


def list_history_records() -> list[dict[str, Any]]:
    """Return saved predictions from newest to oldest."""
    initialize_prediction_history()
    with _connection() as connection:
        rows = connection.execute("SELECT * FROM prediction_history ORDER BY created_at DESC").fetchall()
    return [_record(row) for row in rows]


def get_history_record(prediction_id: str) -> dict[str, Any] | None:
    """Return one complete prediction history record."""
    initialize_prediction_history()
    with _connection() as connection:
        row = connection.execute(
            "SELECT * FROM prediction_history WHERE prediction_id = ?", (prediction_id,)
        ).fetchone()
    return _record(row) if row else None


def delete_history_record(prediction_id: str) -> bool:
    """Remove one record and its stored image, if present."""
    record = get_history_record(prediction_id)
    if not record:
        return False
    with _connection() as connection:
        connection.execute("DELETE FROM prediction_history WHERE prediction_id = ?", (prediction_id,))
    (PROJECT_ROOT / record["uploaded_image_path"]).unlink(missing_ok=True)
    return True


def clear_history_records() -> int:
    """Remove every history record and all images referenced by those records."""
    records = list_history_records()
    with _connection() as connection:
        connection.execute("DELETE FROM prediction_history")
    for record in records:
        (PROJECT_ROOT / record["uploaded_image_path"]).unlink(missing_ok=True)
    return len(records)
