from __future__ import annotations

from .database import DEFAULT_DB_PATH, fetch_all


def summarize_session(db_path=DEFAULT_DB_PATH) -> str:
    overview = fetch_all("SELECT object_type, COUNT(*) AS count FROM events GROUP BY object_type ORDER BY object_type", db_path=db_path)
    alerts = fetch_all("SELECT severity, title FROM alerts ORDER BY timestamp", db_path=db_path)
    frames = fetch_all("SELECT COUNT(*) AS count, MIN(timestamp) AS first_time, MAX(timestamp) AS last_time FROM frames", db_path=db_path)
    if not frames or not frames[0]["count"]:
        return "No monitoring session has been processed yet."
    counts = {row["object_type"]: row["count"] for row in overview}
    object_summary = ", ".join(f"{count} {kind} observations" for kind, count in counts.items()) or "no object events"
    alert_summary = f"{len(alerts)} alert(s) were raised" if alerts else "no alerts were raised"
    first = frames[0]["first_time"]
    last = frames[0]["last_time"]
    return (f"The simulated monitoring session processed {frames[0]['count']} frames from {first} to {last}, "
            f"recorded {object_summary}, and raised {alert_summary}; notable risks include "
            + (", ".join(item["title"] for item in alerts[:3]) if alerts else "no rule-triggered security events") + ".")
