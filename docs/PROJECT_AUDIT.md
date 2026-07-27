# 🏙️ UrbanPulse: Comprehensive System Architecture & Engineering Code Audit Report

> **Author**: Senior Data Engineer, ML Engineer, Full-Stack Engineer, & UI/UX Architect  
> **Date**: July 27, 2026  
> **Target Repository**: `SmartCity-Traffic-Analytics` (UrbanPulse Platform)  
> **Audit Status**: Complete Baseline System Verification  

---

## 📋 Executive Summary

This document presents an exhaustive, line-by-line technical audit of the **UrbanPulse: Mumbai Smart Mobility & Environmental Decision Support System** codebase. Every component across ingestion, streaming, storage, lakehouse ETL, machine learning, cloud synchronization, and user interface has been inspected against production engineering standards.

UrbanPulse is a **Big Data & Analytics pipeline** designed to collect live traffic flow data (TomTom API) and weather/air quality metrics (OpenWeatherMap API) across **15 key Mumbai junction corridors**, ingest them via Apache Kafka, clean and transform them using PySpark Structured Lakehouse (Medallion Architecture: Bronze $\rightarrow$ Silver $\rightarrow$ Gold), train predictive ML models, sync Parquet tables to AWS S3, and render decision support insights on a web dashboard.

While the local pipeline execution and cloud sync are fully operational, the project currently operates as a **script-driven batch ETL pipeline** rather than an interactive microservices platform. This audit details the current implementation, identifies technical debt, security gaps, and missing enterprise features, and provides a prioritized roadmap for transformation.

---

## 🏛️ A. Current Architecture Diagram

```text
+-------------------------------------------------------------------------------------------------------+
|                                           DATA INGESTION                                              |
|   +------------------------------------+              +------------------------------------+          |
|   |   TomTom Traffic Flow API          |              |   OpenWeather Weather & AQI API    |          |
|   |   (15 Mumbai Junction Corridors)   |              |   (Temperature, AQI, PM2.5, Humidity) |          |
|   +-----------------+------------------+              +-----------------+------------------+          |
+---------------------|---------------------------------------------------|-------------------------------------+
                      |                                                   |
                      v                                                   v
+-------------------------------------------------------------------------------------------------------+
|                                      INGESTION & STREAMING LAYER                                      |
|   +-----------------------------------------------------------------------------------------------+   |
|   |   Apache Kafka Event Broker (AWS EC2 Ubuntu 22.04 LTS @ 13.217.6.185:9092)                    |   |
|   |   Topics: mumbai-traffic-events | mumbai-weather-events | mumbai-aqi-events                 |   |
|   |   Resilience: Zero-downtime Local JSON Fallback Buffering (data/bronze/)                      |   |
|   +-----------------------------------------------+-----------------------------------------------+   |
+---------------------------------------------------|---------------------------------------------------+
                                                    |
                                                    v
+-------------------------------------------------------------------------------------------------------+
|                                   PYSPARK MEDALLION LAKEHOUSE ENGINE                                  |
|                                                                                                       |
|   +-----------------------------------------------------------------------------------------------+   |
|   | 🥉 BRONZE LAYER (Raw Landing Zone)                                                            |   |
|   |    Ingests raw JSON streams, enforces StructType schemas, appends audit metadata               |   |
|   |    Writes partitioned Parquet files (data/bronze/parquet/<topic>/location=<Loc>)              |   |
|   +-----------------------------------------------+-----------------------------------------------+   |
|                                                   |                                                   |
|                                                   v                                                   |
|   +-----------------------------------------------------------------------------------------------+   |
|   | 🥈 SILVER LAYER (Cleansing & Standardization)                                                |   |
|   |    Deduplicates events on (location, timestamp) via .dropDuplicates(), cleans sensor noise     |   |
|   |    Engineers temporal feature columns (hour, day_of_week, day_of_month, is_weekend)           |   |
|   |    Writes clean Parquet files (data/silver/traffic/ and data/silver/weather/)                 |   |
|   +-----------------------------------------------+-----------------------------------------------+   |
|                                                   |                                                   |
|                                                   v                                                   |
|   +-----------------------------------------------------------------------------------------------+   |
|   | 🥇 GOLD LAYER (Analytics & Feature Mart)                                                     |   |
|   |    Joins Silver Traffic & Weather streams on (location, hour, event_date)                     |   |
|   |    Engineers ML features (speed_ratio, delay_time_seconds, congestion_index_pct)              |   |
|   |    Generates location-wise summaries & Feature Mart Parquet tables (data/gold/)               |   |
|   +-----------------------------------------------+-----------------------------------------------+   |
+---------------------------------------------------|---------------------------------------------------+
                                                    |
                                                    v
+-------------------------------------------------------------------------------------------------------+
|                                    CLOUD & CONSUMPTION LAYER                                          |
|   +------------------------------------+  +------------------------------------+  +------------------+|
|   |  AWS S3 Cloud Storage Sync         |  |  Machine Learning Regressors       |  |  Smart City UI   ||
|   |  s3://smartcity-traffic-analytics/ |  |  RF Speed & XGBoost AQI Regressors |  |  7-Section Web   ||
|   |  (ap-south-1 Region)               |  |  (Next 30 Minutes Forecast)        |  |  Decision Room   ||
|   +------------------------------------+  +------------------------------------+  +------------------+|
+-------------------------------------------------------------------------------------------------------+
```

---

## 🛠️ B. Current Technology Stack

| Layer | Primary Technologies | File / Directory Locations | Implementation Status |
|---|---|---|---|
| **Core Language** | Python 3.12, PyYAML, Pydantic 2.x | `config/settings.py`, `utils/*.py` | ✅ Fully Implemented |
| **API Data Sources** | TomTom Traffic Flow API, OpenWeatherMap Current & AQI APIs | `api/tomtom_client.py`, `api/openweather_client.py` | ✅ Fully Implemented (with Mock Fallback) |
| **Event Streaming** | Apache Kafka 3.6.1, ZooKeeper (AWS EC2 @ `13.217.6.185:9092`) | `kafka/city_producer.py` | ✅ Implemented (with Local Disk Fallback) |
| **Distributed Data Engine**| Apache Spark / PySpark 3.5.0, Hadoop S3A DLLs | `spark/spark_session.py`, `etl/*.py` | ✅ Fully Implemented |
| **Data Storage & Lakehouse**| Apache Parquet, JSON, AWS S3 (`boto3`) | `data/`, `aws/s3_uploader.py` | ✅ Fully Implemented |
| **Machine Learning** | Scikit-Learn 1.4+ (Random Forest), XGBoost 3.3+ | `ml/train_models.py`, `models/*.joblib` | ⚠️ Partially Implemented (Target leakage issue) |
| **Routing & Maps** | OpenStreetMap OSRM REST Service, Leaflet.js 1.9.4 | `powerbi/dashboard.html` | ✅ Fully Implemented (Client-side) |
| **User Interface** | Vanilla HTML5, Glassmorphic CSS3, Chart.js, FontAwesome | `powerbi/dashboard.html` | ⚠️ Partially Implemented (Driven by client-side logic) |
| **Backend Web Server** | None (Batch script orchestrator) | `utils/run_full_pipeline.py` | ❌ Not Implemented |
| **Database Layer** | None (File-based Parquet storage only) | N/A | ❌ Not Implemented |
| **Computer Vision** | None | N/A | ❌ Not Implemented |
| **Containerization** | Bash script for EC2 deployment (`setup_ec2_kafka.sh`) | `kafka/scripts/` | ❌ Missing Dockerfile / docker-compose |
| **Authentication** | None | N/A | ❌ Not Implemented |

---

## 🔄 C. End-to-End Data Flow

```text
[1. REST APIs (TomTom / OpenWeather)]
                 │
                 ▼ (HTTP GET JSON Payloads)
[2. Kafka Producer (city_producer.py)] ──(If Broker Down)──► [Local Disk Buffer (data/bronze/)]
                 │
                 ▼ (Topics: mumbai-traffic-events, mumbai-weather-events, mumbai-aqi-events)
[3. PySpark Ingestion Engine (etl/bronze.py)]
                 │
                 ▼ (Schema Enforcement & Parquet Appends)
[4. Bronze Lakehouse Zone (data/bronze/parquet/)]
                 │
                 ▼ (Deduplication, Noise Cleaning, Temporal Engineering)
[5. Silver Lakehouse Zone (data/silver/)]
                 │
                 ▼ (Multi-stream Temporal Hour Join & Aggregations)
[6. Gold Analytics Feature Mart (data/gold/)]
        │                                  │
        ▼                                  ▼
[7. AWS S3 Cloud Sync]           [8. ML Training Pipeline (ml/train_models.py)]
(s3://smartcity-traffic...)      (mumbai_traffic_speed_rf.joblib, mumbai_aqi_xgboost.joblib)
                                           │
                                           ▼ (Export CSVs)
                                 [9. Dashboard (dashboard.html)]
```

---

## 🔍 D. Comprehensive Component Audit & Verification

### 1. Ingestion Layer (`api/`)
- **TomTom Client (`tomtom_client.py`)**: Fully functional. Requests live speed, free flow speed, travel time, and confidence. Calculates `congestion_ratio` and assigns categorical levels (`Low`, `Medium`, `High`). Includes a fallback synthetic mock generator if API key is invalid/absent.
- **OpenWeather Client (`openweather_client.py`)**: Fully functional. Fetches weather (temperature, humidity, weather condition) and air pollution metrics (AQI index 1-5, PM2.5, PM10, CO, NO2). Includes synthetic mock fallback.

### 2. Streaming Layer (`kafka/`)
- **City Producer (`city_producer.py`)**: Functional event producer targeting 15 Mumbai junction corridors (*Dadar, Airport T2, Andheri, Bandra, BKC, Powai, Borivali, Marine Drive, CST, Lower Parel, Thane, Navi Mumbai, Kurla, Ghatkopar, Chembur*).
- **Resilience Strategy**: If the EC2 Kafka broker is unreachable, it logs a warning and writes raw JSON event buffers directly to `data/bronze/` locally.

### 3. PySpark Medallion Lakehouse (`etl/` & `spark/`)
- **Spark Session Builder (`spark_session.py`)**: Singleton pattern configuring JVM flags (`-Xmx4g`), Hive support, and Hadoop S3A connectors.
- **Bronze Layer (`bronze.py`)**: Enforces explicit `StructType` schemas for traffic and weather events, appends metadata columns (`ingested_at`, `source_file`), and writes partitioned Parquet files.
- **Silver Layer (`silver.py`)**: Performs `.dropDuplicates(["city_name", "timestamp"])`, filters invalid sensor readings (speed $< 0$ or $> 200$ km/h), extracts temporal dimensions (`hour`, `day_of_week`, `day_of_month`, `is_weekend`).
- **Gold Layer (`gold.py`)**: Joins Silver traffic and weather datasets on `(city_name, year, month, day_of_month, hour)`. Calculates derived KPI features (`speed_ratio`, `delay_time_seconds`, `congestion_index_pct`) and aggregates by location and hour.

### 4. Machine Learning Components (`ml/`)
- **Random Forest Speed Regressor (`mumbai_traffic_speed_rf.joblib`)**: Trains on features `[avg_current_speed, avg_free_flow_speed, avg_temperature, avg_humidity, avg_aqi, hour, day_of_week]`.
- **XGBoost AQI Regressor (`mumbai_aqi_xgboost.joblib`)**: Trains on features `[avg_temperature, avg_humidity, avg_pressure, avg_wind_speed, avg_current_speed, hour]`.
- ⚠️ **Critical ML Flaw Identified**: In `train_models.py` (lines 98-99), the target variable `y` is set to `df["avg_current_speed"]` using `avg_current_speed` in feature matrix `X`. The model is predicting current speed from current speed rather than predicting future speed at timestamp $t + 30\text{m}$.

### 5. Frontend & UI/UX (`powerbi/dashboard.html`)
- **Visual Quality**: High aesthetic quality with dark mode glassmorphism, responsive grid layout, Chart.js visualizations, and Leaflet.js interactive maps.
- **OSRM Integration**: Calls live OpenStreetMap OSRM REST service (`router.project-osrm.org`) to render real road polylines between selected Mumbai junctions.
- ⚠️ **Client-Side Simulation Limitation**: The UI does not query a live backend API server. Instead, it reads a static JavaScript object embedded in the HTML and calculates route speed/time using client-side formulas.

---

## ❌ E. Missing Features & Critical Limitations

1. **No Backend REST API Server**: Missing FastAPI or Flask service to expose predictions, historical metrics, and routing recommendations over HTTP endpoints (`/api/v1/...`).
2. **No Real-Time Push Communication**: Missing WebSockets or Server-Sent Events (SSE) to push live stream events to the dashboard without manual browser reloads.
3. **No Database Layer**: No relational (PostgreSQL) or time-series (TimescaleDB / InfluxDB) database. Everything relies on flat file Parquet storage.
4. **No Computer Vision Module**: Completely lacks CCTV camera stream integration, YOLO vehicle detection/counting, ANPR (license plate recognition), or video analytics.
5. **No Containerization (Docker)**: Missing `Dockerfile` and `docker-compose.yml` for unified local setup.
6. **No Authentication / Authorization**: Missing JWT token authentication, user roles (Admin vs Smart City Operator), or API rate limiting.
7. **No Automated Workflow Orchestration**: Missing Apache Airflow DAGs for scheduled daily pipeline triggers and model re-training.
8. **No MLOps Experiment Tracking**: Missing MLflow or DVC for tracking hyperparameter experiments, model lineage, and metrics logging.

---

## 🚨 F. Security, Scalability & Bottleneck Audit

| Category | Finding | Impact / Risk |
|---|---|---|
| **Security** | Plaintext API Keys in `.env` & user prompts | Exposed credentials can lead to unauthorized AWS access. Must enforce strict local `.env` protection. |
| **Security** | CORS Wildcard & No Auth | Open API access allowed without JWT tokens or rate limiting. |
| **Scalability** | Single-node Python Execution | Pipeline runs synchronously via `run_full_pipeline.py` rather than distributed worker tasks. |
| **Performance** | OSRM Public Endpoint Dependency | Free public OSRM server (`router.project-osrm.org`) throttles or fails under heavy request loads. |
| **Performance** | Parquet File Accumulation | High frequency small Parquet file generation in Bronze layer creates "small files problem" in HDFS/S3. |
| **Data Integrity** | ML Target Leakage | ML speed model predicts $y_t$ using $x_t$ (current speed predicting current speed) leading to inflated R² scores. |

---

## 🚀 G. Recommended Upgrades & Roadmap

To transform this repository into an **industry-standard, major-grade Traffic Intelligence Platform**, recommendations are categorized across core engineering domains:

### 1. Full-Stack & API Upgrades
- Build a **FastAPI** web service with endpoints:
  - `GET /api/v1/corridors`: List all 15 Mumbai corridors with live metrics.
  - `GET /api/v1/analytics/historical`: Query historical traffic and AQI trends.
  - `POST /api/v1/predict/journey`: Compute ML-based journey predictions and departure advice.
  - `GET /api/v1/stream/live`: WebSocket endpoint streaming real-time Kafka events.

### 2. Machine Learning & AI Upgrades
- **Fix Data Leakage**: Shift target variable to $y_{t+30\text{m}}$ (speed 30 minutes in the future).
- **Time-Series Forecasting**: Implement **LSTM (Long Short-Term Memory)** or **Prophet** for multi-step 24-hour sequence forecasting.
- **Traffic Anomaly Detection**: Implement **Isolation Forest** to automatically flag traffic incidents, accidents, or sudden AQI spikes.

### 3. Computer Vision Addition
- Add a **YOLOv8 / OpenCV Video Analytics Module** (`cv/vehicle_counter.py`) that processes CCTV feeds or traffic camera MP4 files, counts vehicle density (cars, buses, bikes), calculates real-time lane occupancy, and feeds traffic count metrics into the Kafka stream.

### 4. Database & Storage Architecture
- Deploy **PostgreSQL + TimescaleDB** to index Gold Feature Mart metrics for instant sub-second dashboard querying.

### 5. UI/UX & Spatial Visualization
- Upgrade `dashboard.html` to connect directly to the FastAPI REST API & WebSockets.
- Implement **3D Deck.gl Extrusion Heatmaps** where column height represents traffic delay and color represents AQI level.

### 6. DevOps & MLOps Infrastructure
- Create a `docker-compose.yml` running Kafka, ZooKeeper, FastAPI, PostgreSQL, and Streamlit/React frontend in isolated containers.
- Integrate **MLflow** for tracking model metrics and registry versions.

---

## 🎯 H. Priority Ranking Matrix

```text
+---------------------------------------------------------------------------------------------------+
| PRIORITY 1: CRITICAL (Foundation & Correctness)                                                   |
| 1. Fix ML Data Leakage (Predict future t+30m target instead of current t target)                  |
| 2. Implement FastAPI REST Backend Service (Expose ML predictions & analytics endpoints)           |
| 3. Connect Frontend Dashboard to Live FastAPI REST Endpoints (Replace static JS calculations)      |
| 4. Dockerize System (Create Dockerfile & docker-compose.yml for single-command deployment)         |
+---------------------------------------------------------------------------------------------------+
| PRIORITY 2: HIGH VALUE (Feature & Architectural Expansion)                                        |
| 5. Computer Vision Integration (YOLOv8 CCTV Vehicle Density & Queue Length Detection Module)      |
| 6. PostgreSQL / TimescaleDB Database Layer (Store time-series Gold analytics for fast queries)   |
| 7. Real-Time WebSockets Streaming (Push live Kafka events directly to frontend UI)                 |
| 8. Traffic Anomaly & Incident Detection Engine (Isolation Forest for accident/spike alerts)        |
+---------------------------------------------------------------------------------------------------+
| PRIORITY 3: NICE TO HAVE (Enterprise Polish)                                                      |
| 9. Advanced 3D Spatial Deck.gl Heatmap Visualization (3D urban traffic extrusions)               |
| 10. MLflow Experiment Tracking & Model Registry (MLOps tracking & model versioning)               |
+---------------------------------------------------------------------------------------------------+
```

---

## 🔝 Summary: Top 10 Recommended Next Steps

1. **Fix ML Target Leakage**: Modify `ml/train_models.py` to create a shifted target column (`speed_30m_future = current_speed.shift(-1)`) so models predict future traffic speeds ($t+30\text{m}$) rather than current speed.
2. **Build FastAPI REST Backend (`api/main.py`)**: Create a production FastAPI server exposing predictions, corridor status, and journey recommendations via clean JSON APIs.
3. **Connect Frontend UI to Live Backend**: Update `powerbi/dashboard.html` JavaScript to fetch real-time predictions and corridor data directly from FastAPI endpoints.
4. **Implement Docker & Docker Compose (`docker-compose.yml`)**: Package Kafka, PySpark, FastAPI, PostgreSQL, and Dashboard into containerized microservices.
5. **Add Computer Vision CCTV Analytics (`cv/vehicle_counter.py`)**: Implement a YOLOv8 object detection module to analyze traffic camera video streams, count vehicles by class, and compute live lane density.
6. **Integrate PostgreSQL + TimescaleDB**: Replace flat file CSV exports with a time-series database for sub-second analytics querying.
7. **Implement WebSockets Streaming**: Add a real-time WebSocket channel in FastAPI to stream live traffic events from Kafka directly to the dashboard.
8. **Add Anomaly & Incident Detection**: Implement an Isolation Forest model to automatically generate alerts for traffic jams, accidents, and sudden AQI spikes.
9. **Add MLflow MLOps Tracking**: Log model parameters, RMSE metrics, feature importances, and model binaries using MLflow.
10. **Implement 3D Spatial Map Visuals**: Upgrade Leaflet 2D markers to 3D Deck.gl extruded columns for impressive smart city data visualization.
