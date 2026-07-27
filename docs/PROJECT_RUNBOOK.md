# 📘 UrbanPulse: Project Operational Runbook & Execution Guide

> **Target Audience**: Data Engineers, ML Engineers, DevOps Engineers, and System Operators  
> **Repository Path**: `c:\Users\handa_u3yc7xd\Desktop\Traffic`  
> **Environment Prerequisites**: Python 3.10+, Java 8/11 (for PySpark), Git, Web Browser  

---

## 🛠️ 1. Environment Setup & Configuration

### 1.1 Virtual Environment Activation & Dependencies
```powershell
# Navigate to project directory
cd c:\Users\handa_u3yc7xd\Desktop\Traffic

# Create & activate virtual environment (if not already created)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt
```

### 1.2 Environment Variables (`.env`)
Ensure `.env` contains valid AWS and API configurations:
```ini
AWS_ACCESS_KEY_ID=<your-aws-access-key-id>
AWS_SECRET_ACCESS_KEY=<your-aws-secret-access-key>
AWS_REGION=ap-south-1
AWS_S3_BUCKET=smartcity-traffic-analytics-akiavpve
TOMTOM_API_KEY=mock_key
OPENWEATHER_API_KEY=mock_key
KAFKA_BOOTSTRAP_SERVERS=13.217.6.185:9092
```

---

## 🚀 2. Local Execution Commands

### 2.1 Start Production FastAPI REST & WebSockets Backend Gateway
```powershell
py -3 -m uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```
- **REST Endpoints**: `http://localhost:8000/api/v1/corridors`
- **Swagger Documentation**: `http://localhost:8000/docs`
- **WebSockets Live Stream**: `ws://localhost:8000/api/v1/stream/live`

### 2.2 Execute End-to-End Lakehouse & ML Training Pipeline
```powershell
py -3 utils/run_full_pipeline.py
```
*Executes Live Ingestion $\rightarrow$ Kafka Streaming $\rightarrow$ PySpark Bronze/Silver/Gold Lakehouse $\rightarrow$ AWS S3 Cloud Sync $\rightarrow$ Random Forest & XGBoost ML Model Retraining $\rightarrow$ Power BI Export.*

### 2.3 Launch Control Room Operations Dashboard UI
```powershell
Start-Process "c:\Users\handa_u3yc7xd\Desktop\Traffic\powerbi\dashboard.html"
```

---

## 🧪 3. Running Automated Test Suite

To run all 17 unit and integration tests across data engineering, ML, stream processing, incident workflows, and UI components:

```powershell
py -3 -m unittest discover -s tests -p "test_*.py"
```

---

## 🐋 4. Docker Container Deployment

To build and run the platform in Docker containers:

```bash
# Build Docker image
docker build -t urbanpulse-its-platform:v2.0.0 .

# Run container with environment file
docker run -d -p 8000:8000 --env-file .env --name urbanpulse_app urbanpulse-its-platform:v2.0.0
```

---

## 🩺 5. Health Check Diagnostics & Troubleshooting

### System Health Monitoring Endpoint
Call `GET http://localhost:8000/api/v1/health` to verify all services:
```json
{
  "platform_name": "UrbanPulse Intelligent Traffic Operations System",
  "overall_health_status": "HEALTHY",
  "components": {
    "fastapi_backend": {"status": "HEALTHY"},
    "pyspark_lakehouse": {"status": "HEALTHY"},
    "ml_inference_engine": {"status": "HEALTHY"},
    "aws_s3_cloud_sync": {"status": "HEALTHY"}
  }
}
```

### Common Troubleshooting Scenarios
1. **PySpark Java Missing Error**: Ensure `JAVA_HOME` is set to JDK 8 or 11.
2. **Port 8000 Occupied**: Kill existing process using `netstat -ano | findstr :8000` or run Uvicorn on port 8005.
