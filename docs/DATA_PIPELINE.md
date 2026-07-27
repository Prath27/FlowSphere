# 📊 FlowSphere: Data Pipeline & Medallion Lakehouse Specification

> **Big Data Subsystem**: PySpark 3.5.0 Medallion Architecture (Bronze $\rightarrow$ Silver $\rightarrow$ Gold)

---

## 🏛️ Medallion Architecture & ETL Flow Diagram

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

---

## 📥 1. EXTRACT STAGE

- **Data Sources**:
  - **TomTom Traffic Flow API**: Current speed (km/h), free-flow speed, travel time (sec), and congestion index across 15 Mumbai junction corridors.
  - **OpenWeatherMap API**: Temperature (°C), humidity (%), weather condition, AQI index (1-5 scale), PM2.5, and PM10 metrics.
- **Data Validation & Quality Gate**:
  - Pydantic v2 schemas (`api/schemas.py`) enforce physical boundary constraints ($0 \le \text{speed} \le 120$ km/h, $-90 \le \text{lat} \le 90$).
  - Invalid or corrupted payloads are quarantined into `data/quarantine/` and routed to the Kafka Dead-Letter Queue (DLQ).

---

## 🔄 2. TRANSFORM STAGE (Medallion Architecture)

### 🥉 Bronze Layer (`etl/bronze.py`)
- Ingests raw JSON payload streams into append-only Parquet partitions (`data/bronze/`).
- Enforces metadata provenance tagging (`ingestion_timestamp_utc`, `source_system`).

### 🥈 Silver Layer (`etl/silver.py`)
- Deduplicates data over composite keys `(location_name, timestamp)`.
- Filters IQR outliers and fills missing environmental values.
- Standardizes speed metrics and derives relative speed ratio: $\text{speed\_ratio} = \frac{\text{current\_speed}}{\text{free\_flow\_speed}}$.

### 🥇 Gold Layer (`etl/gold.py`)
- Aggregates 15-minute rolling averages and hourly peak congestion patterns.
- Generates ML training matrices and serializes analytical Parquet tables.

---

## 📤 3. LOAD STAGE

- **AWS S3 Cloud Lakehouse**: Processed Parquet tables are uploaded via Boto3 to S3 bucket `smartcity-traffic-analytics-akiavpve`.
- **FastAPI REST & WebSockets**: Gold metrics served to real-time control room applications.
- **Machine Learning Engine**: Multi-horizon regressors trained on Silver/Gold feature vectors.
