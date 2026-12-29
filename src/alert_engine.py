from __future__ import annotations

from collections import defaultdict
from datetime import datetime
from typing import Any


AFTER_HOURS_START = 22
AFTER_HOURS_END = 6
LOITERING_THRESHOLD_MINUTES = 3
LOITERING_LOCATIONS = {"main_gate", "gate", "entrance", "front_gate"}


def evaluate_alerts(frames: list[dict[str, Any]], events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Evaluate configurable safety/security rules over the full processed session."""
    alerts: list[dict[str, Any]] = []

    for frame in frames:
        telemetry = frame.get("telemetry", {})
        battery = telemetry.get("battery_pct")
        altitude = telemetry.get("altitude_m")
        frame_id = str(frame["frame_id"])
        if battery is not None and float(battery) < 20:
            alerts.append(_alert(
                f"low_battery:{frame_id}", frame["timestamp"], "MEDIUM", "DRONE_LOW_BATTERY",
                "Drone battery is below 20%",
                f"Battery reported at {battery}% while monitoring {telemetry.get('location', 'unknown')}.",
                [frame_id],
                "Notify the operator and follow the approved return-to-dock or battery-swap procedure for the site. Do not continue a mission below the configured threshold."
            ))
        if altitude is not None and float(altitude) > 120:
            alerts.append(_alert(
                f"high_altitude:{frame_id}", frame["timestamp"], "HIGH", "DRONE_ALTITUDE_LIMIT",
                "Drone altitude exceeds configured limit",
                f"Telemetry reports altitude of {altitude} m; configured limit is 120 m.",
                [frame_id],
                "Notify the remote operator and follow the site's approved altitude-correction procedure."
            ))

    for event in events:
        timestamp = datetime.fromisoformat(event["timestamp"])
        hour = timestamp.hour
        if event["object_type"] == "vehicle" and event["activity"] == "entering" and (hour >= AFTER_HOURS_START or hour < AFTER_HOURS_END):
            frame_id = event["frame_id"]
            alerts.append(_alert(
                f"after_hours:{frame_id}:{event['object_key']}", event["timestamp"], "MEDIUM", "AFTER_HOURS_VEHICLE_ENTRY",
                "Vehicle entered the property after hours",
                f"A {event['attributes'].get('color', 'unknown-color')} {event['attributes'].get('vehicle_kind', 'vehicle')} was described entering {event['location']} at {timestamp.strftime('%H:%M')}.",
                [frame_id],
                "Check the approved delivery or visitor schedule. If the entry is not authorised, notify the on-duty guard and preserve the linked frame."
            ))
        if event["object_type"] == "person" and event["location"] in {"restricted_yard", "restricted_area", "equipment_yard"}:
            frame_id = event["frame_id"]
            alerts.append(_alert(
                f"restricted_area:{frame_id}:{event['object_key']}", event["timestamp"], "HIGH", "PERSON_IN_RESTRICTED_AREA",
                "Person detected in restricted area",
                f"A person was described in {event['location']} ({event['activity']}). Verify whether the access is authorised.",
                [frame_id],
                "Verify access authorisation and ask an on-site guard to inspect the restricted area. Preserve the linked frame for review."
            ))

    # Loitering requires multiple stationary observations at a monitored entrance.
    person_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for event in events:
        if (event["object_type"] == "person"
                and event["activity"] == "standing"
                and event["location"] in LOITERING_LOCATIONS):
            person_groups[event["object_key"]].append(event)

    for object_key, observations in person_groups.items():
        observations.sort(key=lambda item: item["timestamp"])
        start = datetime.fromisoformat(observations[0]["timestamp"])
        end = datetime.fromisoformat(observations[-1]["timestamp"])
        duration_minutes = (end - start).total_seconds() / 60
        if len(observations) >= 2 and duration_minutes >= LOITERING_THRESHOLD_MINUTES:
            evidence = [item["frame_id"] for item in observations]
            alert_time = observations[-1]["timestamp"]
            alerts.append(_alert(
                f"loitering:{object_key}:{observations[0]['frame_id']}", alert_time, "HIGH", "PERSON_LOITERING",
                "Person loitering near main gate",
                f"The same simulated person track was observed standing near {observations[0]['location']} for {duration_minutes:.0f} minutes across {len(observations)} frames. Review the evidence frames.",
                evidence,
                "Ask a guard to verify the situation using an independent camera or patrol. Preserve the linked observations; do not treat a text description alone as proof of intent."
            ))

    unique = {item["alert_key"]: item for item in alerts}
    return sorted(unique.values(), key=lambda item: item["timestamp"])


def _alert(alert_key: str, timestamp: str, severity: str, alert_type: str,
           title: str, description: str, evidence_frame_ids: list[str],
           recommendation: str) -> dict[str, Any]:
    return {
        "alert_key": alert_key,
        "timestamp": timestamp,
        "severity": severity,
        "alert_type": alert_type,
        "title": title,
        "description": description,
        "evidence_frame_ids": evidence_frame_ids,
        "recommendation": recommendation,
        "status": "OPEN",
    }
