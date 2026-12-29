from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src.database import DEFAULT_DB_PATH, count_rows, fetch_all, get_overview, init_db
from src.pipeline import process_scenario
from src.query_engine import answer_question, get_alerts, get_events, query_frames
from src.simulator import DEFAULT_SCENARIO, load_scenario, validate_scenario
from src.summarizer import summarize_session


st.set_page_config(
    page_title="Drone Security Analyst",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .block-container {padding-top: 1.4rem; padding-bottom: 2.5rem; max-width: 1450px;}
    .hero {padding: 1.25rem 1.4rem; border: 1px solid rgba(55,183,165,.35); border-radius: 16px;
           background: linear-gradient(110deg, rgba(55,183,165,.14), rgba(55,183,165,.025)); margin-bottom: 1rem;}
    .hero-kicker {font-size: .74rem; letter-spacing: .14em; color: #80D8CB; font-weight: 700;}
    .hero-title {font-size: 2rem; font-weight: 750; margin: .25rem 0;}
    .hero-sub {color: #AAB8CA; font-size: .95rem;}
    .small-muted {color: #9BAAC0; font-size: .82rem;}
    div[data-testid="stMetric"] {background: rgba(255,255,255,.035); padding: .8rem 1rem; border: 1px solid rgba(255,255,255,.07); border-radius: 12px;}
    div[data-testid="stMetricLabel"] {color: #9BAAC0;}
    .alert-high {border-left: 4px solid #FF626D; padding: .75rem 1rem; background: rgba(255,98,109,.08); border-radius: 8px; margin: .5rem 0;}
    .alert-medium {border-left: 4px solid #F0B44D; padding: .75rem 1rem; background: rgba(240,180,77,.08); border-radius: 8px; margin: .5rem 0;}
</style>
""", unsafe_allow_html=True)


def ensure_seeded() -> None:
    init_db(DEFAULT_DB_PATH)
    if count_rows("frames", DEFAULT_DB_PATH) == 0:
        scenario = load_scenario(DEFAULT_SCENARIO)
        process_scenario(scenario, str(DEFAULT_DB_PATH))


def show_table(rows: list[dict], empty_message: str = "No records found.") -> None:
    if not rows:
        st.info(empty_message)
        return
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


ensure_seeded()

with st.sidebar:
    st.markdown("## 🛰️ Drone Security Analyst")
    st.caption("PROPERTY MONITORING · PROTOTYPE")
    page = st.radio(
        "Navigation",
        ["Overview", "Run Simulation", "Frame Explorer", "Event Logs", "Security Alerts", "Ask the Agent", "Architecture & Notes"],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("Data source")
    st.markdown("**Simulated frame descriptions + telemetry**")
    st.caption("This prototype analyses text descriptions. It does not ingest real video pixels or control a drone.")
    if st.button("↻ Reset to sample scenario", use_container_width=True):
        process_scenario(load_scenario(DEFAULT_SCENARIO), str(DEFAULT_DB_PATH))
        st.success("Sample scenario reprocessed.")
        st.rerun()

st.markdown("""
<div class="hero">
  <div class="hero-kicker">AGENTIC PROPERTY MONITORING</div>
  <div class="hero-title">Drone Security Analyst</div>
  <div class="hero-sub">Turn incoming frame descriptions and drone telemetry into indexed events, security alerts and searchable context.</div>
</div>
""", unsafe_allow_html=True)

overview = get_overview(DEFAULT_DB_PATH)

if page == "Overview":
    st.subheader("Monitoring overview")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Frames indexed", overview["frames"])
    c2.metric("Object events", overview["events"])
    c3.metric("Alerts", overview["alerts"])
    c4.metric("High priority", overview["high_alerts"])
    c5.metric("Vehicle observations", overview["vehicle_events"])

    left, right = st.columns([1.15, 1])
    with left:
        st.markdown("### Session summary")
        st.write(summarize_session(DEFAULT_DB_PATH))
        st.markdown("### Events by object type")
        counts = fetch_all("SELECT object_type, COUNT(*) AS observations FROM events GROUP BY object_type ORDER BY observations DESC", db_path=DEFAULT_DB_PATH)
        if counts:
            chart = pd.DataFrame(counts).set_index("object_type")
            st.bar_chart(chart, height=220)
        else:
            st.info("No object events have been indexed.")
    with right:
        st.markdown("### Latest security alerts")
        alerts = get_alerts(db_path=DEFAULT_DB_PATH)[:5]
        if not alerts:
            st.success("No alerts raised in this session.")
        for alert in alerts:
            css_class = "alert-high" if alert["severity"] == "HIGH" else "alert-medium"
            st.markdown(
                f"<div class='{css_class}'><b>{alert['severity']} · {alert['title']}</b><br>"
                f"<span class='small-muted'>{alert['timestamp']}</span><br>{alert['description']}<br><b>Suggested action:</b> {alert.get('recommendation', 'Review according to site policy.')}</div>",
                unsafe_allow_html=True,
            )
    st.markdown("### Recent indexed frames")
    recent = fetch_all("SELECT frame_id, timestamp, location, description, altitude_m, battery_pct FROM frames ORDER BY timestamp DESC LIMIT 6", db_path=DEFAULT_DB_PATH)
    show_table(recent)

elif page == "Run Simulation":
    st.subheader("Run a monitoring scenario")
    st.write("Process the bundled 18-frame scenario or upload your own JSON scenario using the same schema.")
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### Bundled demonstration")
        st.caption("Includes normal vehicle movement, a repeated blue Ford F150 visit, a restricted-area observation, overnight loitering, an after-hours vehicle entry and a low-battery event.")
        if st.button("Run sample scenario", type="primary", use_container_width=True):
            result = process_scenario(load_scenario(DEFAULT_SCENARIO), str(DEFAULT_DB_PATH))
            st.session_state["last_run"] = result
            st.success("Sample scenario processed and indexed.")
    with col_b:
        st.markdown("#### Upload custom scenario")
        uploaded = st.file_uploader("Choose a JSON scenario", type=["json"], help="The file must contain a frames array with frame_id, timestamp, description and telemetry.")
        if uploaded is not None:
            try:
                custom_scenario = validate_scenario(json.loads(uploaded.getvalue().decode("utf-8")))
                st.caption(f"Validated: {custom_scenario.get('scenario_name')} · {len(custom_scenario['frames'])} frames")
                if st.button("Process uploaded scenario", use_container_width=True):
                    result = process_scenario(custom_scenario, str(DEFAULT_DB_PATH))
                    st.session_state["last_run"] = result
                    st.success("Uploaded scenario processed and indexed.")
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
                st.error(f"Scenario validation failed: {exc}")
    if "last_run" in st.session_state:
        st.markdown("### Last processing result")
        st.json(st.session_state["last_run"])
    st.markdown("### Current scenario data")
    frames = fetch_all("SELECT frame_id, timestamp, description, location, altitude_m, battery_pct FROM frames ORDER BY timestamp", db_path=DEFAULT_DB_PATH)
    show_table(frames)

elif page == "Frame Explorer":
    st.subheader("Frame-by-frame index")
    locations = fetch_all("SELECT DISTINCT location FROM frames ORDER BY location", db_path=DEFAULT_DB_PATH)
    location_options = ["all"] + [row["location"] for row in locations]
    f1, f2, f3 = st.columns([1, 1, 1.3])
    with f1:
        object_type = st.selectbox("Detected object", ["all", "vehicle", "person", "animal"])
    with f2:
        location = st.selectbox("Location", location_options)
    with f3:
        keyword = st.text_input("Description contains", placeholder="e.g. Ford, gate, standing")
    t1, t2 = st.columns(2)
    with t1:
        start_time = st.text_input("From timestamp (optional)", placeholder="2026-12-01T12:00:00+05:30")
    with t2:
        end_time = st.text_input("To timestamp (optional)", placeholder="2026-12-01T18:00:00+05:30")
    invalid_time = False
    for label, value in (("From", start_time), ("To", end_time)):
        if value.strip():
            try:
                from datetime import datetime
                datetime.fromisoformat(value.strip())
            except ValueError:
                st.error(f"{label} timestamp must be valid ISO-8601, for example 2026-12-01T12:00:00+05:30.")
                invalid_time = True
    if start_time.strip() and end_time.strip() and start_time > end_time:
        st.error("The start timestamp must be earlier than the end timestamp.")
        invalid_time = True
    rows = [] if invalid_time else query_frames(
        object_type=object_type, location=location, keyword=keyword,
        start_time=start_time.strip(), end_time=end_time.strip(), db_path=DEFAULT_DB_PATH
    )
    st.caption(f"{len(rows)} indexed frame(s) match the filters.")
    show_table(rows, "No frames match those filters.")
    st.markdown("### Frame evidence")
    if rows:
        chosen_id = st.selectbox("Inspect frame", [row["frame_id"] for row in rows])
        chosen = next(row for row in rows if row["frame_id"] == chosen_id)
        st.info(f"**{chosen['timestamp']}** · {chosen['location']} · {chosen['description']}")
        st.write({"latitude": chosen["latitude"], "longitude": chosen["longitude"], "altitude_m": chosen["altitude_m"], "battery_pct": chosen["battery_pct"], "detected_objects": chosen["detected_objects"]})
        linked_events = fetch_all("SELECT object_type, attributes_json, activity, object_key, occurrence_count, confidence FROM events WHERE frame_id = ?", (chosen_id,), DEFAULT_DB_PATH)
        for event in linked_events:
            event["attributes"] = json.loads(event.pop("attributes_json"))
        show_table(linked_events, "No objects were extracted from this frame description.")

elif page == "Event Logs":
    st.subheader("Detected objects and activities")
    e1, e2 = st.columns(2)
    with e1:
        event_type = st.selectbox("Object type", ["all", "vehicle", "person", "animal"])
    with e2:
        event_keyword = st.text_input("Filter by description", placeholder="e.g. blue, Ford, walking")
    events = get_events(object_type=event_type, keyword=event_keyword, db_path=DEFAULT_DB_PATH)
    for event in events:
        event["attributes"] = json.loads(event.pop("attributes_json"))
    st.caption(f"{len(events)} event record(s)")
    show_table(events)
    st.markdown("### Repeated object observations")
    repeated = fetch_all("""
        SELECT object_key, object_type, MAX(occurrence_count) AS observations,
               MIN(first_seen) AS first_seen, MAX(timestamp) AS last_observed
        FROM events GROUP BY object_key HAVING MAX(occurrence_count) > 1
        ORDER BY observations DESC
    """, db_path=DEFAULT_DB_PATH)
    show_table(repeated, "No repeated objects in this scenario.")

elif page == "Security Alerts":
    st.subheader("Security and safety alerts")
    severity = st.selectbox("Severity", ["all", "HIGH", "MEDIUM"])
    alerts = get_alerts(severity=severity, db_path=DEFAULT_DB_PATH)
    st.caption(f"{len(alerts)} alert(s)")
    for alert in alerts:
        css_class = "alert-high" if alert["severity"] == "HIGH" else "alert-medium"
        with st.container(border=True):
            st.markdown(f"<div class='{css_class}'><b>{alert['severity']} · {alert['title']}</b><br><span class='small-muted'>{alert['timestamp']} · {alert['alert_type']}</span><br>{alert['description']}</div>", unsafe_allow_html=True)
            st.markdown("**Recommended next step:** " + alert.get("recommendation", "Review the evidence and follow site policy."))
            st.caption("Evidence frames: " + ", ".join(alert["evidence_frame_ids"]))
            if alert["evidence_frame_ids"]:
                evidence_id = alert["evidence_frame_ids"][0]
                evidence = fetch_all("SELECT description, location, altitude_m, battery_pct FROM frames WHERE frame_id = ?", (evidence_id,), DEFAULT_DB_PATH)
                if evidence:
                    st.write(f"Evidence ({evidence_id}): {evidence[0]['description']}")

elif page == "Ask the Agent":
    st.subheader("Ask questions about this monitoring session")
    st.caption("Answers are grounded in the SQLite event and alert index. This prototype uses retrieval and deterministic response templates rather than an external LLM.")
    examples = [
        "When did the blue Ford F150 enter?",
        "Did anyone loiter near the main gate?",
        "Show after-hours vehicle alerts.",
        "What people were detected?",
        "Show restricted-area alerts.",
    ]
    st.markdown("**Try a question**")
    cols = st.columns(len(examples))
    for idx, prompt in enumerate(examples):
        with cols[idx]:
            if st.button(prompt, key=f"example_{idx}", use_container_width=True):
                st.session_state["pending_question"] = prompt
    if "messages" not in st.session_state:
        st.session_state["messages"] = []
    for message in st.session_state["messages"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    typed_question = st.chat_input("Ask about objects, events, timestamps or alerts...")
    question = typed_question or st.session_state.pop("pending_question", None)
    if question:
        st.session_state["messages"].append({"role": "user", "content": question})
        result = answer_question(question, DEFAULT_DB_PATH)
        st.session_state["messages"].append({"role": "assistant", "content": result["answer"]})
        st.rerun()

elif page == "Architecture & Notes":
    st.subheader("How the prototype works")
    st.markdown("""
    1. **Ingestion:** the simulator supplies timestamped frame descriptions and telemetry.
    2. **Analysis:** the analyzer extracts object type, visible attributes and activity from each description.
    3. **Context:** the context manager assigns a stable key to repeated vehicle attributes and short-gap person observations.
    4. **Rules:** the alert engine evaluates loitering, restricted-area access, after-hours vehicle entry, low battery and altitude limits.
    5. **Indexing:** frames, object events and alerts are written to SQLite with timestamp/object/location indexes.
    6. **Agent interface:** the dashboard queries the index and returns evidence-backed answers.
    """)
    st.markdown("### Alert rules in this build")
    show_table([
        {"Rule": "Person loitering", "Condition": "At least two standing observations at the same monitored gate track spanning 3+ minutes", "Severity": "HIGH"},
        {"Rule": "Restricted-area person", "Condition": "Person event with restricted_yard / restricted_area / equipment_yard telemetry location", "Severity": "HIGH"},
        {"Rule": "After-hours vehicle", "Condition": "Vehicle entering between 22:00 and 06:00", "Severity": "MEDIUM"},
        {"Rule": "Low battery", "Condition": "Drone battery telemetry below 20%", "Severity": "MEDIUM"},
        {"Rule": "Altitude limit", "Condition": "Drone altitude above 120 m", "Severity": "HIGH"},
    ])
    st.markdown("### Scope and limitations")
    st.warning("The prototype processes text descriptions of simulated frames, not raw video or live drone telemetry. Object identity is heuristic: a repeated vehicle is matched from its described attributes, and a person track is approximated from same-location observations close in time. These are not biometric or visual identity claims.")
    st.markdown("### Production evolution")
    st.write("Replace the text-description analyzer with a video ingestion service and a validated object detector / vision-language model; add tracker IDs, event streaming, durable PostgreSQL or time-series storage, object storage for frame clips, authentication, audit logs, alert acknowledgement, role-based access and monitoring. Keep the alert policy separate from the perception model so rules can be tested and changed independently.")
    st.markdown("### Database indexes")
    st.code("""CREATE INDEX idx_frames_timestamp ON frames(timestamp);
CREATE INDEX idx_frames_location ON frames(location);
CREATE INDEX idx_events_type_timestamp ON events(object_type, timestamp);
CREATE INDEX idx_events_object_key ON events(object_key);
CREATE INDEX idx_alerts_severity ON alerts(severity);""", language="sql")

st.divider()
st.markdown("<div class='small-muted'>FlytBase Agentic AI Engineer assignment prototype · Synthetic scenario · Not a flight-control system</div>", unsafe_allow_html=True)
