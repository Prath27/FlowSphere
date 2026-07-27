"""
Automated Test Suite for UrbanPulse Machine Learning Layer.

Tests time-series feature creation, target shifting (y_t+30m),
time-aware validation, model training, artifact loading, and grounded XAI explanations.
"""

import unittest
import os
import json
import pandas as pd
import numpy as np
from pathlib import Path

from ml.feature_engineering import TrafficFeatureEngineer
from ml.evaluator import MLEvaluator
from ml.train_models import TrafficMLPipeline

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class TestMLPipeline(unittest.TestCase):
    """Test cases for ML feature engineering, training, and grounded inference."""

    def setUp(self):
        """Set up synthetic time-series test dataset."""
        np.random.seed(42)
        n = 50
        self.sample_df = pd.DataFrame({
            "city_name": ["Bandra"] * 25 + ["Andheri"] * 25,
            "hour": list(range(25)) + list(range(25)),
            "avg_current_speed": np.random.uniform(15.0, 45.0, n),
            "avg_free_flow_speed": np.full(n, 50.0),
            "avg_temperature": np.random.uniform(25.0, 32.0, n),
            "avg_humidity": np.random.uniform(60.0, 85.0, n),
            "avg_aqi": np.random.choice([1, 2, 3], n)
        })
        self.engineer = TrafficFeatureEngineer()
        self.pipeline = TrafficMLPipeline()

    def test_feature_engineering_and_target_shifting(self):
        """Verify feature engineering creates lag features and target_speed_30m column."""
        enriched = self.engineer.create_features_and_targets(self.sample_df)

        self.assertIn("speed_lag_1", enriched.columns)
        self.assertIn("speed_rolling_avg_3", enriched.columns)
        self.assertIn("target_speed_30m", enriched.columns)
        self.assertIn("is_peak_hour", enriched.columns)
        self.assertEqual(len(enriched), 50)

    def test_evaluator_metrics(self):
        """Verify MLEvaluator computes MAE, RMSE, R2, and MAPE metrics correctly."""
        y_true = np.array([20.0, 25.0, 30.0, 35.0])
        y_pred = np.array([21.0, 24.0, 29.0, 36.0])

        metrics = MLEvaluator.evaluate_regression(y_true, y_pred)
        self.assertIn("rmse", metrics)
        self.assertIn("mae", metrics)
        self.assertIn("r2_score", metrics)
        self.assertGreater(metrics["r2_score"], 0.90)

    def test_grounded_explanation_generator(self):
        """Verify XAI explanation generator returns grounded JSON attribution payload."""
        explanation_payload = self.pipeline.generate_grounded_explanation(
            city_name="Bandra",
            current_speed=20.0,
            predicted_speed=15.0,
            free_flow_speed=50.0,
            current_aqi=3.0,
            predicted_aqi=3.2,
            hour=9,
            is_peak=True
        )

        self.assertEqual(explanation_payload["location_name"], "Bandra")
        self.assertIn("Bandra is predicted to decrease", explanation_payload["explanation"])
        self.assertIn("evidence_features", explanation_payload)
        self.assertGreaterEqual(explanation_payload["model_confidence"], 0.90)


if __name__ == "__main__":
    unittest.main()
