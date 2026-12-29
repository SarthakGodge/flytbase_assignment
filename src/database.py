from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any


DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "drone_security.db"


class ClosingConnection(sqlite3.Connection):
    """Connection that commits/rolls back and always closes on context exit."""

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            return super().__exit__(exc_type, exc_value, traceback)
        finally:
            self.close()


def get_connection(db_path: str | Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(path), check_same_thread=False, factory=ClosingConnection)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db(db_path: str | Path = DEFAULT_DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS frames (
                frame_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                description TEXT NOT NULL,
                location TEXT NOT NULL,
                latitude REAL,
                longitude REAL,
                altitude_m REAL,
                battery_pct REAL,
                source TEXT NOT NULL DEFAULT 'simulated',
                processed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                frame_id TEXT NOT NULL REFERENCES frames(frame_id) ON DELETE CASCADE,
                timestamp TEXT NOT NULL,
                object_type TEXT NOT NULL,
                attributes_json TEXT NOT NULL,
                activity TEXT NOT NULL,
                location TEXT NOT NULL,
                object_key TEXT NOT NULL,
                occurrence_count INTEGER NOT NULL,
                first_seen TEXT NOT NULL,
                confidence REAL NOT NULL,
                evidence TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS alerts (
                alert_key TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                severity TEXT NOT NULL,
                alert_type TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                evidence_frame_ids_json TEXT NOT NULL,
                recommendation TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'OPEN'
            );
            CREATE INDEX IF NOT EXISTS idx_frames_timestamp ON frames(timestamp);
            CREATE INDEX IF NOT EXISTS idx_frames_location ON frames(location);
            CREATE INDEX IF NOT EXISTS idx_events_type_timestamp ON events(object_type, timestamp);
            CREATE INDEX IF NOT EXISTS idx_events_object_key ON events(object_key);
            CREATE INDEX IF NOT EXISTS idx_events_location ON events(location);
            CREATE INDEX IF NOT EXISTS idx_alerts_timestamp ON alerts(timestamp);
            CREATE INDEX IF NOT EXISTS idx_alerts_severity ON alerts(severity);
        """)
        alert_columns = {row["name"] for row in conn.execute("PRAGMA table_info(alerts)").fetchall()}
        if "recommendation" not in alert_columns:
            conn.execute("ALTER TABLE alerts ADD COLUMN recommendation TEXT NOT NULL DEFAULT ''")


def clear_database(db_path: str | Path = DEFAULT_DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM alerts")
        conn.execute("DELETE FROM events")
        conn.execute("DELETE FROM frames")


def save_frame(frame: dict[str, Any], db_path: str | Path = DEFAULT_DB_PATH) -> None:
    telemetry = frame.get("telemetry", {})
    with get_connection(db_path) as conn:
        conn.execute("""
            INSERT OR REPLACE INTO frames
            (frame_id, timestamp, description, location, latitude, longitude, altitude_m, battery_pct, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            str(frame["frame_id"]), str(frame["timestamp"]), str(frame["description"]),
            str(telemetry.get("location", "unknown")), telemetry.get("latitude"),
            telemetry.get("longitude"), telemetry.get("altitude_m"), telemetry.get("battery_pct"),
            str(frame.get("source", "simulated")),
        ))


def save_event(frame_id: str, timestamp: str, event: dict[str, Any], db_path: str | Path = DEFAULT_DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute("""
            INSERT INTO events
            (frame_id, timestamp, object_type, attributes_json, activity, location, object_key,
             occurrence_count, first_seen, confidence, evidence)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            frame_id, timestamp, event["object_type"], json.dumps(event.get("attributes", {}), sort_keys=True),
            event["activity"], event["location"], event["object_key"], event["occurrence_count"],
            event["first_seen"], float(event.get("confidence", 0.0)), str(event.get("evidence", "")),
        ))


def save_alert(alert: dict[str, Any], db_path: str | Path = DEFAULT_DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute("""
            INSERT OR REPLACE INTO alerts
            (alert_key, timestamp, severity, alert_type, title, description, evidence_frame_ids_json, recommendation, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            alert["alert_key"], alert["timestamp"], alert["severity"], alert["alert_type"],
            alert["title"], alert["description"], json.dumps(alert["evidence_frame_ids"]), alert.get("recommendation", ""), alert.get("status", "OPEN"),
        ))


def fetch_all(query: str, params: tuple[Any, ...] = (), db_path: str | Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    with get_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]


def count_rows(table: str, db_path: str | Path = DEFAULT_DB_PATH) -> int:
    allowed = {"frames", "events", "alerts"}
    if table not in allowed:
        raise ValueError("Unsupported table name")
    with get_connection(db_path) as conn:
        return int(conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0])


def get_overview(db_path: str | Path = DEFAULT_DB_PATH) -> dict[str, Any]:
    with get_connection(db_path) as conn:
        return {
            "frames": conn.execute("SELECT COUNT(*) FROM frames").fetchone()[0],
            "events": conn.execute("SELECT COUNT(*) FROM events").fetchone()[0],
            "alerts": conn.execute("SELECT COUNT(*) FROM alerts").fetchone()[0],
            "high_alerts": conn.execute("SELECT COUNT(*) FROM alerts WHERE severity = 'HIGH'").fetchone()[0],
            "vehicle_events": conn.execute("SELECT COUNT(*) FROM events WHERE object_type = 'vehicle'").fetchone()[0],
            "people_events": conn.execute("SELECT COUNT(*) FROM events WHERE object_type = 'person'").fetchone()[0],
        }
