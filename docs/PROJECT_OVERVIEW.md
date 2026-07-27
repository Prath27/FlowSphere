# 🌐 FlowSphere: Project Overview & Vision

> **Enterprise Intelligent Traffic Operations Platform**

---

## 🎯 Executive Summary

**FlowSphere** is a production-oriented Intelligent Transportation System (ITS) designed for Smart Cities, Traffic Control Rooms, Transportation Departments, and Municipal Authorities.

The platform ingests streaming sensor data from traffic flow and environmental monitors, cleans and transforms it using a **PySpark Medallion Lakehouse** architecture (Bronze $\rightarrow$ Silver $\rightarrow$ Gold), trains multi-horizon ML models for speed forecasting ($15\text{m}, 30\text{m}, 60\text{m}$), tracks incident SLA lifecycles, and serves real-time decision support insights to an enterprise control room UI.

---

## 🏛️ Core Architectural Pillars

1. **Big Data Engineering**: Medallion Lakehouse architecture using PySpark 3.5.0 and Apache Parquet stored on AWS S3.
2. **Real-Time Streaming**: Apache Kafka event streaming with Dead-Letter Queue (DLQ) quarantine routing.
3. **Machine Learning & XAI**: Multi-horizon Random Forest ($R^2 = 0.8946$) & XGBoost regressors with TreeSHAP explainability.
4. **Incident Operations**: SQLite workflow database enforcing incident lifecycle state machine and SLA tracking.
5. **Production Observability & Security**: Request correlation IDs, metrics collector endpoint (`/api/v1/observability/metrics`), feature drift monitoring (`/api/v1/ml/drift`), and Role-Based Access Control (`ADMIN`, `TRAFFIC_OPERATOR`, `ANALYST`, `VIEWER`).
