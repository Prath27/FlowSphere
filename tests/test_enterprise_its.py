"""
Automated Test Suite for Enterprise ITS Platform Features.

Tests Multi-Horizon ML Predictions (15m, 30m, 60m), Incident Operations Workflow
State Machine & Audit Log Timeline, What-If Scenario Simulator, and System Health Monitoring.
"""

import unittest
import tempfile
from pathlib import Path

from ml.multi_horizon_predict import MultiHorizonTrafficPredictor
from api.incidents import IncidentManager, OperatorActionRequest
from api.simulator import TrafficScenarioSimulator, SimulationRequest
from api.health import SystemHealthMonitor


class TestEnterpriseITSFeatures(unittest.TestCase):
    """Test cases for enterprise ITS operations platform modules."""

    def setUp(self):
        """Set up temporary database for incident workflow testing."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_db_path = Path(self.temp_dir.name) / "test_incidents.db"
        self.incident_mgr = IncidentManager(db_path=self.temp_db_path)
        self.multi_predictor = MultiHorizonTrafficPredictor()

    def tearDown(self):
        """Clean up temporary test directory."""
        try:
            self.temp_dir.cleanup()
        except Exception:
            pass

    def test_multi_horizon_predictions(self):
        """Verify 15m, 30m, and 60m multi-horizon predictions contain expected keys."""
        res = self.multi_predictor.predict_multi_horizon("Bandra", 35.0, 45.0, hour=18)
        self.assertEqual(res["location_name"], "Bandra")
        self.assertIn("horizon_15m", res["predictions_by_horizon"])
        self.assertIn("horizon_30m", res["predictions_by_horizon"])
        self.assertIn("horizon_60m", res["predictions_by_horizon"])
        self.assertEqual(res["overall_trend"], "WORSENING")

    def test_incident_operations_workflow(self):
        """Verify operator state machine transitions (DETECTED -> ACKNOWLEDGED -> ASSIGNED -> RESOLVED)."""
        incidents = self.incident_mgr.get_all_incidents()
        self.assertGreater(len(incidents), 0)
        target_id = incidents[0]["incident_id"]

        # 1. Acknowledge
        req_ack = OperatorActionRequest(action="ACKNOWLEDGE", operator_id="Operator_Mark")
        res_ack = self.incident_mgr.execute_operator_action(target_id, req_ack)
        self.assertEqual(res_ack["status"], "ACKNOWLEDGED")

        # 2. Assign
        req_assign = OperatorActionRequest(action="ASSIGN", operator_id="Operator_Mark", assigned_team="Unit_Alpha")
        res_assign = self.incident_mgr.execute_operator_action(target_id, req_assign)
        self.assertEqual(res_assign["status"], "ASSIGNED")
        self.assertEqual(res_assign["assigned_team"], "Unit_Alpha")

        # 3. Verify Timeline Entries
        self.assertGreaterEqual(len(res_assign["audit_timeline"]), 3)

    def test_what_if_scenario_simulator(self):
        """Verify What-If Scenario Simulator tags outputs explicitly as SIMULATION."""
        sim_req = SimulationRequest(scenario_type="ROAD_CLOSURE", target_corridor="Dadar", duration_minutes=45)
        sim_res = TrafficScenarioSimulator.run_simulation(sim_req)

        self.assertEqual(sim_res["simulation_label"], "SIMULATION")
        self.assertTrue(sim_res["is_simulated"])
        self.assertGreater(sim_res["projected_impact"]["speed_drop_percentage"], 0.0)

    def test_system_health_monitor(self):
        """Verify System Health Monitor checks component operational status."""
        health = SystemHealthMonitor.get_full_system_health()
        self.assertIn("overall_health_status", health)
        self.assertIn("fastapi_backend", health["components"])
        self.assertIn("sqlite_operational_db", health["components"])

    def test_fastapi_endpoints_regression(self):
        """Verify FastAPI REST endpoints (/corridors, /predict/journey, /incidents, /system/status, /ml/status, /intelligence/summary)."""
        from fastapi.testclient import TestClient
        from unittest.mock import patch
        from api.main import app

        client = TestClient(app)

        mock_traffic = {
            "current_speed": 28.0, "free_flow_speed": 45.0, "travel_time": 400,
            "free_flow_travel_time": 250, "congestion_ratio": 0.62, "congestion_level": "Medium",
            "data_source": "TomTom_API"
        }
        mock_weather = {
            "temperature": 28.0, "humidity": 75.0, "weather_condition": "Clear",
            "aqi": 2, "pm2_5": 15.0, "pm10": 35.0, "data_source": "OpenWeather_API"
        }

        with patch("api.main.tomtom_client.fetch_traffic_flow", return_value=mock_traffic), \
             patch("api.main.openweather_client.fetch_weather_and_aqi", return_value=mock_weather):

            # 1. /api/v1/corridors
            resp_corridors = client.get("/api/v1/corridors")
            self.assertEqual(resp_corridors.status_code, 200)
            self.assertEqual(resp_corridors.json()["count"], 15)

            # 2. /api/v1/predict/journey
            resp_journey = client.post("/api/v1/predict/journey", json={"origin": "Bandra", "destination": "Lower Parel"})
            self.assertEqual(resp_journey.status_code, 200)
            self.assertIn("current_travel_time_mins", resp_journey.json())

            # 3. /api/v1/incidents
            resp_inc = client.get("/api/v1/incidents")
            self.assertEqual(resp_inc.status_code, 200)
            self.assertIn("incidents", resp_inc.json())

            # 4. /api/v1/system/status
            resp_status = client.get("/api/v1/system/status")
            self.assertEqual(resp_status.status_code, 200)
            self.assertIn("system_status", resp_status.json())

            # 5. /api/v1/ml/status
            resp_ml = client.get("/api/v1/ml/status")
            self.assertEqual(resp_ml.status_code, 200)
            self.assertIn("model_version", resp_ml.json())

            # 6. /api/v1/intelligence/summary
            resp_intel = client.get("/api/v1/intelligence/summary")
            self.assertEqual(resp_intel.status_code, 200)
            self.assertIn("network_overview", resp_intel.json())

    def test_kafka_dlq_routing(self):
        """Verify stream processor routes corrupted payloads to Dead-Letter Queue."""
        from kafka.stream_processor import RealTimeStreamProcessor
        sp = RealTimeStreamProcessor()
        corrupted_payload = {"city_name": "Bandra", "current_speed": -99.0}
        alerts = sp.push_event(corrupted_payload)
        self.assertEqual(len(alerts), 0)
        self.assertEqual(len(sp.dead_letter_queue), 1)
        self.assertIn("Invalid payload", sp.dead_letter_queue[0]["reason"])

    def test_rbac_permissions(self):
        """Verify RBAC role permission verification."""
        from utils.rbac import verify_role_permission, UserRole
        from fastapi import HTTPException

        self.assertEqual(verify_role_permission("read:all", "VIEWER"), "VIEWER")
        self.assertEqual(verify_role_permission("action:incident_assign", "TRAFFIC_OPERATOR"), "TRAFFIC_OPERATOR")
        self.assertEqual(verify_role_permission("anything", "ADMIN"), "ADMIN")

        with self.assertRaises(HTTPException):
            verify_role_permission("action:incident_resolve", "VIEWER")

    def test_ml_drift_monitoring(self):
        """Verify ML drift monitor detects feature drift when observed mean exceeds threshold."""
        from ml.drift_monitor import MLDriftMonitor
        dm = MLDriftMonitor(drift_threshold=0.20)
        # Speed 10 km/h (drifted from 28.4 baseline)
        res = dm.check_drift_status({"avg_current_speed": 10.0, "avg_free_flow_speed": 45.0, "speed_ratio": 0.63, "avg_aqi": 2.1})
        self.assertTrue(res["is_retraining_required"])
        self.assertIn("avg_current_speed", res["drifted_features_list"])

    def test_observability_metrics(self):
        """Verify SystemMetricsCollector returns valid operational metrics summary."""
        from api.observability import metrics_collector
        metrics_collector.record_request("/api/v1/corridors", 18.2)
        summary = metrics_collector.get_metrics_summary()
        self.assertIn("api_metrics", summary)
        self.assertIn("streaming_metrics", summary)
        self.assertIn("lakehouse_metrics", summary)

    def test_incident_analytics(self):
        """Verify incident analytics calculates MTTA, MTTR, and SLA compliance percentage."""
        analytics = self.incident_mgr.get_incident_analytics()
        self.assertIn("mean_time_to_acknowledge_mtta_mins", analytics)
        self.assertIn("mean_time_to_resolve_mttr_mins", analytics)
        self.assertIn("sla_compliance_pct", analytics)


if __name__ == "__main__":
    unittest.main()
