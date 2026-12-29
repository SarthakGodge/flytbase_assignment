# Drone Security Analyst Agent

**FlytBase Agentic AI Engineer - Assignment Prototype**  
**Prepared by:** [Candidate name]  
**Application URL:** [Add deployed URL after deployment]  
**Report date:** [Add submission date]

## 1. Executive summary

This prototype demonstrates a property-monitoring analyst that converts timestamped simulated drone observations into structured object events, cross-frame context, searchable frame records and security/safety alerts. The implementation uses Python, Streamlit and SQLite. The assignment permits text descriptions to simulate video frames, so the prototype accepts descriptions such as "Blue Ford F150 truck entering the main gate" together with timestamped telemetry.

The bundled scenario contains 18 frames covering daytime and overnight activity. The verified backend pipeline indexes 18 frames and creates 16 object-event records. It raises four alerts: two high-priority alerts (restricted-area person and gate loitering) and two medium-priority alerts (after-hours vehicle entry and low drone battery). Ten automated tests pass.

This is a simulation prototype. It does not ingest raw video pixels, connect to a physical drone or perform flight control. Object matching is heuristic and based only on the supplied text attributes and timestamps.

## 2. Feature specification

### Value to a property owner

A property owner or security operator needs a concise timeline of what was observed, the ability to search past observations, and timely notification when configured security or safety conditions occur. The prototype demonstrates those workflows from a repeatable simulated input stream.

### Key requirements

1. **Observation processing and context:** validate timestamped frame descriptions and telemetry, identify described objects/activities, and associate repeated observations across a session.
2. **Security and safety response:** evaluate independent rules for loitering, restricted-area access, after-hours vehicle entry, low battery and excessive altitude; raise alerts with severity, supporting frame IDs and recommended next steps.
3. **Queryable evidence:** store each frame, telemetry and extracted event in SQLite; support search by object type, text, location and timestamp.

## 3. Architecture and data flow

![System architecture](architecture.png)

The pipeline is deliberately modular:

1. **Input and validation:** `simulator.py` loads JSON frames and validates required fields, unique frame IDs, ISO-8601 timestamps and telemetry location. Frames are sorted by timestamp.
2. **Frame analysis:** `analyzer.py` extracts object type, attributes and activity from each text description. The current parser recognises people, vehicles and animals, and activities including entering, leaving, standing, walking and parked.
3. **Context memory:** `context_manager.py` maintains occurrence count, first/last-seen timestamps and an object key. Vehicle matching uses described colour/make/model/type. Person continuity is approximated from a same-location, short-time-gap heuristic.
4. **Alert policy:** `alert_engine.py` evaluates the whole session and emits evidence-linked alerts. Keeping policy code separate from perception makes rule changes independently testable.
5. **Index and retrieval:** `database.py` writes frames, events and alerts to SQLite. `query_engine.py` retrieves matching records for filters and follow-up questions.
6. **Presentation:** `app.py` displays the monitoring overview, frames, events, alerts, context and retrieval answers in Streamlit.

### Storage model

- **frames:** frame ID, timestamp, description, location, latitude, longitude, altitude, battery and source.
- **events:** frame ID, timestamp, object type, extracted attributes, activity, location, object key, occurrence count, first-seen timestamp, confidence and evidence description.
- **alerts:** alert key, timestamp, severity, alert type, title, description, evidence frame IDs, recommendation and status.

Indexes are created for frame timestamp/location, event object type/timestamp/object key/location, and alert timestamp/severity.

## 4. Scenario and assumptions

The synthetic property scenario contains 18 timestamped frames over a daytime and overnight monitoring period. It includes a white sedan, repeated blue Ford F150 observations, routine pedestrian movement, a person in a restricted equipment yard, a person standing near the main gate over multiple observations, an after-hours delivery van and a low-battery telemetry reading.

Assumptions:

- Descriptions are pre-generated labels for simulated frames, not model-generated captions from image pixels.
- Telemetry location identifies the area being monitored in the frame; coordinates are illustrative property coordinates.
- Timestamps contain an explicit UTC offset (`+05:30`) and are processed as ISO-8601 values.
- Repeated vehicle identity is only a match on described attributes. Two real vehicles with identical descriptions could be merged incorrectly.
- A person track is a heuristic based on same-location observations within a ten-minute gap. It is not a visual identity match.
- The three-minute loitering policy requires at least two `standing` observations at a configured gate location. A real deployment would require a tracker, confidence thresholds and policy tuning.
- Alert rules are demonstration policies; a real site owner must approve thresholds, restricted zones, operating hours and escalation paths.

## 5. Alert rules and recommendations

| Alert | Trigger | Severity | Suggested response |
|---|---|---|---|
| Person loitering | At least two standing observations for one simulated track at a monitored gate, spanning 3+ minutes | HIGH | Verify using an independent camera or guard patrol; preserve the evidence frames. |
| Person in restricted area | Person event located in `restricted_yard`, `restricted_area` or `equipment_yard` | HIGH | Verify access authorisation and ask an on-site guard to inspect. |
| After-hours vehicle entry | Vehicle described entering between 22:00 and 06:00 | MEDIUM | Check the approved visitor/delivery schedule and notify the on-duty guard if unapproved. |
| Low drone battery | Telemetry battery below 20% | MEDIUM | Notify the operator and follow the approved return-to-dock or battery-swap procedure. |
| Altitude limit | Telemetry altitude above 120 metres | HIGH | Notify the operator and follow the site's approved altitude-correction procedure. |

A detection is not automatically an alert. For example, ordinary walking near the garden is logged as an event but does not trigger loitering.

## 6. Prototype results

The bundled sample scenario was processed through the Python backend pipeline. The resulting database summary is:

| Metric | Result |
|---|---:|
| Frames indexed | 18 |
| Object-event records | 16 |
| Vehicle observations | 9 |
| Person observations | 7 |
| Alerts | 4 |
| High-priority alerts | 2 |
| Medium-priority alerts | 2 |

### Selected output examples

- `2026-12-01 12:00 +05:30` - Blue Ford F150 entering the main gate (frame F004).
- `2026-12-01 16:00 +05:30` - Blue Ford F150 entering the main gate again (frame F007).
- `2026-12-01 20:15 +05:30` - Person described inside the restricted equipment yard (frame F010); HIGH alert.
- `2026-12-02 00:05 +05:30` - Same simulated person track observed standing near the main gate for four minutes across three frames (F012-F014); HIGH loitering alert.
- `2026-12-02 01:10 +05:30` - Dark delivery van entering after hours (frame F016); MEDIUM alert.
- `2026-12-02 06:30 +05:30` - Drone battery reported at 15% (frame F018); MEDIUM safety alert.

The sample demonstrates a queryable frame index by object, location and text; the database also stores timestamps and telemetry for each frame.

## 7. Testing and verification

Automated tests are in `tests/test_agent.py` and run with:

```bash
python -m unittest discover -s tests -v
```

**Verified result: 12 tests passed.** Tests cover:

- Blue Ford F150 extraction and entering activity.
- Person extraction and standing activity.
- Empty-frame handling to prevent a false positive from phrases such as "no person or vehicle visible".
- Frame/event/alert persistence in SQLite.
- Midnight loitering alert generation and evidence duration.
- After-hours vehicle alert generation.
- Low-battery safety alert generation.
- Vehicle frame search, timestamp-range querying and retrieval-backed question answering.
- Telemetry persistence alongside frame records.

The Python source and tests pass bytecode compilation. Install the packages in `requirements.txt` and launch Streamlit locally to complete the UI smoke test before recording and deployment.

## 8. AI-assisted development and engineering process

An AI coding assistant was used to help decompose the assignment, draft the module boundaries, propose the deterministic frame-description parser, generate initial alert-rule logic and propose test cases. The resulting code was split into modules so that ingestion, analysis, context, alert policy, persistence and presentation can be reviewed independently.

The development workflow included explicit checkpoints: validate the scenario schema, inspect object/activity extraction, test context association, verify alert timestamps and evidence IDs, query stored results, then run the automated test suite. An empty-frame false positive was found during review and corrected so an explicitly empty frame no longer creates person/vehicle events.

The included `AI_AGENT_PROMPTS.md` contains the task prompts and review checkpoints. Before submission, update it with the actual coding-agent/IDE names and examples of changes you personally reviewed or made. Do not claim to have used tools or performed steps you did not use.

## 9. Scalability and production considerations

The current implementation processes one finite scenario in a single Python process and stores metadata in a local SQLite file. That is appropriate for a small, reproducible assignment prototype, not a production multi-property service.

A production evolution could use:

- Stream ingestion from a drone video/telemetry service, with a message broker for buffering and back-pressure.
- A vision pipeline that samples frames, runs an object detector or vision-language model and feeds a multi-object tracker; tracker IDs would improve temporal association.
- Object storage for original video and evidence clips, with metadata in managed PostgreSQL and optional time-series extensions.
- Background workers for inference and alert evaluation, idempotent event IDs and retry/dead-letter handling.
- Per-property alert policies, operator authentication, role-based access, audit logs, acknowledgement/escalation workflows and monitoring.
- Retention and privacy controls for video, with access and deletion policies defined by the property owner.

The core design choice is to keep perception, context, alert policy, storage and user-facing retrieval separate. This limits coupling as input volume and deployment complexity increase.

## 10. Limitations and next steps

Current limitations:

- No raw video ingestion or pixel-level detection.
- No physical drone connection or flight-control commands.
- No real visual tracker or verified object identity.
- Rules and query responses are deterministic; the follow-up question interface is retrieval-backed, not a free-form LLM conversation.
- Local SQLite is not durable shared storage for a horizontally scaled deployment.

Next steps are to add a real video source, evaluate detector/tracker quality on representative footage, calibrate alert thresholds with a security operator, add frame-clips as evidence, and move the event store to a managed database with authentication and audit support.

## 11. Submission links

- **Deployed application:** [Paste public Streamlit URL]
- **Report:** [Paste shareable report URL]
- **Walkthrough video:** [Paste 5-8 minute narrated video URL]
