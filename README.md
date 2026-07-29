# 🌐 FlowSphere: Enterprise Intelligent Traffic Operations Platform

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)](https://github.com/Prath27/FlowSphere)
[![Databricks](https://img.shields.io/badge/Databricks-Unity%20Catalog-FF3621.svg)](https://databricks.com)
[![MLflow](https://img.shields.io/badge/MLflow-Tracking%20%26%20Registry-0194E2.svg)](https://mlflow.org)
[![Delta Lake](https://img.shields.io/badge/Delta%20Lake-ACID%20Tables-00ADEE.svg)](https://delta.io)
[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-v2.0.0-009688.svg)](https://fastapi.tiangolo.com/)
[![Apache Kafka](https://img.shields.io/badge/Kafka-Streaming-231F20.svg)](https://kafka.apache.org/)
[![PySpark](https://img.shields.io/badge/PySpark-v3.5.0-E25A1C.svg)](https://spark.apache.org/)
[![AWS S3](https://img.shields.io/badge/AWS-S3-569A31.svg)](https://aws.amazon.com/s3/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> **Real-Time Traffic Intelligence • Databricks Delta Lake • MLflow Tracking • Databricks Workflows DAG • Multi-Horizon ML Forecasting • Control Room UI**

---

## 🎯 Executive Summary & Business Problem

Urban traffic congestion presents a multi-billion-dollar challenge for modern smart cities, causing emergency response delays, increased carbon emissions, and severe economic inefficiencies.

**FlowSphere** is an enterprise-grade Intelligent Transportation System (ITS) platform designed for municipal traffic control rooms, emergency response centers, and transportation departments. It ingests live traffic and environmental sensor feeds, processes them through a **Databricks & PySpark Medallion Lakehouse** architecture (Bronze $\rightarrow$ Silver $\rightarrow$ Gold), predicts traffic speeds across multiple time horizons ($15\text{m}, 30\text{m}, 60\text{m}$) using explainable machine learning (TreeSHAP), manages incident SLA lifecycles, and serves real-time routing advisories to an enterprise control room UI.

---

## 🏛️ Overall System Architecture

```mermaid
graph TD
    A[Live APIs / TomTom & OpenWeather] -->|JSON Stream| B[FastAPI Data Gateway]
    B -->|Pydantic v2 & Data Quality Gate| C[Apache Kafka Producer]
    C -->|Topic: mumbai-traffic-events| D[Apache Kafka Stream Broker]
    D -->|Corrupted Items| E[Kafka Dead-Letter Queue]
    D -->|Valid Stream| F[Bronze Lakehouse / flowsphere.bronze]
    F -->|Deduplication & IQR Outliers| G[Silver Lakehouse / flowsphere.silver]
    G -->|Feature Engineering & KPIs| H[Gold Analytics / flowsphere.gold]
    H -->|Delta & Parquet Tables| I[AWS S3 Bucket & Unity Catalog]
    G -->|Shifted Target Training| J[MLflow Experiments & Model Registry]
    J -->|SHAP Attributions| K[FastAPI REST & WebSockets Server]
    K -->|WebSocket Live Stream| L[FlowSphere Control Room UI]
```

---

## 🔷 Databricks Lakehouse Integration

FlowSphere natively integrates with **Databricks** to provide an enterprise-ready Data & AI Lakehouse:

### Key Databricks Features
- **Unity Catalog Governance**: Centralized catalog governance under `flowsphere` with automated schema isolation (`flowsphere.bronze`, `flowsphere.silver`, `flowsphere.gold`).
- **Delta Lake Storage**: Dual-write support for ACID-transactional Delta tables with partition pruning on `city_name` and automated `OPTIMIZE` / `VACUUM` maintenance.
- **MLflow Experiment Tracking**: Automated logging of RF Speed and XGBoost AQI hyperparameter runs, metrics (RMSE, MAE, R²), and TreeSHAP explainability artifacts to Databricks MLflow.
- **Unity Catalog Model Registry**: Model registration with full signature validation:
  - `flowsphere.gold.mumbai_speed_rf`
  - `flowsphere.gold.mumbai_aqi_xgboost`
- **Databricks Workflows DAG**: Multi-task Serverless Compute DAG orchestrating the end-to-end Medallion pipeline:
  `[bronze_ingestion]` $\rightarrow$ `[silver_cleansing]` $\rightarrow$ `[gold_feature_mart]` $\rightarrow$ `[ml_training_mlflow]`

---

## 📊 Medallion Lakehouse ETL Pipeline

```text
Traffic APIs (TomTom & OpenWeather)
        │
        ▼
   EXTRACT (Pydantic v2 & IQR Validation)
        │
        ▼
   BRONZE LAKEHOUSE (flowsphere.bronze)
   Raw JSON ingestion buffer with timestamp & provenance metadata
        │
        ▼
   SILVER LAKEHOUSE (flowsphere.silver)
   Deduplication over (location, timestamp), IQR outlier filtering, speed ratio calculation
        │
        ▼
   GOLD LAKEHOUSE (flowsphere.gold)
   Rolling average aggregations, peak congestion indices, & ML feature vectors
        │
 ┌──────┼─────────────────────────┐
 ▼      ▼                         ▼
ML   FastAPI Web Control Room   MLflow & Unity Catalog Registry
        │                         │
        ▼                         ▼
      AWS S3 Bucket Sync    Databricks Workflow DAG
```

---

## 🛠️ Technology Stack Table

| Category | Component / Technology | Description |
|---|---|---|
| **Data Platform** | Databricks, Unity Catalog | Enterprise Data & AI Lakehouse governance (`flowsphere.*`) |
| **Data Format** | Delta Lake, Apache Parquet | ACID transactional storage with time-travel & partition optimization |
| **MLOps & Tracking** | MLflow, Unity Catalog Registry | Experiment tracking, model signature validation, & versioned model registry |
| **Workflow Orchestration** | Databricks Workflows | Serverless Compute multi-task DAG (`FlowSphere-ETL-Pipeline`) |
| **Data Processing** | PySpark 3.5.0, Pandas | Distributed Medallion Lakehouse ETL engine |
| **Event Streaming** | Apache Kafka | Real-time streaming broker with Dead-Letter Queue (DLQ) |
| **Backend API** | FastAPI, Uvicorn, AsyncIO | Enterprise REST & WebSockets API gateway |
| **Machine Learning** | Scikit-Learn, XGBoost, SHAP | Multi-horizon time-series regressors & TreeSHAP explainability |
| **Cloud Storage** | AWS S3 (`boto3`) | Production cloud data lake storage |
| **Database Subsystem** | SQLite 3 (`incidents_workflow.db`)| Persistent incident SLA lifecycle tracking |
| **Control Room UI** | Leaflet.js, CartoDB, HTML5/JS | Real-time Dark-First Operations Center UI (`http://localhost:8080`) |
| **DevOps & Testing** | Docker, Python `unittest` | Containerized deployment & unit/integration test suite |

---

## 📁 Repository Folder Structure

```text
FlowSphere/
├── api/                    # REST endpoints, WebSockets, & RBAC middleware
├── aws/                    # AWS S3 cloud data lake synchronization
├── config/                 # YAML location configurations & settings loader
├── data/                   # Bronze, Silver, Gold Lakehouse data & SQLite DB
├── databricks/             # Databricks integration (Catalog, Delta, MLflow, Workflows, Uploader)
│   ├── catalog_setup.py         # Unity Catalog & schema creation
│   ├── config.py                # Databricks credential & table settings
│   ├── delta_writer.py          # Delta Lake writer with OPTIMIZE & VACUUM
│   ├── mlflow_tracker.py        # MLflow experiment tracking & model registry
│   ├── notebook_uploader.py     # Workspace API notebook deployment utility
│   ├── run_mlflow.py            # Standalone MLflow runner with SDK resolution
│   └── workflow_definitions.py  # Serverless Databricks Workflow job definition
├── docs/                   # Full documentation suite & Databricks integration guide
│   └── DATABRICKS_INTEGRATION.md # Detailed Databricks setup & UI navigation guide
├── etl/                    # PySpark Medallion Lakehouse pipelines (Bronze, Silver, Gold)
├── kafka/                  # Apache Kafka producer & stream processor
├── ml/                     # Multi-horizon forecasting, SHAP, & drift monitor
├── models/                 # Serialized ML model artifacts & metadata
├── powerbi/                # Operations Center Dashboard UI (dashboard.html)
├── spark/                  # PySpark session manager configuration
├── tests/                  # Automated unit & integration test suite
├── utils/                  # Data quality, logger, & alert utilities
├── .env.example            # Environment variables template
├── Dockerfile              # Multi-stage production Dockerfile
├── docker-compose.yml      # Multi-container Docker configuration
└── requirements.txt        # Python package dependencies
```

---

## 🚀 Quick Start & Installation

### 1. Clone & Environment Setup

```bash
# Clone repository
git clone https://github.com/Prath27/FlowSphere.git
cd FlowSphere

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
```

---

### 2. Databricks Integration Commands

```bash
# Step 1: Create Unity Catalog & Schemas (flowsphere.bronze | silver | gold)
python databricks/catalog_setup.py

# Step 2: Deploy Notebooks to Databricks Workspace
python databricks/notebook_uploader.py

# Step 3: Create / Update the Databricks Workflow DAG
python databricks/workflow_definitions.py

# Step 4: Execute MLflow Tracked Model Training & Register Models in Unity Catalog
python databricks/run_mlflow.py
```

---

### 3. Launch Local Web Control Room UI & REST API

```bash
# Launch the FastAPI REST & WebSockets Server (serves UI at / or /ui)
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload

# Or launch standalone Web Control Room UI Server
python powerbi/test_dashboard_server.py
```

- 🖥️ **Web Control Room UI**: [http://localhost:8080/dashboard.html](http://localhost:8080/dashboard.html) or [http://localhost:8000/](http://localhost:8000/)
- 📖 **Interactive API Specs**: [http://localhost:8000/docs](http://localhost:8000/docs)
- 🔷 **Databricks Workflows**: [Databricks Jobs Page](https://dbc-a809e263-ae1f.cloud.databricks.com/jobs/129850721460060)

---

## 🐳 Docker Container Deployment

```bash
# Build and run containers
docker-compose up --build -d

# Inspect application logs
docker-compose logs -f app
```

---

## 🧪 Automated Testing Suite

Execute the unit and integration test suite:

```bash
python -m unittest discover -s tests -p "test_*.py"
```

---

## 📖 Documentation Suite (`docs/`)

- 🔷 [Databricks Integration & Setup Guide](docs/DATABRICKS_INTEGRATION.md)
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
