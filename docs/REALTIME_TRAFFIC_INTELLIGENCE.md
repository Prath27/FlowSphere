# 🚨 UrbanPulse: Real-Time Traffic Intelligence & Event Detection System

> **Real-Time Stream Processing Specification Document**  
> **Stream Processing Standard**: Sliding Window Aggregation (5m Rolling / 15m Trend)  
> **Anomaly Detection Engine**: Statistical Z-Score ($Z < -2.0$) & Isolation Forest Anomalies  
> **Lifecycle Machine**: `DETECTED` $\rightarrow$ `ACTIVE` $\rightarrow$ `RESOLVED` (with 15-minute Deduplication)  

---

## 🏛️ 1. Real-Time Stream Architecture

```text
[LIVE API & CV SENSORS] ──► [KAFKA STREAM PRODUCER] ──► [REAL-TIME STREAM PROCESSOR (kafka/stream_processor.py)]
                                                                    │
                                                                    ▼ (5-Min Rolling Window Buffer)
                                                    [SITUATION DETECTORS & ANOMALY ENGINE]
                                                      ├── Sudden Speed Reduction (≥ 30% drop)
                                                      ├── Unusual Congestion (Z-Score > 2.0 std devs)
                                                      ├── Persistent Bottleneck (> 30m congestion)
                                                      └── Possible Incident / Lane Blockage
                                                                    │
                                                                    ▼
                                                    [ALERT LIFECYCLE MANAGER (utils/realtime_alerts.py)]
                                                      ├── 15-Minute Event Deduplication Window
                                                      ├── Lifecycle State Transitions: DETECTED -> ACTIVE -> RESOLVED
                                                      └── Grounded NLP Explanation Synthesis
                                                                    │
                                                                    ▼
                                                    [FASTAPI WEBSOCKETS GATEWAY & CONTROL ROOM UI]
```

---

## ⏱️ 2. Sliding Window Stream Aggregation

The `RealTimeStreamProcessor` maintains in-memory rolling event buffers per location:

1. **5-Minute Rolling Average**: Computes short-term velocity deltas to identify rapid speed drops.
2. **15-Minute Trend Vector**: Tracks multi-sample directionality (improving vs worsening congestion).
3. **Statistical Baseline Comparison**: Compares live observed speed $x_t$ against historical baseline $\mu_{\text{location}}$:

$$Z = \frac{\mu_{\text{baseline}} - x_t}{\sigma_{\text{recent}}}$$

An unusual congestion event is flagged whenever $Z \ge 2.0$.

---

## 🚦 3. Detectable Operational Situations

| Situation Event Type | Detection Rule / Formula | Default Severity | Trigger Condition |
|---|---|---|---|
| `SUDDEN_SPEED_REDUCTION` | $\Delta \text{speed} \ge 30\%$ drop in rolling window | `WARNING` / `CRITICAL` | Speed drops by 30-50% within 5 mins |
| `UNUSUAL_CONGESTION` | $Z \text{ score} \ge 2.0$ std devs below baseline | `HIGH` | Speed significantly below historical norm |
| `POSSIBLE_INCIDENT` | $\text{speed} < 12$ km/h & $\text{speed\_ratio} < 0.35$ | `CRITICAL` | Severe speed collapse + queue accumulation |
| `PERSISTENT_CONGESTION` | $\text{ratio} < 0.45$ sustained $> 30$ mins | `HIGH` | Protracted bottleneck congestion |
| `ABNORMAL_PATTERN` | Isolation Forest Anomaly Score $> 0.65$ | `WARNING` | Unexplained non-recurrent congestion pattern |

---

## 🔄 4. Event Lifecycle & Deduplication Machine

```text
[DETECTED] ──(Validation & DQ Check)──► [ACTIVE] ──(Speed Recovered ≥ 32 km/h)──► [RESOLVED]
     │                                     │
     └──────────(Deduplicated)─────────────┘
      (Suppressed if key (loc, type) emitted
       within 15-minute window)
```

1. **DETECTED**: Initial identification by the stream processor.
2. **ACTIVE**: Verified payload dispatched to real-time WebSockets and database storage. Active status is maintained throughout the incident.
3. **RESOLVED**: Triggered automatically when corridor speed recovers above $32.0$ km/h, clearing the active incident registry.
4. **Deduplication**: Keyed by `(location, event_type)`. Emits a single alert notification every 15 minutes to prevent alert notification fatigue.

---

## 📄 5. Standard Alert Event Contract Schema

Every emitted alert notification follows a standardized JSON schema:

```json
{
  "event_id": "EVT_20260727_175251_BAND",
  "timestamp": "2026-07-27T17:52:51Z",
  "location": "Bandra",
  "event_type": "SUDDEN_SPEED_REDUCTION",
  "severity": "CRITICAL",
  "status": "ACTIVE",
  "observed_metrics": {
    "current_speed_kmh": 14.2,
    "congestion_level": "Critical"
  },
  "baseline_metrics": {
    "baseline_speed_kmh": 38.0
  },
  "deviation": {
    "speed_drop_pct": 62.6,
    "speed_diff_kmh": -23.8
  },
  "confidence": 0.92,
  "source": "Kafka_Stream_Engine",
  "explanation": "High congestion detected in Bandra. Average speed decreased from 38.0 km/h to 14.2 km/h (-62.6% drop). Confidence: 0.92."
}
```
