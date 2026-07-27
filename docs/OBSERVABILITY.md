# 📡 UrbanPulse: Enterprise Observability & System Monitoring Specification

> **Observability Standard**: Structured JSON Logging + Health Microservices + Request Tracing  
> **Metrics Framework**: Prometheus / OpenTelemetry Specification Ready  
> **Log Format**: `[TIMESTAMP] [SEVERITY] [MODULE:LINE] - MESSAGE`  

---

## 🪵 1. Structured Logging Standard

All modules output structured logs via standard Python `logging` with consistent trace formats:

```text
[2026-07-27 17:59:16] [INFO] [ConfigSettings:25] - Loaded environment variables from: C:\Users\handa_u3yc7xd\Desktop\Traffic\.env
[2026-07-27 17:59:16] [WARNING] [DataQuality:107] - Payload quarantined to: data/quarantine/quarantine_Bandra_20260727.json
[2026-07-27 17:59:16] [INFO] [IncidentOperations:178] - [OPERATOR ACTION] Incident INC_20260727_BANDRA_01 -> ASSIGNED by Operator_Admin
[2026-07-27 17:59:16] [WARNING] [RealTimeAlerts:61] - [ALERT EMITTED] Bandra - SUDDEN_SPEED_REDUCTION (CRITICAL): High congestion detected.
```

---

## 📊 2. Key Operational Metrics & Health Endpoints

| Metric Name | Type | Target Threshold | Source Component | Health Endpoint |
|---|---|---|---|---|
| **Data Quality Score** | Gauge | $\ge 95.0\%$ | `utils/data_quality.py` | `GET /api/v1/health` |
| **Kafka Stream Ingestion Latency** | Gauge | $< 500$ ms | `kafka/stream_processor.py` | `GET /api/v1/health` |
| **FastAPI REST Endpoint Latency** | Histogram | $< 50$ ms (p95) | `api/main.py` | `GET /api/v1/health` |
| **ML Speed Prediction RMSE** | Metric | $\le 3.5$ km/h | `ml/evaluator.py` | `GET /api/v1/health` |
| **Incident Resolution Duration** | Summary | $< 25$ mins | `api/incidents.py` | `GET /api/v1/incidents` |
| **Quarantine Count** | Counter | $0$ (Normal) | `utils/data_quality.py` | `GET /api/v1/health` |

---

## 🚨 3. System Alerts & Incident Escalation Rules

1. **CRITICAL Alert**: Emitted when Data Quality drops below $60\%$ or corridor speed decreases by $\ge 50\%$ within 5 minutes.
2. **WARNING Alert**: Emitted when speed ratio is between $0.35$ and $0.54$ or AQI exceeds level 4 (Unhealthy).
3. **INFO Alert**: Emitted for normal stream ingestion, daily model retraining, and operator acknowledgment.
