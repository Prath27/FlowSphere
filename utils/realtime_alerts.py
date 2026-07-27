"""
Real-Time Alert Lifecycle Manager & Event Deduplicator Module.

Manages alert state transitions (DETECTED -> ACTIVE -> RESOLVED) and enforces
a 15-minute suppression window to eliminate duplicate alert notifications.
"""

import time
import datetime
from typing import Dict, Any, List, Optional
from utils.logger import get_logger

logger = get_logger("RealTimeAlerts")


class AlertLifecycleManager:
    """Manages active incident alerts, lifecycle transitions, and 15-minute deduplication."""

    def __init__(self, suppression_window_seconds: int = 900): # 15 minutes = 900s
        """
        Initialize Alert Lifecycle Manager.

        Args:
            suppression_window_seconds (int): Deduplication suppression window in seconds.
        """
        self.suppression_window_seconds = suppression_window_seconds
        # Active incident registry: {(location, event_type): alert_payload}
        self.active_incidents: Dict[tuple, Dict[str, Any]] = {}
        # Suppression timestamp registry: {(location, event_type): last_emitted_epoch}
        self.last_emitted: Dict[tuple, float] = {}

    def process_detected_alerts(self, detected_alerts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Filters and deduplicates detected alerts, updating incident lifecycle states.

        Returns:
            List[Dict[str, Any]]: Cleaned alert notification list for real-time dispatch.
        """
        emitted_alerts = []
        now_epoch = time.time()

        for alert in detected_alerts:
            loc = alert.get("location", "Unknown")
            event_type = alert.get("event_type", "INCIDENT")
            key = (loc, event_type)

            last_time = self.last_emitted.get(key, 0.0)
            if (now_epoch - last_time) < self.suppression_window_seconds:
                # Active incident within suppression window; update status to ACTIVE without re-emitting notification
                if key in self.active_incidents:
                    self.active_incidents[key]["status"] = "ACTIVE"
                    self.active_incidents[key]["last_updated_at"] = alert["timestamp"]
                logger.debug(f"Suppressed duplicate alert for {loc} ({event_type}) within 15-minute window.")
                continue

            # Set status to ACTIVE for dispatch
            alert["status"] = "ACTIVE"
            self.active_incidents[key] = alert
            self.last_emitted[key] = now_epoch
            emitted_alerts.append(alert)
            logger.warning(f"[ALERT EMITTED] {loc} - {event_type} ({alert['severity']}): {alert['explanation']}")

        return emitted_alerts

    def check_and_resolve_incidents(self, current_corridor_speeds: Dict[str, float]) -> List[Dict[str, Any]]:
        """
        Checks active incidents and transitions status to RESOLVED when traffic speeds recover.

        Args:
            current_corridor_speeds (Dict[str, float]): Current speed map {location: speed_kmh}.

        Returns:
            List[Dict[str, Any]]: List of resolved incident alerts.
        """
        resolved_alerts = []
        keys_to_remove = []

        for key, incident in self.active_incidents.items():
            loc, event_type = key
            cur_speed = current_corridor_speeds.get(loc)

            if cur_speed is not None and cur_speed >= 32.0: # Speed recovered above threshold
                incident["status"] = "RESOLVED"
                incident["resolved_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
                incident["explanation"] = f"Incident RESOLVED for {loc}. Traffic speed recovered to {cur_speed} km/h."
                resolved_alerts.append(incident)
                keys_to_remove.append(key)
                logger.info(f"[ALERT RESOLVED] {loc} - {event_type}: Speed recovered to {cur_speed} km/h.")

        for key in keys_to_remove:
            self.active_incidents.pop(key, None)

        return resolved_alerts
