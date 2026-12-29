# AI-Assisted Development Log

This file is a starter record of the AI-directed workflow used to develop the prototype. Update it with your actual IDE/agent names, screenshots and any changes you personally make before submission.

## Prompt 1 - Decompose the assignment

"Act as a senior engineer reviewing the FlytBase Drone Security Analyst brief. Break the requirements into an MVP architecture with separate modules for simulated telemetry/frame ingestion, frame-description analysis, cross-frame context, alert rules, SQLite indexing, retrieval questions, tests and a Streamlit dashboard. The assignment allows text descriptions in place of real video. State assumptions and limitations explicitly."

**Review checkpoint:** Check that every required assignment feature maps to a component and that the prototype does not claim to inspect raw video.

## Prompt 2 - Generate the analysis component

"Implement a deterministic Python analyzer that accepts one frame record containing frame_id, timestamp, description and telemetry. Extract object type, attributes and activity into structured event dictionaries. Support people, vehicles and animals. Do not infer identity beyond information present in the description. Add tests for a blue Ford F150 entering and a person standing near a gate."

**Review checkpoint:** Inspect false positives and test that `entering`, `leaving`, `standing`, `walking` and `parked` are not conflated.

## Prompt 3 - Add context across frames

"Design a lightweight in-memory context manager for repeated simulated objects. Match vehicles only using described attributes. Approximate a person track only from same-location observations within a bounded time gap. Store occurrence count, first-seen and last-seen values. Document that this is a heuristic, not visual re-identification."

**Review checkpoint:** Test repeated truck appearances, a person walking past once, and repeated stationary observations at the gate.

## Prompt 4 - Generate and validate alert rules

"Implement configurable alert rules for a person standing near the main gate for at least three minutes, a person in a restricted zone, a vehicle entering between 22:00 and 06:00, drone battery below 20%, and altitude above 120m. Alerts must include severity, timestamps, descriptions and evidence frame IDs. Avoid a loitering alert for a person who merely walks past."

**Review checkpoint:** Verify the exact timestamps and evidence frames for each alert; test midnight/date rollover.

## Prompt 5 - Database and dashboard

"Create a SQLite index with frame, event and alert tables. Add indexes for timestamps, object type, location and object key. Build a Streamlit dashboard with Overview, Run Simulation, Frame Explorer, Event Logs, Security Alerts, Ask the Agent, and Architecture & Notes. All metrics and answers must come from database queries rather than hardcoded display values."

**Review checkpoint:** Restart the app and confirm the bundled scenario can be reloaded; test filters and question retrieval.

## Prompt 6 - Test and critique

"Review the complete project against the assignment requirements. Identify missing cases, data integrity issues, false-positive risks, scaling bottlenecks and any UI claims that exceed implementation. Add unit tests for vehicle/person extraction, repeated-object context, midnight loitering, after-hours entry, database querying and telemetry persistence."

**Review checkpoint:** Run `python -m unittest discover -s tests -v`, fix failures, and capture the terminal output for the report/video.

## What to say in the report

A truthful description is:

"I used an AI coding assistant to help decompose the brief, draft the initial module structure, generate an initial version of the parser and alert rules, and propose test cases. I reviewed the rules against the scenario, ran the tests, and corrected behaviour where needed. I kept the pipeline modular so the text-description analyzer can later be replaced by a real video perception component without changing the database or alert policy."

Only keep this wording if it matches what you actually did. Add the actual assistant/IDE name and one or two examples of a change you personally reviewed or made.
