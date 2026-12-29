from __future__ import annotations

import json
import re
from typing import Any

from .database import DEFAULT_DB_PATH, fetch_all


def query_frames(object_type: str = "all", location: str = "all", keyword: str = "",
                 start_time: str = "", end_time: str = "", db_path=DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    sql = """
        SELECT f.frame_id, f.timestamp, f.description, f.location, f.latitude, f.longitude,
               f.altitude_m, f.battery_pct,
               GROUP_CONCAT(DISTINCT e.object_type) AS detected_objects
        FROM frames f LEFT JOIN events e ON f.frame_id = e.frame_id WHERE 1=1
    """
    params: list[Any] = []
    if object_type != "all":
        sql += " AND e.object_type = ?"
        params.append(object_type)
    if location != "all":
        sql += " AND f.location = ?"
        params.append(location)
    if keyword.strip():
        sql += " AND LOWER(f.description) LIKE ?"
        params.append(f"%{keyword.strip().lower()}%")
    if start_time:
        sql += " AND f.timestamp >= ?"
        params.append(start_time)
    if end_time:
        sql += " AND f.timestamp <= ?"
        params.append(end_time)
    sql += " GROUP BY f.frame_id ORDER BY f.timestamp"
    return fetch_all(sql, tuple(params), db_path)


def get_events(object_type: str = "all", keyword: str = "", db_path=DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    sql = """
        SELECT e.*, f.description AS frame_description
        FROM events e JOIN frames f ON e.frame_id = f.frame_id WHERE 1=1
    """
    params: list[Any] = []
    if object_type != "all":
        sql += " AND e.object_type = ?"
        params.append(object_type)
    if keyword.strip():
        sql += " AND LOWER(f.description) LIKE ?"
        params.append(f"%{keyword.strip().lower()}%")
    sql += " ORDER BY e.timestamp"
    return fetch_all(sql, tuple(params), db_path)


def get_alerts(severity: str = "all", db_path=DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    sql = "SELECT * FROM alerts"
    params: tuple[Any, ...] = ()
    if severity != "all":
        sql += " WHERE severity = ?"
        params = (severity.upper(),)
    sql += " ORDER BY timestamp DESC"
    rows = fetch_all(sql, params, db_path)
    for row in rows:
        row["evidence_frame_ids"] = json.loads(row.pop("evidence_frame_ids_json"))
    return rows


def answer_question(question: str, db_path=DEFAULT_DB_PATH) -> dict[str, Any]:
    """Small retrieval-backed assistant for the indexed monitoring session."""
    q = question.lower().strip()
    if not q:
        return {"answer": "Ask a question about the processed monitoring session.", "rows": []}

    if any(word in q for word in ("alert", "loiter", "restricted", "suspicious", "after hours", "after-hours")):
        alerts = get_alerts(db_path=db_path)
        filtered = alerts
        if "loiter" in q:
            filtered = [item for item in alerts if "LOITER" in item["alert_type"]]
        elif "restricted" in q:
            filtered = [item for item in alerts if "RESTRICTED" in item["alert_type"]]
        elif "after hours" in q or "after-hours" in q:
            filtered = [item for item in alerts if "AFTER_HOURS" in item["alert_type"]]
        if not filtered:
            return {"answer": "No matching alerts were found in the indexed session.", "rows": []}
        lines = [f"{item['severity']} - {item['title']} at {item['timestamp']} ({item['alert_type']})." for item in filtered]
        return {"answer": f"I found {len(filtered)} matching alert(s):\n" + "\n".join(lines), "rows": filtered}

    object_type = "all"
    if any(word in q for word in ("truck", "vehicle", "car", "van", "ford", "f150")):
        object_type = "vehicle"
    elif any(word in q for word in ("person", "people", "worker", "human")):
        object_type = "person"
    elif any(word in q for word in ("animal", "dog", "cat")):
        object_type = "animal"

    keyword = ""
    for candidate in ("f150", "ford", "truck", "van", "blue", "white", "garage", "garden", "gate", "restricted"):
        if candidate in q:
            keyword = candidate
            break

    rows = get_events(object_type=object_type, keyword=keyword, db_path=db_path)
    if "enter" in q or "arriv" in q:
        rows = [row for row in rows if row["activity"] == "entering"]
    elif "leav" in q or "exit" in q or "depart" in q:
        rows = [row for row in rows if row["activity"] == "leaving"]
    if "truck" in q:
        rows = [row for row in rows if row["object_type"] != "vehicle" or json.loads(row["attributes_json"]).get("vehicle_kind") == "truck"]
    if "midnight" in q or "after midnight" in q:
        rows = [row for row in rows if 0 <= int(row["timestamp"][11:13]) < 6]
    if not rows:
        if object_type == "all" and not keyword:
            rows = get_events(db_path=db_path)
        else:
            return {"answer": "I could not find matching observations in the indexed session. Try asking about trucks, people, the gate, the garage, or alerts.", "rows": []}

    lines = []
    for row in rows[:12]:
        attrs = json.loads(row["attributes_json"])
        label = " ".join(str(value) for value in attrs.values() if value and value != "unknown")
        lines.append(f"{row['timestamp']} - {row['object_type']} {label} {row['activity']} at {row['location']} (frame {row['frame_id']}).")
    if len(rows) > 12:
        lines.append(f"...and {len(rows) - 12} more matching observations.")
    return {"answer": f"I found {len(rows)} matching observation(s):\n" + "\n".join(lines), "rows": rows}
