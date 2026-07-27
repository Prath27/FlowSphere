# 📁 FlowSphere: Codebase Structure & Directory Layout

```text
FlowSphere/
├── api/                    # FastAPI REST endpoints, WebSockets gateway, & middleware
│   ├── health.py           # Real-time system health monitor
│   ├── incidents.py        # SQLite incident manager & SLA analytics
│   ├── main.py             # Main FastAPI application server
│   ├── observability.py    # Operational metrics collector
│   ├── openweather_client.py
│   ├── schemas.py          # Pydantic v2 data validation schemas
│   ├── simulator.py        # What-If traffic scenario simulator
│   └── tomtom_client.py    # TomTom REST API integration client
├── aws/                    # Cloud storage synchronization
│   └── s3_uploader.py      # Boto3 AWS S3 bucket sync module
├── config/                 # Platform configuration & settings
│   ├── config.yaml         # YAML location coordinates & metadata
│   └── settings.py         # Pydantic BaseSettings & env loader
├── data/                   # Data storage partitions & DBs
│   ├── bronze/             # Raw ingestion JSON buffer
│   ├── silver/             # Cleaned Parquet partitions
│   ├── gold/               # Analytics aggregations Parquet
│   ├── quarantine/         # Data Quality dead-letter files
│   └── incidents_workflow.db # SQLite persistent incident DB
├── docs/                   # Comprehensive documentation suite
├── etl/                    # PySpark Medallion Lakehouse pipelines
│   ├── bronze.py           # Raw data ingestion step
│   ├── silver.py           # Cleaning & deduplication step
│   └── gold.py             # Feature aggregation & KPIs step
├── kafka/                  # Apache Kafka streaming subsystem
│   ├── city_producer.py    # Kafka event producer & fallback
│   └── stream_processor.py # Rolling window & DLQ router
├── ml/                     # Machine Learning & AI forecasting
│   ├── drift_monitor.py    # Feature drift detector & KS-test
│   ├── multi_horizon_predict.py # 15m, 30m, 60m forecasting engine
│   └── train_models.py     # Supervised RF & XGBoost trainer
├── models/                 # Serialized ML model artifacts (.joblib)
├── powerbi/                # Operations Center Dashboard
│   └── dashboard.html      # Enterprise Leaflet dark control room UI
├── tests/                  # Automated test suite (23 tests)
│   └── test_enterprise_its.py
├── utils/                  # Core system utilities
│   ├── data_quality.py     # IQR outlier detector & DQ gate
│   ├── logger.py           # Structured logging module
│   ├── rbac.py             # Role-Based Access Control validator
│   ├── realtime_alerts.py  # Anomaly alert detector
│   └── run_full_pipeline.py# Master pipeline orchestrator script
├── .dockerignore
├── .env.example
├── .gitignore
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── Dockerfile
├── docker-compose.yml
├── LICENSE
├── README.md
├── requirements.txt
├── SECURITY.md
└── SUPPORT.md
```
