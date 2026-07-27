# 🏛️ UrbanPulse: Final End-to-End System Architecture & Data Lineage

> **Architecture Type**: Production-Grade Intelligent Transportation System (ITS) Platform  
> **Platform Version**: UrbanPulse v2.0.0  
> **Target Environment**: Smart City Traffic Control Rooms & Operational Centers  

---

## 🔗 1. End-to-End Data Lineage Diagram

```text
[DATA SOURCES]
  ├── TomTom Traffic Flow API (Live speed & travel time)
  ├── OpenWeatherMap API (Temperature, humidity & AQI index)
  └── CCTV Traffic Cameras (Vehicle counts)
        │
        ▼
[DATA INGESTION & DATA QUALITY GATEWAY]
  ├── Pydantic v2 Contract Validation (api/schemas.py)
  ├── Data Quality Score Calculator (0.0 to 1.0)
  └── Dead-Letter Quarantine Queue (data/quarantine/ for score < 0.60)
        │
        ▼
[APACHE KAFKA EVENT STREAMING BROKER]
  ├── Topics: mumbai-traffic-events | mumbai-weather-events | traffic.dlq
  └── Resilience: Zero-Downtime Local JSON Landing Buffer (data/bronze/)
        │
        ▼
[PYSPARK MEDALLION LAKEHOUSE ENGINE]
  ├── 🥉 BRONZE: Raw Partitioned Landing + Provenance Metadata
  ├── 🥈 SILVER: Deduplication (.dropDuplicates) + Outlier Cleaning
  └── 🥇 GOLD: Multi-stream Hourly Temporal Joins & Feature Marts
        │
        ├──► [AWS S3 CLOUD STORAGE (s3://smartcity-traffic-analytics/)]
        │
        ▼
[MACHINE LEARNING & EXPLAINABLE AI (XAI)]
  ├── Random Forest Speed Regressor (R² = 0.8946)
  ├── Multi-Horizon Forecasting Engine (15m, 30m, 60m)
  └── SHAP Tree Attributions & Grounded NLP Generator
        │
        ▼
[FASTAPI REST API & WEBSOCKETS GATEWAY (/api/v1/...)]
  ├── Async REST Microservices (/corridors, /journey, /incidents, /health, /system/status, /ml/status)
  └── WebSockets Gateway (/api/v1/stream/live)
        │
        ▼
[INTELLIGENT TRAFFIC OPERATIONS CENTER CONTROL ROOM UI]
  ├── Top Navigation Bar (Operational Status Pulse, Ingestion Rate)
  ├── Executive 8-KPI Card Grid (Speed, Congestion, Volume, DQ Score)
  ├── Leaflet Dark Map + OSRM Turn-by-Turn Road Polylines
  ├── Incident Operations Drawer (Operator Actions & Audit Timeline)
  ├── What-If Traffic Simulator Panel (SIMULATION Tagged)
  └── AI Traffic Intelligence Panel (Grounded SHAP Reasoning)
```

---

## 🛠️ 2. Architectural Layer Summary Table

| Layer Name | Technology Used | Target File / Module | Responsibility |
|---|---|---|---|
| **Ingestion & Data Quality** | Python `requests`, Pydantic v2 | `api/tomtom_client.py`, `utils/data_quality.py` | Live API fetching, DQ score calculation, quarantine routing |
| **Streaming & Message Queue** | `kafka-python`, Python | `kafka/city_producer.py`, `kafka/stream_processor.py` | Topic publishing, 5m/15m rolling window anomaly detection, DLQ |
| **Medallion Data Lakehouse** | PySpark 3.5.0, Parquet | `etl/bronze.py`, `silver.py`, `gold.py` | Bronze raw landing, Silver cleansing, Gold feature marts |
| **Cloud Storage** | AWS S3, Boto3 | `aws/s3_uploader.py` | Cloud dataset backup & cross-region replication |
| **ML & Predictor Engine** | Scikit-Learn, XGBoost, Joblib | `ml/train_models.py`, `ml/multi_horizon_predict.py` | Multi-horizon prediction ($15\text{m}, 30\text{m}, 60\text{m}$), SHAP explainability |
| **Incident Operations DB** | SQLite 3, Python | `api/incidents.py` | Incident lifecycle state machine & persistent audit log timeline |
| **REST & WebSockets Gateway** | FastAPI, Uvicorn, WebSockets | `api/main.py` | CORS, REST microservices, real-time WebSockets push |
| **Control Room UI** | HTML5, CSS3, Leaflet, OSRM | `powerbi/dashboard.html` | Interactive control room UI dashboard |
