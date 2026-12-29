from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from src.alert_engine import evaluate_alerts
from src.analyzer import analyze_frame
from src.database import count_rows, fetch_all, get_connection, init_db
from src.pipeline import process_scenario
from src.query_engine import answer_question, query_frames
from src.simulator import load_scenario


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class AnalyzerTests(unittest.TestCase):
    def test_vehicle_detection_extracts_ford_f150(self):
        frame = {
            "frame_id": "X1", "timestamp": "2026-12-01T12:00:00+05:30",
            "description": "Blue Ford F150 truck entering the main gate.",
            "telemetry": {"location": "main_gate"},
        }
        events = analyze_frame(frame)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["object_type"], "vehicle")
        self.assertEqual(events[0]["attributes"]["make"], "ford")
        self.assertEqual(events[0]["attributes"]["model"], "f150")
        self.assertEqual(events[0]["activity"], "entering")

    def test_empty_frame_does_not_create_false_positive_events(self):
        frame = {
            "frame_id": "X0", "timestamp": "2026-12-01T23:58:00+05:30",
            "description": "Main gate is empty; no person or vehicle visible.",
            "telemetry": {"location": "main_gate"},
        }
        self.assertEqual(analyze_frame(frame), [])

    def test_person_detection_extracts_standing_activity(self):
        frame = {
            "frame_id": "X2", "timestamp": "2026-12-02T00:01:00+05:30",
            "description": "Person standing near the main gate.",
            "telemetry": {"location": "main_gate"},
        }
        event = analyze_frame(frame)[0]
        self.assertEqual(event["object_type"], "person")
        self.assertEqual(event["activity"], "standing")


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = str(Path(self.tmp.name) / "test.db")
        self.scenario = load_scenario(PROJECT_ROOT / "data" / "sample_scenario.json")
        init_db(self.db_path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_pipeline_indexes_frames_events_and_alerts(self):
        result = process_scenario(self.scenario, self.db_path)
        self.assertEqual(result["frames_processed"], 18)
        self.assertEqual(count_rows("frames", self.db_path), 18)
        self.assertGreater(count_rows("events", self.db_path), 0)
        self.assertGreaterEqual(count_rows("alerts", self.db_path), 3)

    def test_midnight_loitering_alert_is_raised(self):
        process_scenario(self.scenario, self.db_path)
        rows = fetch_all("SELECT * FROM alerts WHERE alert_type = 'PERSON_LOITERING'", db_path=self.db_path)
        self.assertEqual(len(rows), 1)
        self.assertIn("4 minutes", rows[0]["description"])

    def test_after_hours_vehicle_alert_is_raised(self):
        process_scenario(self.scenario, self.db_path)
        rows = fetch_all("SELECT * FROM alerts WHERE alert_type = 'AFTER_HOURS_VEHICLE_ENTRY'", db_path=self.db_path)
        self.assertEqual(len(rows), 1)
        self.assertIn("01:10", rows[0]["description"])

    def test_low_battery_alert_is_raised(self):
        process_scenario(self.scenario, self.db_path)
        rows = fetch_all("SELECT * FROM alerts WHERE alert_type = 'DRONE_LOW_BATTERY'", db_path=self.db_path)
        self.assertEqual(len(rows), 1)

    def test_alerts_include_operator_recommendations(self):
        process_scenario(self.scenario, self.db_path)
        rows = fetch_all("SELECT recommendation FROM alerts", db_path=self.db_path)
        self.assertTrue(rows)
        self.assertTrue(all(row["recommendation"].strip() for row in rows))

    def test_frame_index_can_be_queried_by_truck(self):
        process_scenario(self.scenario, self.db_path)
        rows = query_frames(object_type="vehicle", keyword="f150", db_path=self.db_path)
        self.assertGreaterEqual(len(rows), 4)
        self.assertTrue(all("F150" in row["description"].upper() for row in rows))

    def test_frame_index_can_be_queried_by_time_range(self):
        process_scenario(self.scenario, self.db_path)
        rows = query_frames(
            start_time="2026-12-01T11:59:00+05:30",
            end_time="2026-12-01T12:02:30+05:30",
            db_path=self.db_path,
        )
        self.assertEqual([row["frame_id"] for row in rows], ["F004", "F005"])

    def test_agent_answers_question_from_index(self):
        process_scenario(self.scenario, self.db_path)
        answer = answer_question("When did the blue Ford F150 enter?", db_path=self.db_path)
        self.assertIn("matching observation", answer["answer"])
        self.assertEqual(len(answer["rows"]), 2)
        self.assertTrue(all(row["activity"] == "entering" for row in answer["rows"]))

    def test_telemetry_is_saved_with_frame(self):
        process_scenario(self.scenario, self.db_path)
        rows = fetch_all("SELECT * FROM frames WHERE frame_id = 'F004'", db_path=self.db_path)
        self.assertEqual(rows[0]["location"], "main_gate")
        self.assertEqual(rows[0]["altitude_m"], 25)
        self.assertAlmostEqual(rows[0]["latitude"], 18.5204)


if __name__ == "__main__":
    unittest.main(verbosity=2)
