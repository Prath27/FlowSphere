# 📜 FlowSphere Changelog

All notable changes to the **FlowSphere Platform** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [2.0.0] - 2026-07-27

### Added
- **Multi-Horizon ML Forecasting**: Supervised Random Forest ($R^2 = 0.8946$) & XGBoost regressors predicting traffic speeds at $t+15\text{m}$, $t+30\text{m}$, and $t+60\text{m}$.
- **SHAP Model Explainability**: Integrated TreeSHAP feature attributions in `/api/v1/predict/journey`.
- **Real Production Observability**: Endpoint `/api/v1/observability/metrics` returning API request counts, latencies, WebSocket counts, and Kafka DLQ routing counts.
- **ML Feature Drift Monitoring**: Endpoint `/api/v1/ml/drift` computing Kolmogorov-Smirnov drift scores against baseline distributions.
- **Role-Based Access Control (RBAC)**: Authorization matrix enforcing `ADMIN`, `TRAFFIC_OPERATOR`, `ANALYST`, and `VIEWER` roles.
- **Incident SLA Analytics**: Endpoint `/api/v1/incidents/analytics` providing Mean Time to Acknowledge (MTTA), Mean Time to Resolve (MTTR), and SLA compliance %.
- **What-If Scenario Simulator**: Visual polyline road closure overlays on Leaflet dark map with `SIMULATION — NOT LIVE DATA` watermark.
- **PySpark Medallion Lakehouse**: Automated Bronze $\rightarrow$ Silver $\rightarrow$ Gold parquet transformation pipelines with S3 cloud upload.

### Fixed
- Enforced zero data leakage by shifting target speed $y_{t+30\text{m}}$ per corridor group.
- Consolidated control room UI CSS tokens and prevented style leakage in `powerbi/dashboard.html`.

---

## [1.0.0] - 2026-06-15

### Added
- Initial release of urban traffic monitoring MVP with FastAPI REST API, TomTom API ingestion, and basic Leaflet map visualization.
