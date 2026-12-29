from __future__ import annotations

from datetime import datetime
from typing import Any


class ContextManager:
    """Maintains lightweight object identity and repeated-observation context."""

    def __init__(self, person_gap_minutes: int = 10) -> None:
        self.person_gap_minutes = person_gap_minutes
        self.seen: dict[str, dict[str, Any]] = {}
        self.person_tracks: dict[str, dict[str, Any]] = {}
        self.person_counter = 0

    def enrich(self, event: dict[str, Any], timestamp: str, frame_id: str) -> dict[str, Any]:
        observed_at = datetime.fromisoformat(timestamp)
        enriched = dict(event)
        attributes = event.get("attributes", {})

        if event["object_type"] == "vehicle":
            color = attributes.get("color", "unknown")
            make = attributes.get("make", "unknown")
            model = attributes.get("model", "unknown")
            kind = attributes.get("vehicle_kind", "vehicle")
            object_key = f"vehicle:{color}:{make}:{model}" if make != "unknown" or model != "unknown" else f"vehicle:{color}:{kind}"
        elif event["object_type"] == "person":
            location = event.get("location", "unknown")
            previous = self.person_tracks.get(location)
            keep_track = False
            if previous:
                gap = (observed_at - previous["last_seen"]).total_seconds() / 60
                keep_track = 0 <= gap <= self.person_gap_minutes
            if keep_track:
                object_key = previous["object_key"]
                previous["last_seen"] = observed_at
            else:
                self.person_counter += 1
                object_key = f"person:{location}:{self.person_counter}"
                self.person_tracks[location] = {"object_key": object_key, "last_seen": observed_at}
        else:
            object_key = f"{event['object_type']}:{attributes}"

        previous_seen = self.seen.get(object_key)
        occurrence_count = (previous_seen["occurrence_count"] + 1) if previous_seen else 1
        first_seen = previous_seen["first_seen"] if previous_seen else timestamp
        self.seen[object_key] = {
            "occurrence_count": occurrence_count,
            "first_seen": first_seen,
            "last_seen": timestamp,
            "last_frame_id": frame_id,
        }
        enriched.update({
            "object_key": object_key,
            "occurrence_count": occurrence_count,
            "first_seen": first_seen,
            "last_seen": timestamp,
            "is_repeat_observation": occurrence_count > 1,
        })
        return enriched
