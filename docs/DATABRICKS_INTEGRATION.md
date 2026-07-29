# 🔷 Databricks Integration Guide

## Overview

FlowSphere is integrated with Databricks to provide:
- **Delta Lake** — ACID-transactional Medallion tables (Bronze → Silver → Gold)
- **Unity Catalog** — centralized governance for all `flowsphere.*` tables
- **MLflow** — experiment tracking and Model Registry for RF & XGBoost models
- **Databricks Workflows** — orchestrated 4-task ETL + ML pipeline DAG

---

## Where to Find FlowSphere in Databricks UI

| Databricks UI Location | What You'll See |
|---|---|
| **Catalog** → `flowsphere` | `bronze`, `silver`, `gold` schemas with Delta tables |
| **Catalog** → `flowsphere.bronze` | `traffic`, `weather` raw Delta tables |
| **Catalog** → `flowsphere.silver` | `traffic`, `weather` cleansed Delta tables |
| **Catalog** → `flowsphere.gold` | `feature_mart`, `analytics` Delta tables |
| **Experiments** → `/FlowSphere/SpeedModel` | All RF Speed model training runs |
| **Experiments** → `/FlowSphere/AQIModel` | All XGBoost AQI training runs |
| **Models** → `flowsphere_mumbai_speed_rf` | Versioned Speed model registry |
| **Models** → `flowsphere_mumbai_aqi_xgboost` | Versioned AQI model registry |
| **Workflows** → `FlowSphere-ETL-Pipeline` | 4-task DAG with run history |

---

## Step-by-Step Setup

### Step 1 — Install New Dependencies

```bash
pip install mlflow>=2.14.0 databricks-sdk>=0.20.0 delta-spark>=3.2.0
```

Or install everything at once:

```bash
pip install -r requirements.txt
```

---

### Step 2 — Verify Your `.env` Configuration

Your `.env` already has:
```
DATABRICKS_HOST=https://dbc-a809e263-ae1f.cloud.databricks.com
DATABRICKS_TOKEN=dapi_your_personal_access_token_here
DATABRICKS_CATALOG=flowsphere
DATABRICKS_MLFLOW_EXPERIMENT=/FlowSphere
```

**Optional**: If you have an existing cluster, add its ID:
```
DATABRICKS_CLUSTER_ID=<your-cluster-id>
```
> To find your cluster ID: Databricks → **Compute** → click your cluster → copy the ID from the URL (`/compute/clusters/<ID>`)

---

### Step 3 — Create Catalog & Schemas (Run Once)

```bash
python databricks/catalog_setup.py
```

**What this does:**
- Creates `flowsphere` catalog in Unity Catalog
- Creates `flowsphere.bronze`, `flowsphere.silver`, `flowsphere.gold` schemas

**Where to see it:**
→ Databricks UI → **Catalog** (left sidebar) → expand `flowsphere`

---

### Step 4 — Run the ETL Pipeline

Your existing pipeline commands work exactly the same — now they **automatically dual-write** to both local Parquet AND Databricks Delta tables:

```bash
# Bronze ingestion (writes to flowsphere.bronze.traffic + flowsphere.bronze.weather)
python etl/bronze.py

# Silver cleansing (writes to flowsphere.silver.traffic + flowsphere.silver.weather)
python etl/silver.py

# Gold feature mart + analytics (writes to flowsphere.gold.feature_mart + flowsphere.gold.analytics)
python etl/gold.py
```

**Where to see the tables:**
→ Databricks UI → **Catalog** → `flowsphere` → `bronze/silver/gold` → click any table → **Data Preview**

---

### Step 5 — Run MLflow-Tracked Model Training

```bash
python databricks/mlflow_tracker.py
```

**What gets logged to Databricks:**

| Item | Where in Databricks UI |
|---|---|
| Speed model run (RMSE, R2, parameters) | Experiments → `/FlowSphere/SpeedModel` |
| AQI model run (RMSE, R2, parameters) | Experiments → `/FlowSphere/AQIModel` |
| SHAP feature importance JSON | Each run → Artifacts tab |
| Registered Speed model | Models → `flowsphere_mumbai_speed_rf` |
| Registered AQI model | Models → `flowsphere_mumbai_aqi_xgboost` |

**Where to see it:**
→ Databricks UI → **Experiments** (left sidebar) → `/FlowSphere`

---

### Step 6 — Create the Databricks Workflow

```bash
python databricks/workflow_definitions.py
```

This creates the **FlowSphere-ETL-Pipeline** job with this DAG:

```
[bronze_ingestion]
       ↓
[silver_cleansing]
       ↓
[gold_feature_mart]
       ↓
[ml_training_mlflow]
```

**Where to see it:**
→ Databricks UI → **Workflows** (left sidebar) → `FlowSphere-ETL-Pipeline`

You can then:
- Click **Run Now** to trigger manually
- Set a **Schedule** (e.g., every 15 minutes) from the Schedules tab
- View the **DAG visualization** and per-task logs

---

## Query Delta Tables in Databricks Notebooks

Open a new Databricks Notebook and run:

```python
# Preview Gold Analytics table
df = spark.read.table("flowsphere.gold.analytics")
df.show(20)
```

```sql
-- SQL cell in Databricks Notebook
SELECT city_name, hour, avg_current_speed, avg_congestion_ratio
FROM flowsphere.gold.analytics
ORDER BY avg_congestion_ratio DESC
LIMIT 20
```

```python
# Time travel — see yesterday's Gold data
df_yesterday = spark.read.format("delta").option("timestampAsOf", "2024-01-01").table("flowsphere.gold.analytics")
```

---

## Architecture After Integration

```
Traffic APIs (TomTom & OpenWeather)
        │
        ▼
   FastAPI Data Gateway
        │
        ▼
  Apache Kafka Producer
        │
        ▼
┌───────────────────────────────────────────────────────────┐
│  DATABRICKS WORKSPACE                                       │
│                                                             │
│  flowsphere.bronze.traffic  ←── Bronze Pipeline            │
│  flowsphere.bronze.weather                                  │
│          ↓                                                  │
│  flowsphere.silver.traffic  ←── Silver Pipeline            │
│  flowsphere.silver.weather                                  │
│          ↓                                                  │
│  flowsphere.gold.feature_mart ←── Gold Pipeline            │
│  flowsphere.gold.analytics                                  │
│          ↓                                                  │
│  MLflow Experiments (/FlowSphere/SpeedModel)               │
│  MLflow Experiments (/FlowSphere/AQIModel)                 │
│  Model Registry (flowsphere_mumbai_speed_rf)               │
│  Model Registry (flowsphere_mumbai_aqi_xgboost)            │
│          ↓                                                  │
│  Databricks Workflow: FlowSphere-ETL-Pipeline              │
│    [Bronze] → [Silver] → [Gold] → [ML Training]            │
└───────────────────────────────────────────────────────────┘
        │
        ▼
  FastAPI REST & WebSockets → FlowSphere Control Room UI
```

---

## Module Reference

| File | Purpose |
|---|---|
| `databricks/config.py` | Loads credentials from `.env`, defines table names |
| `databricks/catalog_setup.py` | One-time: creates catalog + schemas |
| `databricks/delta_writer.py` | Writes DataFrames to Delta tables |
| `databricks/mlflow_tracker.py` | MLflow experiment tracking + model registry |
| `databricks/workflow_definitions.py` | Creates/updates Databricks Workflow job |

---

## Troubleshooting

**"Databricks credentials are not configured"**
→ Make sure `DATABRICKS_HOST` and `DATABRICKS_TOKEN` are in your `.env` file.

**"No SQL Warehouse found" during catalog setup**
→ Go to Databricks UI → **SQL** → **SQL Warehouses** → Create a Serverless Warehouse.

**MLflow experiment not appearing**
→ Wait 30 seconds and refresh. MLflow UI can have a brief propagation delay.

**Delta write skipped with a warning**
→ Local Parquet write still succeeded. Check logs for the exact Databricks error.
