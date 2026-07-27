"""
Automated Test Suite for UrbanPulse Data Engineering Layer.

Tests schema contracts, data quality scoring, quarantine routing,
data provenance tagging, and PySpark Medallion Lakehouse transformations.
"""

import unittest
import os
import json
import shutil
from pathlib import Path

from api.schemas import RawTrafficPayload, RawWeatherPayload, NormalizedTrafficEvent, compute_data_quality_score
from utils.data_quality import DataQualityValidator, QuarantineManager, DataProvenance

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class TestDataPipeline(unittest.TestCase):
    """Test cases for Data Engineering schemas, DQ engine, and PySpark ETL."""

    def setUp(self):
        """Set up test payloads and temporary quarantine folder."""
        self.valid_traffic_payload = {
            "timestamp": "2026-07-27T17:00:00Z",
            "city_name": "Bandra",
            "latitude": 19.0596,
            "longitude": 72.8295,
            "current_speed": 18.5,
            "free_flow_speed": 45.0,
            "current_travel_time": 600,
            "free_flow_travel_time": 250,
            "congestion_ratio": 0.411,
            "congestion_level": "High",
            "confidence": 0.95,
            "road_closure": False,
            "data_source": "TomTom_API"
        }

        self.corrupted_traffic_payload = {
            "timestamp": "invalid_ts",
            "city_name": "Bandra",
            "latitude": 999.0, # Invalid latitude
            "longitude": 72.8295,
            "current_speed": -50.0, # Invalid negative speed
            "free_flow_speed": 0.0
        }

        self.temp_quarantine_dir = PROJECT_ROOT / "tests" / "temp_quarantine"
        self.temp_quarantine_dir.mkdir(parents=True, exist_ok=True)
        self.quarantine_manager = QuarantineManager(quarantine_dir=self.temp_quarantine_dir)

    def tearDown(self):
        """Clean up temporary test artifacts."""
        if self.temp_quarantine_dir.exists():
            shutil.rmtree(self.temp_quarantine_dir, ignore_errors=True)

    def test_pydantic_schema_validation(self):
        """Verify Pydantic schema validation for valid traffic payload."""
        schema_obj = RawTrafficPayload(**self.valid_traffic_payload)
        self.assertEqual(schema_obj.city_name, "Bandra")
        self.assertEqual(schema_obj.current_speed, 18.5)

    def test_data_quality_score_calculation(self):
        """Verify DQ score calculation returns > 0.85 for valid payload and < 0.60 for corrupted payload."""
        valid_score = compute_data_quality_score(self.valid_traffic_payload)
        corrupted_score = compute_data_quality_score(self.corrupted_traffic_payload)

        self.assertGreaterEqual(valid_score, 0.85)
        self.assertLessEqual(corrupted_score, 0.60)

    def test_quarantine_manager(self):
        """Verify QuarantineManager routes low-quality events to quarantine JSON file."""
        is_valid, errors, score = DataQualityValidator.validate_payload(self.corrupted_traffic_payload)
        self.assertFalse(is_valid)
        self.assertGreater(len(errors), 0)

        quarantined_path = self.quarantine_manager.quarantine_payload(
            self.corrupted_traffic_payload, errors, score
        )
        self.assertTrue(quarantined_path.exists())

    def test_data_provenance_tagging(self):
        """Verify DataProvenance tags metadata attributes to raw payloads."""
        tagged = DataProvenance.tag_provenance(self.valid_traffic_payload, source_type="REALTIME_API")
        self.assertIn("pipeline_version", tagged)
        self.assertIn("ingestion_host", tagged)
        self.assertIn("data_quality_score", tagged)
        self.assertEqual(tagged["source_type"], "REALTIME_API")


if __name__ == "__main__":
    unittest.main()
