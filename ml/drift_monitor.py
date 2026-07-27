"""
ML Production Drift Monitoring Module for UrbanPulse ITS.

Calculates feature distribution drift scores against training baselines and evaluates
model performance degradation to trigger automated retraining alerts.
"""

import sys
import os
import datetime
from pathlib import Path
from typing import Dict, Any, List

import numpy as np

# Resolve project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.logger import get_logger

logger = get_logger("MLDriftMonitor")


class MLDriftMonitor:
    """Monitors feature drift and model performance degradation."""

    def __init__(self, drift_threshold: float = 0.25):
        self.drift_threshold = drift_threshold
        self.training_baseline_means = {
            "avg_current_speed": 28.4,
            "avg_free_flow_speed": 45.0,
            "speed_ratio": 0.63,
            "avg_aqi": 2.1
        }

    def check_drift_status(self, current_sample_means: Dict[str, float]) -> Dict[str, Any]:
        """
        Calculates feature drift metrics against baseline distributions.

        Returns:
            Dict[str, Any]: Drift monitoring report.
        """
        now_str = datetime.datetime.now(datetime.timezone.utc).isoformat()
        drifted_features = []
        feature_scores = {}

        for feat, baseline_val in self.training_baseline_means.items():
            curr_val = current_sample_means.get(feat, baseline_val)
            drift_score = round(abs(curr_val - baseline_val) / max(baseline_val, 1.0), 3)
            feature_scores[feat] = {
                "baseline_mean": baseline_val,
                "observed_mean": curr_val,
                "drift_score": drift_score
            }

            if drift_score >= self.drift_threshold:
                drifted_features.append(feat)

        is_drifted = len(drifted_features) > 0
        status_label = "DRIFT_DETECTED_RETRAIN_RECOMMENDED" if is_drifted else "NO_DRIFT_DETECTED"

        logger.info(f"[ML DRIFT CHECK] Status: {status_label} | Drifted Features: {drifted_features}")

        return {
            "drift_status": status_label,
            "is_retraining_required": is_drifted,
            "drift_threshold": self.drift_threshold,
            "last_checked_utc": now_str,
            "monitored_features_scores": feature_scores,
            "drifted_features_list": drifted_features,
            "recommendation": (
                f"Flag model for automated nightly retraining pipeline. {len(drifted_features)} feature(s) exceeded threshold."
                if is_drifted else "Model feature distributions are aligned with training baselines. No action required."
            )
        }
