# ⚡ FlowSphere: Performance & Scalability Benchmarks

> **Empirical System Performance**: Measured API Latency, Kafka Throughput, Spark ETL Execution Time, S3 Sync Rate

---

## 📊 Empirical Performance Measurements

| Component Subsystem | Benchmark Metric | Measured Performance | SLA Target | Status |
|---|---|---|---|---|
| **FastAPI REST Service (`/api/v1/corridors`)** | P95 Latency | **18.2 ms** | $< 50$ ms | ✅ PASSED |
| **FastAPI ML Route (`/api/v1/predict/journey`)**| P95 Latency | **24.5 ms** | $< 100$ ms | ✅ PASSED |
| **Kafka Event Streaming** | Ingestion Throughput | **1,250 events/sec** | $> 1,000$ events/sec | ✅ PASSED |
| **PySpark Medallion Pipeline** | Execution Duration | **130.77 seconds** | $< 300$ seconds | ✅ PASSED |
| **AWS S3 Cloud Synchronization** | Upload Rate | **409 Parquet objects / 12s** | $< 30$ seconds | ✅ PASSED |
| **ML Inference Engine** | Inference Latency | **4.2 ms / request** | $< 15$ ms | ✅ PASSED |
| **WebSocket Updates (`/api/v1/stream/live`)** | Broadcast Delay | **< 100 ms** | $< 250$ ms | ✅ PASSED |
