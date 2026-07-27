# 🚦 UrbanPulse: Production-Grade Traffic Intelligence & Decision Platform Architecture

> **Architectural Specification Document**  
> **Target System**: Next-Generation Smart City Traffic Intelligence, Management & AI Decision System  
> **Focus Domain**: Intelligent Transportation Systems (ITS), Real-time Stream Analytics, Computer Vision & Predictive Mobility  

---

## 🧭 Executive Architecture Vision

The **UrbanPulse Traffic Intelligence Platform** evolves the existing PySpark Medallion Lakehouse into an **enterprise production-grade Intelligent Transportation System (ITS)**. The upgraded architecture seamlessly combines real-time streaming, big data lakehouse batch analytics, computer vision camera intelligence, explainable machine learning forecasting, and real-time operational control dashboards.

### Core Strategic Focus: Traffic Intelligence Capabilities (20 Key Domains)
1. **Real-time Traffic Monitoring**: Live velocity, travel time, and flow tracking across 15 Mumbai corridors.
2. **Traffic Congestion Detection**: Automated bottleneck identification using dynamic speed-ratio metrics.
3. **Traffic Speed Analysis**: Real-time vs free-flow speed variance and historical corridor speed profiling.
4. **Traffic Volume Estimation**: Multi-modal vehicle counts (cars, buses, trucks, bikes) via computer vision.
5. **Traffic Incident Detection**: Instant alerting for abnormal queue building and sudden speed drops.
6. **Accident Detection (CV)**: OpenCV/YOLOv8 vision detection of stationary vehicles and lane blockages.
7. **Traffic Density Estimation**: Vehicle spatial concentration (vehicles/km per lane).
8. **Congestion Prediction**: 30-minute and 24-hour predictive congestion index forecasting.
9. **Travel Time Prediction**: ML-driven dynamic ETA calculations accounting for weather and peak hours.
10. **Traffic Anomaly Detection**: Isolation Forest flagging of unprecedented traffic patterns.
11. **Route Intelligence**: Turn-by-turn road polyline routing with eco-friendly & speed-optimized recommendations.
12. **Hotspot Detection**: Spatial identification of recurring bottleneck junctions.
13. **Historical Traffic Analytics**: Time-series aggregation across hourly, daily, and monthly trends.
14. **Weather Impact Analysis**: Correlation of rainfall, humidity, and visibility on corridor capacity.
15. **Event-Based Impact Analysis**: Peak hour and holiday impact modeling on city arterial roads.
16. **Road / Ward / Zone Intelligence**: Micro-level spatial segmentation across Mumbai administrative zones.
17. **Explainable Predictions (XAI)**: SHAP-based feature attribution explaining *why* a delay is predicted.
18. **AI-Generated Traffic Insights**: Dynamic NLP text synthesis generating executive operator summaries.
19. **Real-Time Operational Dashboard**: High-frequency WebSocket control room UI with 3D map visuals.
20. **Historical Analytics Dashboard**: Deep-dive interactive analytics for urban planners and traffic authorities.

---

## 🏛️ 1. High-Level System Architecture

```text
+-------------------------------------------------------------------------------------------------------------------+
|                                            VISUAL & SENSOR INGESTION LAYER                                        |
|   +--------------------------+   +--------------------------+   +---------------------------------------------+   |
|   |  TomTom Traffic Flow API |   |  OpenWeather Weather & AQI|   |  CCTV Traffic Camera Feeds / Video Streams  |   |
|   |  (15 Mumbai Junctions)   |   |  (Temp, AQI, PM2.5, Rain)|   |  (YOLOv8 Multi-modal Vehicle Counter & CV)  |   |
|   +------------+-------------+   +------------+-------------+   +----------------------+----------------------+   |
+----------------|------------------------------|----------------------------------------|--------------------------+
                 |                              |                                        |
                 v                              v                                        v
+-------------------------------------------------------------------------------------------------------------------+
|                                          STREAMING & EVENT BROKER LAYER                                           |
|   +-----------------------------------------------------------------------------------------------------------+   |
|   |  Apache Kafka Event Broker (AWS EC2 / Docker Cluster)                                                     |   |
|   |  Topics: mumbai-traffic-events | mumbai-weather-events | mumbai-cv-counts | mumbai-traffic-alerts           |   |
|   |  Resilience: Local JSON Buffer Fallback (data/bronze/raw_events/)                                         |   |
|   +-----------------------------------+-----------------------------------------------------------------------+   |
+---------------------------------------|---------------------------------------------------------------------------+
                                        |
                 +----------------------+----------------------+
                 |                                             |
                 v                                             v
+-----------------------------------------------+ +-----------------------------------------------------------------+
|   PYSPARK MEDALLION LAKEHOUSE (BATCH/ETL)     | |            REAL-TIME STREAM PROCESSING & FASTAPI              |
|                                               | |                                                                 |
| 🥉 BRONZE: Raw Partitioned Parquet Landing     | |   +---------------------------------------------------------+   |
| 🥈 SILVER: Deduplication, Noise Cleaning,     | |   |  FastAPI Async Web Server & WebSockets Gateway          |   |
|            Temporal Feature Engineering       | |   |  Endpoints: /api/v1/corridors, /api/v1/predict/journey   |   |
| 🥇 GOLD: Multi-stream Hourly Joins,           | |   |  WebSocket Channel: /api/v1/stream/live                 |   |
|          Analytics Summary & Feature Marts    | |   +----------------------------+----------------------------+   |
+-----------------------+-----------------------+ +----------------------------|------------------------------------+
                        |                                                      |
                        v                                                      v
+-----------------------------------------------+ +-----------------------------------------------------------------+
|   AWS S3 CLOUD LAKEHOUSE & ML RETRAINING      | |         POSTGRESQL + TIMESCALEDB OPERATIONAL STORE            |
|                                               | |                                                                 |
| - s3://smartcity-traffic-analytics/           | | - Hypertable: traffic_realtime_metrics (indexed by loc & time)   |
| - Random Forest Speed Regressor (t+30m)       | | - Hypertable: weather_aqi_metrics                               |
| - XGBoost AQI & Congestion Regressors         | | - Table: traffic_incidents_alerts                               |
| - SHAP Explainability Engine & MLflow         | | - Sub-10ms query performance for live dashboard & REST APIs     |
+-----------------------------------------------+ +-----------------------------------+-----------------------------+
                                                                                       |
                                                                                       v
+-------------------------------------------------------------------------------------------------------------------+
|                                      FRONTEND DECISION & CONTROL ROOM UI                                          |
|                                                                                                                   |
|   +-----------------------------------------------------------------------------------------------------------+   |
|   |  Glassmorphism Control Room Web App (HTML5/JS / Next.js / Streamlit)                                       |   |
|   |  - Real-Time Live Traffic Map (Leaflet.js + Deck.gl 3D Extrusions + OSRM Turn-by-Turn Routing)             |   |
|   |  - Executive Decision Support Card (SAFE / MODERATE / AVOID Departure Advisory)                           |   |
|   |  - Explainable AI Drawer (SHAP feature attribution: Speed Drop breakdown)                                 |   |
|   |  - Computer Vision CCTV Feed & Live Vehicle Density Gauge                                                 |   |
|   +-----------------------------------------------------------------------------------------------------------+   |
+-------------------------------------------------------------------------------------------------------------------+
```

---

## 🧩 2. Component Architecture

The platform is structured into 6 decoupled microservice layers:

### 1. Visual & Sensor Data Ingestion Layer
- **TomTom Ingestion Engine (`api/tomtom_client.py`)**: Fetches traffic speed, free flow velocity, travel time, and confidence across 15 corridors.
- **OpenWeather Ingestion Engine (`api/openweather_client.py`)**: Ingests weather conditions, temperature, humidity, visibility, AQI index (1-5), PM2.5, and PM10.
- **Computer Vision Ingestion Engine (`cv/vehicle_counter.py`)**: Processes CCTV video streams/MP4 feeds using **YOLOv8** to count vehicles (Cars, Buses, Trucks, Motorcycles), calculate lane occupancy %, and detect stopped vehicles (accidents).

### 2. Streaming & Resilience Broker Layer
- **Apache Kafka Cluster**: Managed event bus with dedicated topics:
  - `mumbai-traffic-events`: Speed and flow payloads.
  - `mumbai-weather-events`: Meteorological & air pollution metrics.
  - `mumbai-cv-counts`: Visual vehicle count & density stream.
  - `mumbai-traffic-alerts`: System anomalies and accident alerts.
- **Local Disk Fallback Buffer**: If Kafka is unreachable, producers buffer events to `data/bronze/buffer/` without losing data.

### 3. Big Data Medallion Lakehouse Engine (Batch Processing)
- **Bronze Layer (`etl/bronze.py`)**: Schema-enforced raw Parquet ingestion with metadata audit columns (`ingested_at`, `source_system`).
- **Silver Layer (`etl/silver.py`)**: Event deduplication via `.dropDuplicates(["city_name", "timestamp"])`, outlier filtering, temporal feature extraction (`hour`, `day_of_week`, `is_weekend`, `is_peak_hour`).
- **Gold Layer (`etl/gold.py`)**: Multi-stream temporal joins producing `gold/feature_mart` and `gold/analytics`.

### 4. Machine Learning & Decision Intelligence Layer
- **Future Speed Regressor (`ml/train_models.py`)**: Predicts speed at $t+30\text{m}$ using historical patterns, weather, AQI, and current speed.
- **AQI & Congestion Regressors**: Predicts air pollution and congestion ratio $t+30\text{m}$ ahead.
- **Anomaly Detection Engine**: **Isolation Forest** flagging unannounced traffic jams or severe speed anomalies.
- **Explainable AI (XAI)**: **SHAP (SHapley Additive exPlanations)** calculating exact feature impact (e.g., `Rain: -4.2 km/h`, `Peak Hour: -8.1 km/h`).
- **Dynamic NLP Insights Engine**: Converts ML predictions into human-readable operator recommendations.

### 5. Backend REST API & WebSockets Gateway
- **FastAPI Application (`api/main.py`)**: High-performance asynchronous API server providing REST endpoints for journey recommendations, corridor analytics, and incident reports.
- **WebSockets Streaming Server**: Real-time push channel delivering Kafka events directly to the frontend.

### 6. Operational Data Store & UI Layer
- **TimescaleDB**: Time-series optimized PostgreSQL database providing instant sub-10ms queries for dashboard widgets.
- **Decision Support Dashboard (`powerbi/dashboard.html`)**: Glassmorphism UI rendering OSRM turn-by-turn routes, 3D spatial Deck.gl heatmaps, Chart.js trends, and CCTV vision feeds.

---

## 🔀 3. End-to-End Data Flows

### Real-Time Flow (Latency: < 500ms)
```text
[CCTV Video / APIs] ──► [Kafka Broker] ──► [FastAPI WebSockets Gateway] ──► [TimescaleDB] ──► [Live UI Dashboard]
```
1. Live APIs and CCTV cameras ingest data every 30 seconds.
2. Kafka publishes events to streaming topics.
3. FastAPI WebSocket gateway consumes events and pushes updates immediately to active control room web browser sessions.
4. Concurrently, data is written to TimescaleDB for instant UI filtering.

### Batch Lakehouse Flow (Frequency: Hourly/Daily)
```text
[Kafka / Fallback Buffer] ──► [PySpark Bronze] ──► [PySpark Silver] ──► [PySpark Gold] ──► [AWS S3 Bucket]
```
1. PySpark reads accumulated JSON/Parquet landing files.
2. Deduplicates, cleans, and extracts temporal features into Silver zone.
3. Joins Traffic and Weather streams into Gold analytics feature marts.
4. Syncs curated Parquet partitions to AWS S3 (`s3://smartcity-traffic-analytics/`).

### Machine Learning Flow
```text
[Gold Feature Mart] ──► [Feature Scaling] ──► [Train RF & XGBoost (y_t+30m)] ──► [SHAP Attribution] ──► [Serialize .joblib & MLflow]
```
1. ML pipeline loads Gold Feature Mart data.
2. Shifts target variable to future speed ($t+30\text{m}$) to eliminate target data leakage.
3. Trains Random Forest (Speed) & XGBoost (AQI).
4. Generates SHAP explanation trees and serializes `.joblib` model artifacts.

---

## 🗄️ 4. Database Architecture (TimescaleDB / PostgreSQL Schema)

To provide ultra-fast dashboard queries while preserving the PySpark Lakehouse for batch storage, we introduce **PostgreSQL + TimescaleDB**.

```sql
-- Enable TimescaleDB extension
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- 1. Real-Time Corridor Metrics (Hypertable)
CREATE TABLE traffic_realtime_metrics (
    recorded_at TIMESTAMPTZ NOT NULL,
    corridor_id VARCHAR(50) NOT NULL,
    corridor_name VARCHAR(100) NOT NULL,
    current_speed DOUBLE PRECISION NOT NULL,
    free_flow_speed DOUBLE PRECISION NOT NULL,
    travel_time_seconds INT NOT NULL,
    congestion_ratio DOUBLE PRECISION NOT NULL,
    congestion_level VARCHAR(20) NOT NULL,
    data_source VARCHAR(50) NOT NULL
);
SELECT create_hypertable('traffic_realtime_metrics', 'recorded_at');

-- 2. Computer Vision CCTV Density Stream (Hypertable)
CREATE TABLE cv_vehicle_counts (
    recorded_at TIMESTAMPTZ NOT NULL,
    camera_id VARCHAR(50) NOT NULL,
    corridor_name VARCHAR(100) NOT NULL,
    total_vehicle_count INT NOT NULL,
    car_count INT NOT NULL,
    bus_count INT NOT NULL,
    truck_count INT NOT NULL,
    bike_count INT NOT NULL,
    lane_occupancy_pct DOUBLE PRECISION NOT NULL,
    incident_flag BOOLEAN DEFAULT FALSE
);
SELECT create_hypertable('cv_vehicle_counts', 'recorded_at');

-- 3. Weather & Environmental Metrics (Hypertable)
CREATE TABLE weather_aqi_metrics (
    recorded_at TIMESTAMPTZ NOT NULL,
    corridor_name VARCHAR(100) NOT NULL,
    temperature DOUBLE PRECISION,
    humidity DOUBLE PRECISION,
    weather_condition VARCHAR(50),
    aqi_index INT NOT NULL,
    pm2_5 DOUBLE PRECISION,
    pm10 DOUBLE PRECISION
);
SELECT create_hypertable('weather_aqi_metrics', 'recorded_at');

-- 4. Traffic Anomalies & Incident Alerts Table
CREATE TABLE traffic_incidents_alerts (
    alert_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    corridor_name VARCHAR(100) NOT NULL,
    alert_type VARCHAR(50) NOT NULL, -- 'ACCIDENT', 'SEVERE_CONGESTION', 'AQI_SPIKE'
    severity VARCHAR(20) NOT NULL,    -- 'LOW', 'MEDIUM', 'CRITICAL'
    description TEXT NOT NULL,
    is_resolved BOOLEAN DEFAULT FALSE
);
```

---

## 🛠️ 5. Technology Choices & Justification Matrix

| Technology | Role / Layer | WHY We Need It | WHAT Problem It Solves | WHERE It Fits | WHY It Is Better Than Current Approach |
|---|---|---|---|---|---|
| **FastAPI + Uvicorn** | Backend API & WebSockets Gateway | To expose ML predictions and live metrics via HTTP/REST endpoints. | Eliminates reliance on static batch CSV files; enables dynamic client-server interaction. | Between Database/Kafka and Frontend UI | Replaces static HTML JS logic with production-grade backend API service. |
| **PostgreSQL + TimescaleDB** | Operational Data Store (ODS) | High-performance time-series data indexing for real-time querying. | Parquet file queries are too slow for real-time UI dashboards (< 10ms target). | Analytics Serving Layer | Enables instant SQL aggregations, time-bucket queries, and spatial indexing. |
| **YOLOv8 + OpenCV** | Computer Vision Camera Sensing | Physical vehicle counting, density estimation, and accident detection from video feeds. | TomTom API only provides average speed, not physical vehicle volume or CCTV accident detection. | Visual Ingestion Layer | Adds multi-modal camera intelligence (cars, buses, trucks, stopped vehicle detection). |
| **PyTorch / XGBoost + SHAP** | Explainable AI & Forecasting | Future $t+30\text{m}$ predictive forecasting with feature contribution explainability. | Fixes current ML target data leakage ($y_t = x_t$) and explains *why* traffic speed drops. | Machine Learning Layer | Provides true future forecasting and transparent XAI operator reasoning. |
| **Docker & Docker Compose** | Microservice Containerization | Automated, reproducible single-command system deployment. | Manually starting Kafka, PySpark, Python scripts, and web servers is error-prone. | DevOps & Deployment Layer | Enables `docker-compose up` execution on any machine (Windows, Linux, Cloud). |
| **WebSockets Channel** | Real-Time Push Communication | Direct server-to-browser streaming of live traffic events and alerts. | Browser refresh or HTTP polling wastes bandwidth and causes latency. | Frontend-Backend Gateway | Real-time push updates within 50ms of Kafka event publication. |
| **MLflow** | MLOps Tracking & Model Registry | Tracking ML experiments, hyperparameters, RMSE scores, and model versions. | Currently model `.joblib` files are overwritten without audit trails or metrics logging. | MLOps Management Layer | Ensures reproducible model lineage and enterprise model governance. |

---

## 📈 6. Scalability Strategy & Production Readiness

1. **Horizontal Scaling**: FastAPI application processes run behind an **Nginx Load Balancer** with multiple Uvicorn worker instances.
2. **Kafka Partitioning**: Topics are partitioned by `corridor_name` (15 partitions), allowing parallel worker consumption without message contention.
3. **PySpark Cluster Execution**: Spark jobs run in yarn/standalone mode, scaling linearly across worker nodes for heavy lakehouse processing.
4. **TimescaleDB Chunk Retention**: Automated retention policies drop raw minute-level data older than 90 days while preserving hourly aggregated continuous aggregates.
5. **Zero-Downtime Resilience**: If any external API fails or Kafka goes offline, local fallback file buffering ensures zero data loss.

---

## 🎯 Architecture Approval & Next Implementation Phase

This architecture bridges the gap between **Big Data Engineering**, **Machine Learning**, **Computer Vision**, and **Full-Stack Systems**.

### Ready for Next Phase:
Upon approval, implementation will proceed systematically according to **Priority 1 (Critical)** objectives:
1. Fix ML Target Data Leakage in [`ml/train_models.py`](file:///c:/Users/handa_u3yc7xd/Desktop/Traffic/ml/train_models.py).
2. Create FastAPI Backend Service ([`api/main.py`](file:///c:/Users/handa_u3yc7xd/Desktop/Traffic/api/main.py)).
3. Connect Dashboard UI to Live Backend Endpoints.
4. Create Docker Containerization Configuration (`docker-compose.yml`).
