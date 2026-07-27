# 📖 FlowSphere: REST & WebSockets API Reference Guide

> **Base URL**: `http://localhost:8000/api/v1`  
> **Interactive Docs**: `http://localhost:8000/docs`  

---

## 🚦 Endpoints Summary Matrix

| Endpoint URI | HTTP Method | RBAC Authorization | Description |
|---|---|---|---|
| `/` | `GET` | All Roles | Basic system status and platform health |
| `/api/v1/corridors` | `GET` | All Roles | Live speed, travel time, AQI for 15 corridors |
| `/api/v1/corridors/{name}` | `GET` | All Roles | Single corridor metrics + 30m ML prediction |
| `/api/v1/predict/journey` | `POST` | All Roles | Origin-destination route ETA & SHAP advisory |
| `/api/v1/predict/multi-horizon/{c}`| `GET` | All Roles | Multi-horizon speed forecasts ($15\text{m}, 30\text{m}, 60\text{m}$) |
| `/api/v1/incidents` | `GET` | All Roles | Active corridor incident alerts & SLA status |
| `/api/v1/incidents/analytics` | `GET` | All Roles | MTTA, MTTR, SLA compliance %, escalation rates |
| `/api/v1/incidents/{id}/action` | `POST` | `TRAFFIC_OPERATOR`, `ADMIN` | Update incident status (`ACKNOWLEDGE`, `RESOLVE`) |
| `/api/v1/simulate/scenario` | `POST` | `TRAFFIC_OPERATOR`, `ANALYST`, `ADMIN` | Run What-If road closure scenario simulation |
| `/api/v1/health` | `GET` | All Roles | Health check across API, Kafka, Spark, ML, S3, DB |
| `/api/v1/system/status` | `GET` | All Roles | Unified operational status (`OPERATIONAL`, `DEGRADED`) |
| `/api/v1/ml/status` | `GET` | All Roles | Model version, R2 score, RMSE, validation metrics |
| `/api/v1/ml/drift` | `GET` | All Roles | Feature drift scores & retraining recommendation |
| `/api/v1/observability/metrics`| `GET` | All Roles | Request counts, error rates, latencies, DLQ counts |
| `/api/v1/stream/live` | `WS` | All Roles | Real-time WebSocket corridor metrics stream |
