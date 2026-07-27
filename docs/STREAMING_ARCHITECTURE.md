# 📡 FlowSphere: Streaming Architecture & Kafka DLQ Specification

> **Event Streaming Subsystem**: Apache Kafka Event Broker & Stream Processor

---

## 🌊 Stream Architecture Overview

```text
[LIVE REST DATA SOURCES]
       │
       ▼
[KAFKA PRODUCER] (kafka/city_producer.py)
       │  ├── Active Kafka Broker @ 9092
       │  └── Fallback: Zero-downtime Local JSON Buffer (data/bronze/)
       ▼
[KAFKA BROKER TOPICS]
       ├── mumbai-traffic-events
       ├── mumbai-weather-events
       └── mumbai-aqi-events
       │
       ▼
[STREAM PROCESSOR] (kafka/stream_processor.py)
       ├── In-Memory 5m Rolling Window
       ├── Anomaly & Sudden Speed Drop Alerts
       └── Dead-Letter Queue (DLQ) Routing for Corrupted Payload Items
```
