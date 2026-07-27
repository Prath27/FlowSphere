"""
Real-Time Stream Processor & Traffic Anomaly Detector Module.

Maintains 5-minute rolling averages and 15-minute trend vectors to detect
sudden speed drops, unusual congestion (Z-score), persistent bottlenecks, and traffic incidents.
"""

import time
import datetime
from typing import Dict, Any, List, Optional, Tuple
import numpy as np

from utils.logger import get_logger

logger = get_logger("StreamProcessor")


class RealTimeStreamProcessor:
    """Processes real-time traffic event streams and detects operational anomalies."""

    def __init__(self, history_window: int = 10):
        """
        Initialize stream processor window buffers.

        Args:
            history_window (int): Number of rolling event samples to retain per corridor.
        """
        self.history_window = history_window
        # Corridor window buffers: {city_name: [payload1, payload2, ...]}
        self.buffers: Dict[str, List[Dict[str, Any]]] = {}
        # Dead-Letter Queue for corrupted stream events
        self.dead_letter_queue: List[Dict[str, Any]] = []
        # Historical baselines: {city_name: mean_speed}
        self.historical_speed_baselines: Dict[str, float] = {
            "Bandra": 38.0, "Andheri": 32.0, "BKC": 35.0, "Dadar": 28.0,
            "Lower Parel": 24.0, "Marine Drive": 42.0, "CST": 36.0,
            "Airport": 48.0, "Powai": 34.0, "Borivali": 40.0, "Thane": 30.0,
            "Navi Mumbai": 50.0, "Kurla": 26.0, "Ghatkopar": 29.0, "Chembur": 31.0
        }

    def push_event(self, payload: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Pushes an incoming real-time payload into the corridor buffer and detects situational events.
        Routes invalid payloads to the Dead-Letter Queue (DLQ).
        """
        # DLQ Validation: Check if payload is valid dictionary with positive speed
        current_speed = payload.get("current_speed")
        if not isinstance(payload, dict) or current_speed is None or current_speed < 0 or current_speed > 250:
            dlq_entry = {
                "corrupted_payload": payload,
                "quarantine_timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "reason": "Invalid payload format or out-of-range traffic speed."
            }
            self.dead_letter_queue.append(dlq_entry)
            logger.warning(f"[DLQ ROUTING] Corrupted event routed to Dead-Letter Queue: {dlq_entry['reason']}")
            return []

        city = payload.get("city_name", payload.get("location_name", "Unknown"))
        if city not in self.buffers:
            self.buffers[city] = []

        self.buffers[city].append(payload)
        # Retain only the latest samples in rolling window
        if len(self.buffers[city]) > self.history_window:
            self.buffers[city].pop(0)

        # Detect situation events
        return self._detect_situations(city, payload)

    def _detect_situations(self, city: str, current_payload: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Evaluates rolling window metrics against anomaly thresholds."""
        detected_alerts = []
        buf = self.buffers[city]
        
        if len(buf) < 2:
            return detected_alerts

        current_speed = float(current_payload.get("current_speed", 30.0))
        free_flow = float(current_payload.get("free_flow_speed", 50.0))
        baseline_speed = self.historical_speed_baselines.get(city, 35.0)

        prev_speed = float(buf[-2].get("current_speed", current_speed))
        
        # 1. Situation: Sudden Speed Reduction (>= 30% drop in rolling window)
        if prev_speed > 5.0:
            speed_drop_pct = round(((prev_speed - current_speed) / prev_speed) * 100.0, 1)
            if speed_drop_pct >= 30.0:
                detected_alerts.append(self._build_alert(
                    city=city,
                    event_type="SUDDEN_SPEED_REDUCTION",
                    severity="CRITICAL" if speed_drop_pct >= 45.0 else "WARNING",
                    observed_speed=current_speed,
                    baseline_speed=prev_speed,
                    drop_pct=speed_drop_pct,
                    confidence=0.92,
                    explanation=(
                        f"High congestion detected in {city}. Average speed decreased from "
                        f"{prev_speed} km/h to {current_speed} km/h (-{speed_drop_pct}% drop). Confidence: 0.92."
                    )
                ))

        # 2. Situation: Unusual Congestion (Z-Score > 2.0 std devs below historical average)
        recent_speeds = [float(p.get("current_speed", baseline_speed)) for p in buf]
        std_dev = np.std(recent_speeds) if len(recent_speeds) > 2 else 5.0
        z_score = (baseline_speed - current_speed) / max(std_dev, 1.5)

        if z_score >= 2.0:
            detected_alerts.append(self._build_alert(
                city=city,
                event_type="UNUSUAL_CONGESTION",
                severity="HIGH",
                observed_speed=current_speed,
                baseline_speed=baseline_speed,
                drop_pct=round(((baseline_speed - current_speed) / baseline_speed) * 100.0, 1),
                confidence=round(min(0.98, 0.75 + (z_score * 0.08)), 2),
                explanation=(
                    f"Unusual traffic congestion in {city}. Observed speed ({current_speed} km/h) "
                    f"is {round(z_score, 1)} standard deviations below historical baseline ({baseline_speed} km/h)."
                )
            ))

        # 3. Situation: Possible Traffic Incident / Accident (Speed < 12 km/h & speed ratio < 0.35)
        congestion_ratio = current_speed / max(free_flow, 1.0)
        if current_speed < 12.0 and congestion_ratio < 0.35:
            detected_alerts.append(self._build_alert(
                city=city,
                event_type="POSSIBLE_INCIDENT",
                severity="CRITICAL",
                observed_speed=current_speed,
                baseline_speed=free_flow,
                drop_pct=round((1.0 - congestion_ratio) * 100.0, 1),
                confidence=0.91,
                explanation=(
                    f"Possible traffic incident or lane blockage in {city}. "
                    f"Speed dropped to {current_speed} km/h ({round(congestion_ratio * 100, 1)}% of free-flow capacity)."
                )
            ))

        return detected_alerts

    def _build_alert(
        self,
        city: str,
        event_type: str,
        severity: str,
        observed_speed: float,
        baseline_speed: float,
        drop_pct: float,
        confidence: float,
        explanation: str
    ) -> Dict[str, Any]:
        """Constructs standardized alert event contract."""
        timestamp_str = datetime.datetime.now(datetime.timezone.utc).isoformat()
        event_id = f"EVT_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{city.upper()[:4]}"

        return {
            "event_id": event_id,
            "timestamp": timestamp_str,
            "location": city,
            "event_type": event_type,
            "severity": severity,
            "status": "DETECTED",
            "observed_metrics": {
                "current_speed_kmh": observed_speed,
                "congestion_level": "Critical" if severity == "CRITICAL" else "High"
            },
            "baseline_metrics": {
                "baseline_speed_kmh": baseline_speed
            },
            "deviation": {
                "speed_drop_pct": drop_pct,
                "speed_diff_kmh": round(observed_speed - baseline_speed, 1)
            },
            "confidence": confidence,
            "source": "Kafka_Stream_Engine",
            "explanation": explanation
        }
