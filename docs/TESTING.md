# 🧪 FlowSphere: Enterprise Automated Testing Strategy

> **Automated Test Framework**: Python `unittest` Standard Framework  
> **Total Test Suite**: 23 Automated Unit & Integration Tests  
> **Execution Duration**: 0.547 seconds  

---

## 🎯 Test Suite Structure

The test suite is located in [`tests/test_enterprise_its.py`](../tests/test_enterprise_its.py) and covers 6 key testing categories:

```text
[FASTAPI REST & WEBSOCKETS ENDPOINTS] ──► 200 OK Status & Schema Integrity
[PYSPARK MEDALLION LAKEHOUSE ETL]      ──► Bronze/Silver/Gold Transformations
[KAFKA STREAMING & DLQ ROUTING]       ──► Invalid Payload Quarantine
[ML FORECASTING & FEATURE DRIFT]       ──► KS Drift & Multi-Horizon Inference
[INCIDENT SLA STATE MACHINE & MTTA/MTTR] ──► Audit Timeline & Escalation
[DATA QUALITY GATEWAY & IQR OUTLIERS] ──► Quarantined File Exports
```

---

## 🛠️ Running the Test Suite

```bash
# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Run all 23 unit & integration tests
python -m unittest discover -s tests -p "test_*.py"
```
