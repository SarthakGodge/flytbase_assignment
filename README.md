# Drone Security Analyst Agent - FlytBase Assignment Prototype

A runnable Streamlit prototype for the FlytBase Agentic AI Engineer assignment. It simulates timestamped drone observations, analyses frame descriptions, tracks repeated observations, applies security/safety rules, indexes frames and events in SQLite, and answers questions from that index.

> **Scope honesty:** this submission uses simulated text descriptions of video frames and simulated telemetry, exactly as the assignment permits. It does not run object detection on raw video, connect to a physical drone, or control flight. Object identity is heuristic and based on the attributes supplied in the simulated descriptions.

## Deliverables included

- `app.py` - Streamlit dashboard.
- `src/` - ingestion, frame-description analysis, context memory, alert engine, SQLite storage, query engine and summary generator.
- `data/sample_scenario.json` - 18-frame day/overnight sample scenario.
- `tests/test_agent.py` - reproducible automated tests.
- `DEPLOYMENT.md` - detailed Windows setup, GitHub and Streamlit deployment steps.
- `reports/` - report, architecture diagram, agent-development log and narrated walkthrough script.
- `requirements.txt`, `.streamlit/config.toml`, `.gitignore` - setup and deployment configuration.

## 1. Run locally on Windows

Open PowerShell in the `drone-security-agent` folder.

```powershell
# Create a virtual environment
py -3 -m venv .venv

# Activate it
.\.venv\Scripts\Activate.ps1

# If PowerShell blocks activation, run this once in the current terminal:
# Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# Install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# Start the dashboard
streamlit run app.py
```

The browser should open at `http://localhost:8501`. If it does not, copy that address into your browser.

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## 2. What to demonstrate

1. Open **Overview** and show indexed frame, event and alert counts.
2. Open **Run Simulation** and click **Run sample scenario**.
3. Open **Event Logs** and show the blue Ford F150 observations and repeated-object summary.
4. Open **Security Alerts** and show loitering, restricted-area, after-hours and low-battery alerts.
5. Open **Frame Explorer**, filter for `vehicle` and keyword `f150`, optionally set a timestamp range, then inspect a frame's telemetry and event.
6. Open **Ask the Agent** and ask: `When did the blue Ford F150 enter?`, `Did anyone loiter near the main gate?`, and `Show after-hours vehicle alerts.`
7. Open **Architecture & Notes** and explain the processing pipeline and limitations.

## 3. Run the tests

From the project root:

```powershell
python -m unittest discover -s tests -v
```

The test suite checks vehicle/person extraction, empty-frame handling, SQLite indexing, loitering, after-hours entry, low-battery alerting, timestamp/object search, question answering, recommendations and telemetry storage. The current verified result is **12 tests passed**.

## 4. Use your own simulated scenario

From the dashboard, open **Run Simulation** and upload a JSON file with this structure:

```json
{
  "scenario_name": "My property scenario",
  "frames": [
    {
      "frame_id": "A001",
      "timestamp": "2026-12-01T12:00:00+05:30",
      "description": "Blue Ford F150 truck entering the main gate.",
      "telemetry": {
        "location": "main_gate",
        "latitude": 18.5204,
        "longitude": 73.8567,
        "altitude_m": 25,
        "battery_pct": 80
      }
    }
  ]
}
```

Each frame requires `frame_id`, ISO-8601 `timestamp`, `description`, and a `telemetry` object with `location`. Optional telemetry fields are latitude, longitude, altitude_m and battery_pct. Frame IDs must be unique.

Uploading and processing a custom scenario replaces the current SQLite session data. The bundled sample can be restored using the sidebar reset button.

## 5. Alert policy implemented

| Alert | Rule | Severity |
|---|---|---|
| Person loitering | At least two standing observations for the same simulated person track at a monitored gate, spanning at least 3 minutes | HIGH |
| Person in restricted area | A person event has telemetry location `restricted_yard`, `restricted_area` or `equipment_yard` | HIGH |
| After-hours vehicle entry | A vehicle is described as entering between 22:00 and 06:00 | MEDIUM |
| Low drone battery | `battery_pct` is below 20 | MEDIUM |
| Drone altitude limit | `altitude_m` is above 120 m | HIGH |

The rules are configuration-by-code in `src/alert_engine.py`. They are illustrative policies, not a recommended real-world security policy.

## 6. Architecture

```mermaid
flowchart TD
    A[Simulated frame descriptions + telemetry] --> B[Scenario validator / ingestion]
    B --> C[Frame description analyzer]
    C --> D[Cross-frame context manager]
    D --> E[Security and safety rule engine]
    D --> F[SQLite frame and event index]
    E --> G[SQLite alert store]
    F --> H[Query and retrieval agent]
    G --> H
    H --> I[Streamlit dashboard]
```

## 7. Deploy and get a public link

This project is prepared for Streamlit Community Cloud. You must perform the account and repository actions yourself:

1. Create a GitHub repository for the project.
2. Add the project files. Do **not** commit `.venv/`, `__pycache__/` or the generated `drone_security.db`.
3. Push the project to GitHub.
4. Sign in to Streamlit Community Cloud and choose **Create app**.
5. Select your repository, branch and main file path `app.py`.
6. Deploy the app and wait for the build to finish.
7. Open the generated public URL in an incognito/private browser window.
8. Confirm the dashboard loads and can process the sample scenario. Keep the app deployed during evaluation.

The app seeds the bundled sample scenario on first start if the database is empty. SQLite on a basic hosted instance is suitable for this demonstration, but it is not durable production storage and may be reset when the host restarts or moves the app. For a production deployment, use managed PostgreSQL and object storage.

## 8. Final submission items

The assignment portal asks for **three viewable links**:

1. **Deployed application:** public Streamlit app URL (not the GitHub repository URL).
2. **Report:** upload/share `reports/technical_report.pdf` or share the PDF from Google Drive with anyone-with-link viewer access.
3. **Walkthrough:** upload/share your 5-8 minute narrated screen recording with anyone-with-link viewer access.

Use `reports/walkthrough_script.md` to prepare the recording. Replace any bracketed placeholders in `reports/technical_report.md` with your own name, actual deployment URL and actual recording date, then regenerate the PDF with `python reports/build_report.py`. Do not state that a live drone or vision model was tested; the current build is a text-description simulation.

## 9. Troubleshooting

- **`streamlit` is not recognised:** activate `.venv` and run `python -m pip install -r requirements.txt` again.
- **Port 8501 is already in use:** run `streamlit run app.py --server.port 8502`.
- **Dashboard starts with old data:** click **Reset to sample scenario** in the sidebar.
- **Custom JSON rejected:** verify valid JSON, unique frame IDs, ISO-8601 timestamps, and a `telemetry.location` field for every frame.
- **Deployment fails:** verify the repository root contains `app.py` and `requirements.txt`, and that the Streamlit main file path is exactly `app.py`.
