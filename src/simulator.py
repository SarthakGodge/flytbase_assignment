from __future__ import annotations

import json
from pathlib import Path
from typing import Any


DEFAULT_SCENARIO = Path(__file__).resolve().parents[1] / "data" / "sample_scenario.json"


def load_scenario(path: str | Path = DEFAULT_SCENARIO) -> dict[str, Any]:
    """Load and validate the JSON scenario used by the simulator."""
    scenario_path = Path(path)
    with scenario_path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return validate_scenario(payload)


def validate_scenario(payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict) or not isinstance(payload.get("frames"), list):
        raise ValueError("Scenario must be a JSON object containing a 'frames' list.")
    if not payload["frames"]:
        raise ValueError("Scenario contains no frames.")

    required = {"frame_id", "timestamp", "description", "telemetry"}
    seen_ids: set[str] = set()
    for index, frame in enumerate(payload["frames"], start=1):
        missing = required - set(frame)
        if missing:
            raise ValueError(f"Frame {index} is missing: {', '.join(sorted(missing))}")
        frame_id = str(frame["frame_id"])
        if frame_id in seen_ids:
            raise ValueError(f"Duplicate frame_id: {frame_id}")
        seen_ids.add(frame_id)
        if not str(frame["description"]).strip():
            raise ValueError(f"Frame {frame_id} has an empty description.")
        if not isinstance(frame["telemetry"], dict):
            raise ValueError(f"Frame {frame_id}: telemetry must be an object.")
        if not frame["telemetry"].get("location"):
            raise ValueError(f"Frame {frame_id}: telemetry.location is required.")
        # Parse early so malformed timestamps fail before any database writes.
        from datetime import datetime
        try:
            datetime.fromisoformat(str(frame["timestamp"]))
        except ValueError as exc:
            raise ValueError(f"Frame {frame_id} has an invalid ISO timestamp.") from exc

    payload["frames"] = sorted(payload["frames"], key=lambda item: item["timestamp"])
    payload.setdefault("scenario_name", "Uploaded monitoring scenario")
    return payload
