# 🔐 FlowSphere: Enterprise Role-Based Access Control (RBAC) Specification

> **Security Standard**: Role-Based Access Control (RBAC) & Header/JWT Authorization  
> **Supported Roles**: `ADMIN`, `TRAFFIC_OPERATOR`, `ANALYST`, `VIEWER`  

---

## 🛡️ 1. Permission Matrix Table

| Endpoint Action | ADMIN | TRAFFIC_OPERATOR | ANALYST | VIEWER |
|---|---|---|---|---|
| **View Dashboard & Corridors (`read:all`)** | ✅ Allowed | ✅ Allowed | ✅ Allowed | ✅ Allowed |
| **Acknowledge Incident (`action:incident_acknowledge`)** | ✅ Allowed | ✅ Allowed | ❌ Denied | ❌ Denied |
| **Assign Response Unit (`action:incident_assign`)** | ✅ Allowed | ✅ Allowed | ❌ Denied | ❌ Denied |
| **Resolve Incident (`action:incident_resolve`)** | ✅ Allowed | ✅ Allowed | ❌ Denied | ❌ Denied |
| **Run What-If Simulator (`action:run_simulation`)** | ✅ Allowed | ✅ Allowed | ✅ Allowed | ❌ Denied |
| **System Admin Settings (`*`)** | ✅ Allowed | ❌ Denied | ❌ Denied | ❌ Denied |

---

## 🔒 2. Authorization Header Usage

API requests include the user role header:

```http
GET /api/v1/corridors HTTP/1.1
Host: localhost:8000
X-User-Role: TRAFFIC_OPERATOR
```
