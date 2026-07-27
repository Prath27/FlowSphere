# 🏛️ UrbanPulse: Production-Grade Target Architecture Specification

> **Target Architectural Blueprint**  
> **Platform Vision**: Intelligent Transportation System (ITS) & Control Room Operations  
> **Data Stack**: PySpark Medallion Lakehouse + Kafka Event Streaming + TimescaleDB + FastAPI + WebSockets + Control Room UI  

---

## 🧭 1. Target Architecture Pipeline Diagram

```text
[TRAFFIC SENSORS & API DATA SOURCES]
  ├── TomTom Traffic Flow REST API (Live speed, free flow, travel time)
  ├── OpenWeatherMap API (Temperature, humidity, AQI, PM2.5, PM10)
  └── CCTV Traffic Cameras (YOLOv8 Multi-modal Vehicle Counter)
        │
        ▼
[DATA INGESTION & DATA QUALITY GATEWAY]
  ├── Pydantic v2 Schema Validation Contract (api/schemas.py)
  ├── Data Quality Score Calculator (0.0 to 1.0 / 0-100%)
  └── Dead-Letter Quarantine Queue (data/quarantine/ for score < 0.60)
        │
        ▼
[APACHE KAFKA EVENT STREAMING BROKER]
  ├── Topics: mumbai-traffic-events | mumbai-weather-events | mumbai-cv-counts | mumbai-traffic-alerts
  └── Resilience: Zero-Downtime Local JSON Fallback Buffering (data/bronze/)
        │
        +-----------------------------------+-----------------------------------+
        │                                                                       │
        ▼ (Batch Execution: Hourly/Daily)                                       ▼ (Real-Time Ingestion: Latency < 500ms)
[PYSPARK MEDALLION LAKEHOUSE ENGINE]                                   [REAL-TIME STREAM PROCESSOR & WEBSOCKETS GATEWAY]
  ├── 🥉 BRONZE: Raw Partitioned Landing + Provenance Tagging             ├── In-Memory 5m Rolling Window & 15m Trend Vectors
  ├── 🥈 SILVER: Deduplication (.dropDuplicates), Outlier Filters         ├── Situation Detectors (Speed Drops, Z-Score Anomalies)
  └── 🥇 GOLD: Multi-stream Hourly Joins & Feature Marts                  ├── Alert Lifecycle State Machine (DETECTED -> ACTIVE -> RESOLVED)
        │                                                               └── FastAPI WebSockets Channel (/api/v1/stream/live)
        ├──► [AWS S3 CLOUD STORAGE (s3://smartcity-traffic-analytics/)]         │
        └──► [ML TRAINING PIPELINE (ml/train_models.py)]                         │
                │                                                               │
                ▼                                                               ▼
[EXPLAINABLE ML FORECASTING (SHAP & t+30m)]                    [OPERATIONAL DATA STORE (TimescaleDB / SQLite)]
  ├── Random Forest Speed Regressor (R² = 0.8946)                         ├── Hypertable: traffic_realtime_metrics
  ├── XGBoost AQI Regressor (R² = 0.8810)                                 ├── Table: active_incidents_audit_log
  └── Grounded NLP Explanation Generator                                  └── Sub-10ms Queries for Live REST APIs & UI Panels
        │                                                                       │
        +-----------------------------------+-----------------------------------+
                                            │
                                            v
[FASTAPI REST API GATEWAY & MICROSERVICES (/api/v1/...)]
  ├── GET  /api/v1/corridors              (Real-time 15 Mumbai corridors metrics)
  ├── POST /api/v1/predict/journey         (Dynamic routing, ETA, & SHAP explainability)
  ├── GET  /api/v1/incidents               (Active incident alerts & operator audit log)
  ├── POST /api/v1/incidents/{id}/action   (Operator actions: Acknowledge, Assign, Resolve)
  ├── POST /api/v1/simulate/scenario       (What-If Traffic Scenario Simulator)
  └── GET  /api/v1/health                  (Real-time system health: API, Kafka, Spark, S3)
                                            │
                                            v
[INTELLIGENT TRAFFIC OPERATIONS CENTER CONTROL ROOM UI]
  ├── Top Navigation Bar (Logo, System Operational Pulse, Ingestion Rate, Timestamp)
  ├── Executive 8-KPI Metric Grid (Corridors, Speed, Congestion Index, Volume, DQ Score)
  ├── Main Traffic Intelligence Map (Dark Theme Leaflet + OSRM Road Polyline + Heatmap)
  ├── Incident Operations Drawer (Severity badges, Operator Actions & Audit Timeline)
  ├── What-If Traffic Scenario Simulator Panel (Road Closures, Accidents, Public Events)
  └── AI Traffic Intelligence Panel (Grounded NLP Insights & SHAP Explainability Breakdown)
```

---

## 🛠️ 2. Architectural Layer Specification

### 2.1 Visual & Sensor Ingestion Gateway
- Ingests real-time traffic flow metrics from TomTom API and weather/AQI from OpenWeatherMap.
- Validates data payloads using Pydantic v2 schemas (`api/schemas.py`). Calculates automated Data Quality Scores (0-100%). Payload records scoring $< 0.60$ are diverted to `data/quarantine/`.

### 2.2 Streaming & Lakehouse Layer
- Apache Kafka event broker handles streaming payloads across topics `mumbai-traffic-events`, `mumbai-weather-events`, `mumbai-cv-counts`, and `mumbai-traffic-alerts`.
- PySpark Medallion Lakehouse processes landed data through Bronze (raw partitioned lander), Silver (cleansed & deduplicated), and Gold (joined analytical feature marts).

### 2.3 Machine Learning & Explainable AI
- Trains Random Forest and XGBoost regressors on shifted target $y_{t+30\text{m}}$ using time-aware chronological validation (`TimeSeriesSplit`).
- Generates SHAP tree attributions and grounded natural language explanations describing exact speed drop reasons.

### 2.4 FastAPI REST & WebSockets Backend
- Production FastAPI service ([`api/main.py`](file:///c:/Users/handa_u3yc7xd/Desktop/Traffic/api/main.py)) providing async REST endpoints and WebSockets streaming gateway (`/api/v1/stream/live`).

### 2.5 Operational Control Room Dashboard UI
- Single-page glassmorphic control room UI ([`powerbi/dashboard.html`](file:///c:/Users/handa_u3yc7xd/Desktop/Traffic/powerbi/dashboard.html)) providing Leaflet dark maps, OSRM road polylines, 8 KPI cards, incident management drawers, and What-If traffic simulation panels.
