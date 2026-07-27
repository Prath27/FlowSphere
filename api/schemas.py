"""
Normalized Data Schemas and Validation Module for UrbanPulse Platform.

Defines Pydantic v2 schemas for raw incoming payloads and the unified
NormalizedTrafficEvent contract with automated Data Quality scoring (0-100%).
"""

import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator


class RawTrafficPayload(BaseModel):
    """Schema for raw incoming TomTom traffic flow event payloads."""
    timestamp: str
    city_name: str
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    current_speed: float = Field(..., ge=0.0, le=250.0)
    free_flow_speed: float = Field(..., ge=1.0, le=250.0)
    current_travel_time: int = Field(..., ge=0)
    free_flow_travel_time: int = Field(..., ge=0)
    congestion_ratio: float = Field(..., ge=0.0, le=5.0)
    congestion_level: str
    confidence: float = Field(..., ge=0.0, le=1.0)
    road_closure: bool = False
    data_source: str = "TomTom_API"


class RawWeatherPayload(BaseModel):
    """Schema for raw incoming OpenWeatherMap event payloads."""
    timestamp: str
    city_name: str
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    temperature: float = Field(..., ge=-50.0, le=60.0)
    humidity: float = Field(..., ge=0.0, le=100.0)
    weather_condition: str
    wind_speed: float = Field(..., ge=0.0, le=150.0)
    aqi: int = Field(..., ge=1, le=5)
    pm2_5: float = Field(..., ge=0.0)
    pm10: float = Field(..., ge=0.0)
    data_source: str = "OpenWeather_API"


class NormalizedTrafficEvent(BaseModel):
    """
    Unified Normalized Traffic Event Contract for UrbanPulse.
    Harmonizes traffic flow, weather, and camera count data into a standard record.
    """
    event_id: str
    timestamp: str
    location_id: str
    location_name: str
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    road_name: str = "Main Arterial Corridor"
    zone_id: str = "Zone_Central"
    traffic_volume: int = Field(default=0, ge=0)
    average_speed: float = Field(..., ge=0.0, le=250.0)
    free_flow_speed: float = Field(..., ge=1.0, le=250.0)
    traffic_density: float = Field(default=0.0, ge=0.0) # vehicles/km
    congestion_ratio: float = Field(..., ge=0.0, le=5.0)
    congestion_level: str # 'Low', 'Medium', 'High', 'Critical'
    incident_type: Optional[str] = None # 'ACCIDENT', 'ROAD_WORK', 'QUEUE_BUILDING', None
    weather_condition: str = "Clear"
    temperature: float = 28.0
    humidity: float = 75.0
    aqi_index: int = 1
    source: str = "UrbanPulse_Ingest_Engine"
    source_type: str = "REALTIME_API" # 'REALTIME_API', 'STREAM_KAFKA', 'CV_CAMERA', 'SIMULATION'
    data_quality_score: float = Field(default=1.0, ge=0.0, le=1.0)
    created_at: str = Field(default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat())

    @field_validator("congestion_level")
    @classmethod
    def validate_congestion_level(cls, v: str) -> str:
        valid_levels = {"Low", "Medium", "High", "Critical"}
        if v not in valid_levels:
            return "Medium"
        return v


def compute_data_quality_score(payload: Dict[str, Any]) -> float:
    """
    Computes a Data Quality Score (0.0 to 1.0 / 0-100%) for an incoming payload.

    Quality Criteria Evaluated:
    1. Schema Completeness (30% weight): Presence of essential fields.
    2. Coordinate Validity (20% weight): Latitude & Longitude in valid range.
    3. Speed Plausibility (20% weight): Speed strictly between 0 and 200 km/h.
    4. Timestamp Freshness (15% weight): Valid ISO timestamp string.
    5. Sensor Confidence (15% weight): API sensor confidence rating.

    Returns:
        float: Calculated Data Quality Score between 0.0 and 1.0.
    """
    score = 1.0
    penalties = 0.0

    # 1. Field Completeness Check
    required_fields = ["city_name", "latitude", "longitude", "current_speed", "timestamp"]
    missing = [f for f in required_fields if f not in payload or payload[f] is None]
    if missing:
        penalties += 0.30 * (len(missing) / len(required_fields))

    # 2. Coordinate Check
    lat = payload.get("latitude")
    lon = payload.get("longitude")
    if lat is None or lon is None or not (-90.0 <= lat <= 90.0) or not (-180.0 <= lon <= 180.0):
        penalties += 0.20

    # 3. Speed Range Check
    speed = payload.get("current_speed")
    if speed is None or not (0.0 <= speed <= 200.0):
        penalties += 0.20

    # 4. Timestamp Validation
    ts = payload.get("timestamp")
    if not ts or not isinstance(ts, str) or len(ts) < 10:
        penalties += 0.15

    # 5. Confidence Score
    conf = payload.get("confidence", 1.0)
    if isinstance(conf, (int, float)) and conf < 0.70:
        penalties += 0.15 * (1.0 - conf)

    final_score = round(max(0.0, min(1.0, score - penalties)), 3)
    return final_score
