# 🏛️ FlowSphere: System Architecture Specification

---

## 🏗️ 7-Tier Architecture Diagram

```mermaid
graph TD
    A[Live APIs / TomTom & OpenWeather] -->|JSON Payload| B[FastAPI Data Gateway]
    B -->|Schema Validation & DQ Check| C[Apache Kafka Producer]
    C -->|Topic: mumbai-traffic-events| D[Apache Kafka Broker]
    D -->|Corrupted Events| E[Kafka Dead-Letter Queue]
    D -->|Valid Stream| F[PySpark Bronze Ingestion]
    F -->|Deduplication & Cleaning| G[PySpark Silver Lakehouse]
    G -->|Feature Engineering & Aggregations| H[PySpark Gold Analytics]
    H -->|Parquet Tables| I[AWS S3 Bucket Sync]
    G -->|Training Sets| J[Multi-Horizon ML Models / RF & XGBoost]
    J -->|SHAP Attributions| K[FastAPI REST & WebSockets Server]
    K -->|WebSocket Live Stream| L[FlowSphere Control Room UI]
```

---

## 🔧 Component Specifications

1. **Ingestion & Data Quality Gateway**: Pydantic v2 schemas (`api/schemas.py`) and IQR outlier detection (`utils/data_quality.py`).
2. **Streaming Subsystem**: Kafka producer with zero-downtime local JSON buffer fallback (`kafka/city_producer.py`) and stream processor (`kafka/stream_processor.py`).
3. **Lakehouse ETL Engine**: PySpark 3.5.0 Medallion pipelines (`etl/bronze.py`, `silver.py`, `gold.py`).
4. **Machine Learning Layer**: Shifted target $y_{t+30\text{m}}$ models (`ml/train_models.py`, `ml/multi_horizon_predict.py`).
5. **REST API & WebSockets Gateway**: FastAPI ASGI server with Uvicorn (`api/main.py`).
