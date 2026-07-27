# 🧪 UrbanPulse: Enterprise Automated Testing Strategy

> **Test Framework**: Python `unittest` + FastAPI `TestClient`  
> **Target Coverage**: Core Data Pipeline, ML Models, Real-Time Stream Processor, Incidents Workflow, and REST APIs  

---

## 🔬 1. Test Architecture & Directory Structure

```text
tests/
  ├── test_data_pipeline.py         (Data Quality score, Schema validation, IQR outlier detection, Quarantine)
  ├── test_ml_pipeline.py           (Feature engineering, TimeSeriesSplit, RF & XGBoost regressors, SHAP)
  ├── test_realtime_intelligence.py (5m rolling window, Z-score anomaly engine, Alert lifecycle transitions)
  ├── test_dashboard_ui.py          (CSS design tokens, DOM element IDs, Leaflet & OSRM integration)
  ├── test_api_clients.py           (TomTom & OpenWeather API clients, error handling & synthetic fallbacks)
  └── test_enterprise_its.py        (Multi-horizon ML, Incident SLAs, Scenario Simulator, System status, DLQ)
```

---

## ⚡ 2. Executing Automated Tests

### Command
```powershell
py -3 -m unittest discover -s tests -p "test_*.py"
```

### Measured Execution Result
```text
Ran 19 tests in 0.484s
OK (All 19 Unit & Integration Tests PASSED)
```
