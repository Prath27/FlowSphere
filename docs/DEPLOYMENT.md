# 🐳 FlowSphere: Deployment Guide

> **Deployment Options**: Local Uvicorn Development Server & Docker Compose Infrastructure

---

## 🛠️ Option 1: Local Server Deployment

```bash
# Activate virtual environment
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run FastAPI ASGI Server
python -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 🐳 Option 2: Production Docker Compose Deployment

```bash
# Build and launch Docker containers in detached mode
docker-compose up --build -d

# Inspect health status
docker-compose ps

# Monitor server logs
docker-compose logs -f app
```
