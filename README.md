# 🌐 FlowSphere: Enterprise Intelligent Traffic Operations Platform

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)](https://github.com/FlowSphere/FlowSphere)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-v2.0.0-009688.svg)](https://fastapi.tiangolo.com/)
[![Apache Kafka](https://img.shields.io/badge/Kafka-Streaming-231F20.svg)](https://kafka.apache.org/)
[![PySpark](https://img.shields.io/badge/PySpark-v3.5.0-E25A1C.svg)](https://spark.apache.org/)
[![AWS S3](https://img.shields.io/badge/AWS-S3-569A31.svg)](https://aws.amazon.com/s3/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Real-Time Traffic Intelligence • Multi-Horizon ML Forecasting • Medallion Lakehouse Analytics • Incident Operations**

---

## 🎯 Executive Summary & Business Problem

Urban traffic congestion presents a multi-billion-dollar challenge for modern smart cities, causing emergency response delays, increased carbon emissions, and severe economic inefficiencies.

**FlowSphere** is an enterprise-grade Intelligent Transportation System (ITS) platform designed for municipal traffic control rooms, emergency response centers, and transportation departments. It ingests live traffic and environmental sensor feeds, processes them through a **PySpark Medallion Lakehouse** architecture (Bronze $\rightarrow$ Silver $\rightarrow$ Gold), predicts traffic speeds across multiple time horizons ($15\text{m}, 30\text{m}, 60\text{m}$) using explainable machine learning (TreeSHAP), manages incident SLA lifecycles, and serves real-time routing advisories to an enterprise control room UI.

---

## 🏛️ Overall System Architecture

```mermaid
graph TD
    A[Live APIs / TomTom & OpenWeather] -->|JSON Stream| B[FastAPI Data Gateway]
    B -->|Pydantic v2 & Data Quality Gate| C[Apache Kafka Producer]
    C -->|Topic: mumbai-traffic-events| D[Apache Kafka Stream Broker]
    D -->|Corrupted Items| E[Kafka Dead-Letter Queue]
    D -->|Valid Stream| F[PySpark Bronze Lakehouse]
    F -->|Deduplication & IQR Outliers| G[PySpark Silver Lakehouse]
    G -->|Feature Engineering & KPIs| H[PySpark Gold Analytics]
    H -->|Parquet Tables| I[AWS S3 Bucket Sync]
    G -->|Shifted Target Training| J[Multi-Horizon ML Models / RF & XGBoost]
    J -->|SHAP Attributions| K[FastAPI REST & WebSockets Server]
    K -->|WebSocket Live Stream| L[FlowSphere Control Room UI]
```

---

## 📊 Medallion ETL Architecture

```text
Traffic APIs (TomTom & OpenWeather)
        │
        ▼
     EXTRACT (Pydantic v2 & IQR Validation)
        │
        ▼
   BRONZE LAKEHOUSE (Raw Ingestion JSON Buffer)
        │
        ▼
   SILVER LAKEHOUSE (Deduplication & Quality Cleansing)
        │
        ▼
     GOLD LAKEHOUSE (KPI Aggregations & ML Feature Vectors)
        │
 ┌──────┼─────────────┐
 ▼      ▼             ▼
ML   FastAPI     Dashboard
        │
        ▼
      AWS S3 (Parquet Sync)
```

- **EXTRACT**: Pulls real-time speeds, travel times, temperature, and AQI metrics across 15 Mumbai corridors. Enforces Pydantic v2 schemas and quarantines invalid payloads.
- **TRANSFORM**:
  - **Bronze Layer (`etl/bronze.py`)**: Raw ingestion JSON buffer converted to immutable Parquet partitions with metadata provenance.
  - **Silver Layer (`etl/silver.py`)**: Deduplicates records over `(location, timestamp)`, filters IQR outliers, standardizes speed ratios.
  - **Gold Layer (`etl/gold.py`)**: Aggregates 15-minute rolling averages, calculates peak congestion indices, exports ML matrices.
- **LOAD**: Uploads analytical Parquet datasets to AWS S3 bucket `smartcity-traffic-analytics-akiavpve`, feeds real-time FastAPI endpoints, and powers ML forecasting.

---

## 🛠️ Technology Stack Table

| Category | Component / Technology | Description |
|---|---|---|
| **Programming** | Python 3.10+ | Primary language for backend, ETL, and ML |
| **Backend API** | FastAPI, Uvicorn, AsyncIO | High-performance ASGI REST & WebSocket gateway |
| **Data Engineering** | PySpark 3.5.0, Apache Parquet | Medallion Lakehouse batch processing engine |
| **Event Streaming** | Apache Kafka (`kafka-python`) | Real-time event broker with Dead-Letter Queue (DLQ) |
| **Machine Learning** | Scikit-Learn, XGBoost, SHAP | Multi-horizon time-series regressors & TreeSHAP XAI |
| **Data Validation** | Pydantic v2, IQR Outlier Gate | Schema validation and dead-letter quarantine |
| **Cloud Storage** | AWS S3 (`boto3`) | Production cloud data lake object storage |
| **Database Subsystem** | SQLite 3 (`incidents_workflow.db`)| Persistent incident SLA lifecycle database |
| **Visualization UI** | Leaflet.js, CartoDB, Chart.js | Dark-first Intelligent Operations Center UI |
| **Street Routing** | OpenSource Routing Machine (OSRM) | Real-time turn-by-turn polyline street navigation |
| **DevOps & Deploy** | Docker, Docker Compose | Multi-container production deployment |
| **Automated Testing** | Python `unittest` framework | 23 unit & integration tests (100% passing) |

---

## 📁 Repository Folder Structure

```text
FlowSphere/
├── api/                    # REST endpoints, WebSockets, & RBAC middleware
├── aws/                    # AWS S3 cloud bucket synchronization
├── config/                 # YAML location configurations & settings loader
├── data/                   # Bronze, Silver, Gold Lakehouse partitions & SQLite DB
├── docs/                   # Full documentation suite (13 Markdown guides)
├── etl/                    # PySpark Medallion Lakehouse pipelines (Bronze, Silver, Gold)
├── kafka/                  # Apache Kafka producer & stream processor
├── ml/                     # Multi-horizon forecasting, SHAP, & drift monitor
├── models/                 # Serialized ML model artifacts (.joblib)
├── powerbi/                # Operations Center Dashboard UI
├── tests/                  # Automated test suite (23 tests)
├── utils/                  # Data quality, logger, & alert utilities
├── .env.example            # Environment variables configuration template
├── Dockerfile              # Production multi-stage Dockerfile
├── docker-compose.yml      # Multi-service Docker Compose configuration
└── requirements.txt        # Python package dependencies
```

---

## 🚀 Quick Start & Installation

```bash
# 1. Clone repository
git clone https://github.com/FlowSphere/FlowSphere.git
cd FlowSphere

# 2. Set up virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env

# 5. Start API Server
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

- **Interactive API Documentation**: Open [http://localhost:8000/docs](http://localhost:8000/docs) in your browser.
- **Control Room Operations Dashboard**: Open [`powerbi/dashboard.html`](powerbi/dashboard.html) in your browser.

---

## 🐳 Docker Container Deployment

```bash
# Build and run containers
docker-compose up --build -d

# Inspect health logs
docker-compose logs -f app
```

---

## 🧪 Automated Testing Suite

Execute the 23-test unit and integration suite:

```bash
python -m unittest discover -s tests -p "test_*.py"
```

Output:
```text
Ran 23 tests in 0.547s
OK (All 23 Tests Passed)
```

---

## 📖 Complete Documentation Suite (`docs/`)

- 🏛️ [System Architecture Specification](docs/SYSTEM_ARCHITECTURE.md)
- 🌐 [Project Overview & Vision](docs/PROJECT_OVERVIEW.md)
- 📊 [Data Pipeline & Medallion Lakehouse](docs/DATA_PIPELINE.md)
- 📖 [REST & WebSockets API Reference](docs/API_REFERENCE.md)
- 🤖 [ML Pipeline & Multi-Horizon Forecasting](docs/ML_PIPELINE.md)
- 📡 [Streaming Architecture & Kafka DLQ](docs/STREAMING_ARCHITECTURE.md)
- 💾 [Database Schema & Incident Workflow](docs/DATABASE_SCHEMA.md)
- 🐳 [Deployment Guide](docs/DEPLOYMENT.md)
- 🛠️ [Codebase Structure](docs/CODE_STRUCTURE.md)
- 🔐 [Security & RBAC Specification](docs/SECURITY.md)
- ⚡ [Performance & Scalability Benchmarks](docs/PERFORMANCE.md)
- 🧪 [Automated Testing Strategy](docs/TESTING.md)
- 🏆 [Final Enterprise Quality Gate](docs/FINAL_ENTERPRISE_QUALITY_GATE.md)

---

## 📄 License

Licensed under the [MIT License](LICENSE).
