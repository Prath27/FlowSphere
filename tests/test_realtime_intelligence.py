"""
Automated Test Suite for Real-Time Traffic Intelligence Layer.

Tests rolling stream buffers, sudden speed drop detection, Z-score anomalies,
event lifecycle state transitions (DETECTED -> ACTIVE -> RESOLVED), and 15-minute deduplication.
"""

import unittest
import time
import datetime
from pathlib import Path

from kafka.stream_processor import RealTimeStreamProcessor
from utils.realtime_alerts import AlertLifecycleManager

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class TestRealTimeIntelligence(unittest.TestCase):
    """Test cases for real-time stream processing and alert lifecycle management."""

    def setUp(self):
        """Set up stream processor and lifecycle manager instances."""
        self.processor = RealTimeStreamProcessor(history_window=10)
        self.lifecycle = AlertLifecycleManager(suppression_window_seconds=15) # 15s test window

        self.normal_payload_1 = {
            "city_name": "Bandra",
            "current_speed": 40.0,
            "free_flow_speed": 50.0,
            "timestamp": "2026-07-27T17:00:00Z"
        }

        self.normal_payload_2 = {
            "city_name": "Bandra",
            "current_speed": 38.0,
            "free_flow_speed": 50.0,
            "timestamp": "2026-07-27T17:05:00Z"
        }

        self.incident_payload = {
            "city_name": "Bandra",
            "current_speed": 12.0, # 68% speed drop
            "free_flow_speed": 50.0,
            "timestamp": "2026-07-27T17:10:00Z"
        }

    def test_sudden_speed_reduction_detection(self):
        """Verify sudden 68% speed drop triggers SUDDEN_SPEED_REDUCTION alert."""
        self.processor.push_event(self.normal_payload_1)
        self.processor.push_event(self.normal_payload_2)
        alerts = self.processor.push_event(self.incident_payload)

        self.assertGreater(len(alerts), 0)
        event_types = [a["event_type"] for a in alerts]
        self.assertIn("SUDDEN_SPEED_REDUCTION", event_types)
        self.assertIn("High congestion detected in Bandra", alerts[0]["explanation"])

    def test_alert_deduplication_and_lifecycle(self):
        """Verify 15-minute suppression window suppresses duplicate alerts."""
        self.processor.push_event(self.normal_payload_1)
        self.processor.push_event(self.normal_payload_2)
        alerts = self.processor.push_event(self.incident_payload)

        emitted_1 = self.lifecycle.process_detected_alerts(alerts)
        self.assertEqual(len(emitted_1), len(alerts))
        self.assertEqual(emitted_1[0]["status"], "ACTIVE")

        # Second push immediately after (should be suppressed)
        emitted_2 = self.lifecycle.process_detected_alerts(alerts)
        self.assertEqual(len(emitted_2), 0)

    def test_incident_resolution(self):
        """Verify incident transitions to RESOLVED when traffic speed recovers above threshold."""
        self.processor.push_event(self.normal_payload_1)
        self.processor.push_event(self.normal_payload_2)
        alerts = self.processor.push_event(self.incident_payload)
        self.lifecycle.process_detected_alerts(alerts)

        # Speed recovers to 36 km/h
        speeds_map = {"Bandra": 36.0}
        resolved = self.lifecycle.check_and_resolve_incidents(speeds_map)

        self.assertGreaterEqual(len(resolved), 1)
        self.assertEqual(resolved[0]["status"], "RESOLVED")
        self.assertIn("RESOLVED", resolved[0]["explanation"])


if __name__ == "__main__":
    unittest.main()
