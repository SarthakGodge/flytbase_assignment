from __future__ import annotations

import re
from typing import Any


COLORS = ("blue", "white", "black", "dark", "red", "silver", "grey", "gray", "green", "yellow")
VEHICLE_WORDS = ("vehicle", "car", "truck", "van", "sedan", "pickup", "suv", "ford", "f150")
PERSON_WORDS = ("person", "man", "woman", "worker", "gardener", "individual", "someone")
ANIMAL_WORDS = ("dog", "cat", "animal")


def _contains_any(text: str, words: tuple[str, ...]) -> bool:
    return any(re.search(rf"\b{re.escape(word)}\b", text) for word in words)


def analyze_frame(frame: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract simple structured events from a text-described video frame.

    This is intentionally deterministic. It analyses the supplied frame description;
    it does not run a computer-vision model over pixels.
    """
    description = str(frame.get("description", "")).lower()
    telemetry = frame.get("telemetry", {})
    location = str(telemetry.get("location", "unknown")).lower()
    events: list[dict[str, Any]] = []

    # Explicitly empty frames must not be misclassified from phrases like "no person".
    if "empty" in description or ("no person" in description and "no vehicle" in description):
        return events

    if _contains_any(description, VEHICLE_WORDS):
        color = next((candidate for candidate in COLORS if re.search(rf"\b{candidate}\b", description)), "unknown")
        make = "ford" if re.search(r"\bford\b", description) else "unknown"
        model = "f150" if re.search(r"\bf[- ]?150\b", description) else "unknown"
        vehicle_kind = "truck" if any(word in description for word in ("truck", "pickup", "f150")) else (
            "van" if "van" in description else ("sedan" if "sedan" in description else "car")
        )
        activity = _infer_activity(description)
        events.append({
            "object_type": "vehicle",
            "attributes": {"color": color, "make": make, "model": model, "vehicle_kind": vehicle_kind},
            "activity": activity,
            "location": location,
            "confidence": 0.90,
            "evidence": frame.get("description", ""),
        })

    if _contains_any(description, PERSON_WORDS):
        activity = _infer_activity(description)
        events.append({
            "object_type": "person",
            "attributes": {"description_hint": _person_hint(description)},
            "activity": activity,
            "location": location,
            "confidence": 0.82,
            "evidence": frame.get("description", ""),
        })

    if _contains_any(description, ANIMAL_WORDS):
        events.append({
            "object_type": "animal",
            "attributes": {"kind": next((word for word in ANIMAL_WORDS if word in description), "animal")},
            "activity": _infer_activity(description),
            "location": location,
            "confidence": 0.80,
            "evidence": frame.get("description", ""),
        })

    return events


def _infer_activity(description: str) -> str:
    if any(term in description for term in ("entering", "entered", "arriving", "arrived")):
        return "entering"
    if any(term in description for term in ("leaving", "exiting", "departing", "walking away")):
        return "leaving"
    if any(term in description for term in ("standing", "loitering", "waiting", "still near", "without moving")):
        return "standing"
    if "parked" in description or "stopped" in description:
        return "parked"
    if "walking" in description or "walked" in description:
        return "walking"
    if "running" in description:
        return "running"
    if "empty" in description or "no person" in description or "no vehicle" in description:
        return "no_activity"
    return "observed"


def _person_hint(description: str) -> str:
    for word in ("gardener", "worker", "man", "woman"):
        if word in description:
            return word
    return "person"
