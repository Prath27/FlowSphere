# 💾 FlowSphere: Database Schema & Incident Workflow Specification

> **Database Subsystem**: SQLite 3 Persistent Storage (`data/incidents_workflow.db`)

---

## 🗄️ Relational Schema

### Table: `incidents`

| Column Name | Data Type | Constraints | Description |
|---|---|---|---|
| `id` | `TEXT` | `PRIMARY KEY` | Unique Incident ID (e.g., `INC_20260727_BANDRA_01`) |
| `corridor` | `TEXT` | `NOT NULL` | Mumbai Corridor Name |
| `incident_type` | `TEXT` | `NOT NULL` | `SUDDEN_SPEED_REDUCTION`, `UNUSUAL_CONGESTION` |
| `severity` | `TEXT` | `NOT NULL` | `CRITICAL`, `HIGH`, `MEDIUM`, `LOW` |
| `status` | `TEXT` | `NOT NULL` | `DETECTED`, `VERIFIED`, `ACKNOWLEDGED`, `ASSIGNED`, `ESCALATED`, `RESOLVED` |
| `assigned_unit` | `TEXT` | `NULLABLE` | Assigned Response Unit ID |
| `sla_status` | `TEXT` | `NOT NULL` | `SLA_OK`, `SLA_BREACHED` |
| `timestamp_utc` | `TEXT` | `NOT NULL` | Incident Detection ISO Timestamp |
| `audit_timeline` | `JSON/TEXT` | `NOT NULL` | Array of operator audit log timeline entries |

---

## 🔄 State Machine Transitions

```text
[DETECTED] ──► [VERIFIED] ──► [ACKNOWLEDGED] ──► [ASSIGNED] ──► [RESOLVED]
     │                             │
     └───► [SLA BREACH TRIGGER] ───┴──► [ESCALATED]
```
