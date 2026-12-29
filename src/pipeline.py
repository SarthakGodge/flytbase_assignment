from __future__ import annotations

from typing import Any

from .alert_engine import evaluate_alerts
from .analyzer import analyze_frame
from .context_manager import ContextManager
from .database import clear_database, init_db, save_alert, save_event, save_frame
from .simulator import validate_scenario


def process_scenario(payload: dict[str, Any], db_path: str | None = None) -> dict[str, int | str]:
    """Run ingestion -> analysis -> context -> indexing -> alert evaluation."""
    scenario = validate_scenario(payload)
    frames = scenario["frames"]
    init_db(db_path) if db_path else init_db()
    clear_database(db_path) if db_path else clear_database()
    memory = ContextManager()
    all_events: list[dict[str, Any]] = []

    for frame in frames:
        frame_id = str(frame["frame_id"])
        timestamp = str(frame["timestamp"])
        save_frame(frame, db_path) if db_path else save_frame(frame)
        for raw_event in analyze_frame(frame):
            enriched = memory.enrich(raw_event, timestamp, frame_id)
            enriched["frame_id"] = frame_id
            enriched["timestamp"] = timestamp
            all_events.append(enriched)
            save_event(frame_id, timestamp, enriched, db_path) if db_path else save_event(frame_id, timestamp, enriched)

    alerts = evaluate_alerts(frames, all_events)
    for alert in alerts:
        save_alert(alert, db_path) if db_path else save_alert(alert)

    return {
        "scenario_name": str(scenario.get("scenario_name", "Monitoring scenario")),
        "frames_processed": len(frames),
        "events_created": len(all_events),
        "alerts_created": len(alerts),
        "high_alerts": sum(1 for alert in alerts if alert["severity"] == "HIGH"),
    }
