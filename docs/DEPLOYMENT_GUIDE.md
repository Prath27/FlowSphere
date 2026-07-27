# 🐳 UrbanPulse: Enterprise Docker Containerization & Deployment Guide

> **Deployment Target**: Production Docker / Kubernetes Environment  
> **Container Stack**: Python 3.10-slim + OpenJDK 17 + FastAPI + Uvicorn  

---

## 🛠️ 1. Local Development Setup

### Prerequisites
- Python 3.10+
- Java JDK 11 or 17 (for PySpark)
- Git

### Commands
```powershell
# 1. Clone & navigate to project
cd c:\Users\handa_u3yc7xd\Desktop\Traffic

# 2. Configure .env file
copy .env.example .env

# 3. Start FastAPI Server
py -3 -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 🐋 2. Docker Container Deployment

### 2.1 Build Docker Image
```bash
docker build -t urbanpulse-its-platform:v2.0.0 .
```

### 2.2 Run Container with Environment File
```bash
docker run -d \
  -p 8000:8000 \
  --env-file .env \
  --name urbanpulse_app \
  urbanpulse-its-platform:v2.0.0
```

### 2.3 Docker Compose Multi-Container Launch
```bash
docker-compose up -d --build
```

---

## 🩺 3. Container Health Diagnostics & Shutdown

### Verify Running Status
```bash
docker ps
docker logs urbanpulse_its_platform
```

### Check Container Health Endpoint
```bash
curl -f http://localhost:8000/api/v1/health
```

### Shutdown Container
```bash
docker-compose down
```
