"""
Data Quality Validation, Outlier Detection, and Quarantine Module.

Provides comprehensive data validation, statistical outlier detection (IQR & Z-score),
data provenance metadata tagging, and dead-letter quarantine routing for UrbanPulse.
"""

import os
import json
import time
import datetime
import socket
from pathlib import Path
from typing import Dict, Any, Tuple, Optional, List
import numpy as np

from utils.logger import get_logger

logger = get_logger("DataQuality")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
QUARANTINE_DIR = PROJECT_ROOT / "data" / "quarantine"
QUARANTINE_DIR.mkdir(parents=True, exist_ok=True)


class DataQualityValidator:
    """Validator for schema bounds, speed ranges, and statistical outlier detection."""

    @staticmethod
    def validate_payload(payload: Dict[str, Any]) -> Tuple[bool, List[str], float]:
        """
        Validates payload structure, checks physical bounds, and returns Data Quality Score.

        Returns:
            Tuple[bool, List[str], float]: (Is Valid, List of Validation Errors, Data Quality Score)
        """
        errors = []

        # 1. Essential Field Check
        for field in ["city_name", "latitude", "longitude", "timestamp"]:
            if field not in payload or payload[field] is None:
                errors.append(f"Missing required field: '{field}'")

        # 2. GPS Coordinate Check
        lat = payload.get("latitude")
        lon = payload.get("longitude")
        if lat is not None and not (-90.0 <= float(lat) <= 90.0):
            errors.append(f"Latitude out of physical range (-90 to 90): {lat}")
        if lon is not None and not (-180.0 <= float(lon) <= 180.0):
            errors.append(f"Longitude out of physical range (-180 to 180): {lon}")

        # 3. Traffic Speed Check
        speed = payload.get("current_speed")
        if speed is not None:
            try:
                speed_val = float(speed)
                if speed_val < 0.0 or speed_val > 250.0:
                    errors.append(f"Unrealistic traffic speed: {speed_val} km/h")
            except (ValueError, TypeError):
                errors.append(f"Invalid current_speed data type: {speed}")

        # Calculate Quality Score
        from api.schemas import compute_data_quality_score
        quality_score = compute_data_quality_score(payload)

        is_valid = len(errors) == 0 and quality_score >= 0.60
        return is_valid, errors, quality_score

    @staticmethod
    def detect_outliers_iqr(values: List[float], factor: float = 1.5) -> List[bool]:
        """Detects statistical outliers using Interquartile Range (IQR)."""
        if len(values) < 4:
            return [False] * len(values)

        arr = np.array(values, dtype=float)
        q25, q75 = np.percentile(arr, 25), np.percentile(arr, 75)
        iqr = q75 - q25
        lower_bound = q25 - (factor * iqr)
        upper_bound = q75 + (factor * iqr)

        return list((arr < lower_bound) | (arr > upper_bound))


class QuarantineManager:
    """Manages Dead-Letter / Quarantine storage for invalid payloads."""

    def __init__(self, quarantine_dir: Optional[Path] = None):
        self.quarantine_dir = quarantine_dir or QUARANTINE_DIR

    def quarantine_payload(self, payload: Dict[str, Any], errors: List[str], quality_score: float) -> Path:
        """Writes corrupted or low-quality payload to data/quarantine JSON storage."""
        timestamp_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        location = payload.get("city_name", payload.get("location_name", "Unknown")).replace(" ", "_")
        filename = f"quarantine_{location}_{timestamp_str}.json"
        target_path = self.quarantine_dir / filename

        quarantine_record = {
            "quarantined_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "reason_errors": errors,
            "data_quality_score": quality_score,
            "raw_payload": payload
        }

        try:
            with open(target_path, "w", encoding="utf-8") as f:
                json.dump(quarantine_record, f, indent=2)
            logger.warning(f"Payload quarantined to: {target_path.relative_to(PROJECT_ROOT)} (Errors: {errors})")
            return target_path
        except Exception as e:
            logger.error(f"Failed to write payload to quarantine: {e}")
            return target_path


class DataProvenance:
    """Enriches data payloads with pipeline metadata and provenance audit tags."""

    @staticmethod
    def tag_provenance(payload: Dict[str, Any], source_type: str = "REALTIME_API") -> Dict[str, Any]:
        """Tags payload with ingestion host, pipeline version, and audit metadata."""
        tagged = dict(payload)
        tagged["source_type"] = source_type
        tagged["pipeline_version"] = "v2.0.0"
        tagged["ingestion_host"] = socket.gethostname()
        tagged["ingested_at_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        
        if "data_quality_score" not in tagged:
            from api.schemas import compute_data_quality_score
            tagged["data_quality_score"] = compute_data_quality_score(payload)

        return tagged
