"""
MLflow Training Runner — Isolated from local databricks/ namespace conflict.

Runs the FlowSphere MLflow tracked training with sys.path configured so that
the local 'databricks/' folder does NOT shadow the pip-installed databricks-sdk.

Usage:
    py -3 databricks\run_mlflow.py
"""

import sys
import os
from pathlib import Path

# Project root (needed for config, ml, utils imports)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# ── CRITICAL: Remove paths that would cause local 'databricks/' to shadow SDK ──
# We insert project root AFTER site-packages so SDK is found first.
paths_to_remove = [
    str(PROJECT_ROOT),
    str(PROJECT_ROOT / "databricks"),
    "",
]
sys.path = [p for p in sys.path if p not in paths_to_remove]

# Re-add project root at the END so local modules (ml/, utils/, config/) are
# still importable, but pip packages (databricks.sdk) take precedence.
sys.path.append(str(PROJECT_ROOT))

# Set Databricks credentials from .env before any mlflow import
from dotenv import load_dotenv
load_dotenv(PROJECT_ROOT / ".env")

DATABRICKS_HOST  = os.getenv("DATABRICKS_HOST", "")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN", "")
CATALOG          = os.getenv("DATABRICKS_CATALOG", "flowsphere")
EXPERIMENT_BASE  = os.getenv("DATABRICKS_MLFLOW_EXPERIMENT", "/FlowSphere")

os.environ["DATABRICKS_HOST"]  = DATABRICKS_HOST
os.environ["DATABRICKS_TOKEN"] = DATABRICKS_TOKEN

# Fix Windows cp1252 encoding — MLflow prints emoji to stdout (e.g. the run URL)
os.environ["PYTHONIOENCODING"] = "utf-8"
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ── Verify databricks.sdk is now found correctly ──────────────────────────────
try:
    import databricks.sdk as _sdk
    print(f"[OK] databricks-sdk found: v{_sdk.__version__}")
except Exception as e:
    print(f"[WARN] databricks-sdk check: {e}")

import mlflow
mlflow.set_tracking_uri("databricks")
print(f"[OK] MLflow tracking URI -> databricks ({DATABRICKS_HOST})")

# ── Import FlowSphere ML pipeline ─────────────────────────────────────────────
import json, datetime
from ml.train_models import TrafficMLPipeline
from ml.feature_engineering import TrafficFeatureEngineer
from utils.logger import get_logger

logger = get_logger("MLflowRunner")

SPEED_MODEL_NAME = f"{CATALOG}.gold.mumbai_speed_rf"
AQI_MODEL_NAME   = f"{CATALOG}.gold.mumbai_aqi_xgboost"
MODELS_DIR       = PROJECT_ROOT / "models"
MODELS_DIR.mkdir(parents=True, exist_ok=True)


def get_or_create_experiment(name: str) -> str:
    full_path = f"{EXPERIMENT_BASE}/{name}"
    exp = mlflow.get_experiment_by_name(full_path)
    if exp is None:
        exp_id = mlflow.create_experiment(
            name=full_path,
            tags={"project": "FlowSphere", "environment": os.getenv("APP_ENV", "development")},
        )
        logger.info(f"Created experiment: {full_path} (ID: {exp_id})")
    else:
        exp_id = exp.experiment_id
        logger.info(f"Using experiment: {full_path} (ID: {exp_id})")
    return exp_id


def run_speed_model(df, pipeline):
    import mlflow.sklearn
    exp_id = get_or_create_experiment("SpeedModel")
    mlflow.set_experiment(experiment_id=exp_id)

    run_name = f"RF-Speed-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    with mlflow.start_run(run_name=run_name) as run:
        logger.info(f"Run ID: {run.info.run_id}")

        model, info = pipeline.train_speed_regressor(df)
        metrics     = info["metrics"]
        importances = info["feature_importances"]

        # Build signature from training data for Unity Catalog requirement
        from mlflow.models import infer_signature
        from sklearn.preprocessing import StandardScaler
        import numpy as np
        features = pipeline.engineer.feature_columns_speed
        X_sample = df[features].fillna(20.0).head(10)
        scaler   = __import__('joblib').load(MODELS_DIR / "scaler_speed.joblib")
        X_scaled = scaler.transform(X_sample)
        y_pred   = model.predict(X_scaled)
        signature = infer_signature(X_sample, y_pred)

        mlflow.log_params({
            "model_type": "RandomForestRegressor",
            "n_estimators": 100, "max_depth": 12,
            "random_state": 42, "train_size_pct": 0.80,
            "target_horizon": "t+30m", "city": "Mumbai",
        })
        mlflow.log_metrics({
            "rmse":          float(metrics.get("rmse", 0)),
            "mae":           float(metrics.get("mae", 0)),
            "r2_score":      float(metrics.get("r2_score", 0)),
            "baseline_rmse": float(metrics.get("baseline_rmse", 0)),
        })

        imp_path = MODELS_DIR / "speed_feature_importances.json"
        imp_path.write_text(json.dumps(importances, indent=2))
        mlflow.log_artifact(str(imp_path), artifact_path="feature_importances")

        scaler_path = MODELS_DIR / "scaler_speed.joblib"
        if scaler_path.exists():
            mlflow.log_artifact(str(scaler_path), artifact_path="scalers")

        mlflow.sklearn.log_model(
            sk_model=model,
            name="model",
            signature=signature,
            input_example=X_sample,
            registered_model_name=SPEED_MODEL_NAME,
        )
        logger.info(f"[OK] Speed model registered as '{SPEED_MODEL_NAME}'")
        logger.info(f"     View: {DATABRICKS_HOST}/ml/models/{SPEED_MODEL_NAME}")

    return model, info


def run_aqi_model(df, pipeline):
    import mlflow.xgboost
    exp_id = get_or_create_experiment("AQIModel")
    mlflow.set_experiment(experiment_id=exp_id)

    run_name = f"XGB-AQI-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}"
    with mlflow.start_run(run_name=run_name) as run:
        logger.info(f"Run ID: {run.info.run_id}")

        model, info = pipeline.train_aqi_regressor(df)
        metrics     = info["metrics"]
        importances = info["feature_importances"]

        # Build signature for Unity Catalog requirement
        from mlflow.models import infer_signature
        features_aqi = pipeline.engineer.feature_columns_aqi
        X_sample_aqi = df[features_aqi].fillna(2.0).head(10)
        scaler_aqi   = __import__('joblib').load(MODELS_DIR / "scaler_aqi.joblib")
        X_scaled_aqi = scaler_aqi.transform(X_sample_aqi)
        y_pred_aqi   = model.predict(X_scaled_aqi)
        signature_aqi = infer_signature(X_sample_aqi, y_pred_aqi)

        mlflow.log_params({
            "model_type": "XGBRegressor",
            "n_estimators": 120, "learning_rate": 0.05,
            "max_depth": 6, "random_state": 42,
            "train_size_pct": 0.80, "target_horizon": "t+30m", "city": "Mumbai",
        })
        mlflow.log_metrics({
            "rmse":     float(metrics.get("rmse", 0)),
            "mae":      float(metrics.get("mae", 0)),
            "r2_score": float(metrics.get("r2_score", 0)),
        })

        imp_path = MODELS_DIR / "aqi_feature_importances.json"
        imp_path.write_text(json.dumps(importances, indent=2))
        mlflow.log_artifact(str(imp_path), artifact_path="feature_importances")

        scaler_path = MODELS_DIR / "scaler_aqi.joblib"
        if scaler_path.exists():
            mlflow.log_artifact(str(scaler_path), artifact_path="scalers")

        mlflow.xgboost.log_model(
            xgb_model=model,
            name="model",
            signature=signature_aqi,
            input_example=X_sample_aqi,
            registered_model_name=AQI_MODEL_NAME,
        )
        logger.info(f"[OK] AQI model registered as '{AQI_MODEL_NAME}'")
        logger.info(f"     View: {DATABRICKS_HOST}/ml/models/{AQI_MODEL_NAME}")

    return model, info


if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("FlowSphere MLflow Tracked Training")
    logger.info(f"Workspace : {DATABRICKS_HOST}")
    logger.info("=" * 60)

    pipeline = TrafficMLPipeline()
    df       = pipeline.load_and_prepare_data()
    logger.info(f"Loaded {len(df)} Gold feature rows")

    speed_model, speed_info = run_speed_model(df, pipeline)
    aqi_model,   aqi_info   = run_aqi_model(df, pipeline)

    metadata = {
        "trained_at_utc":           datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "model_version":            "v2.0.0",
        "mlflow_tracking_uri":      "databricks",
        "databricks_host":          DATABRICKS_HOST,
        "speed_model_registry":     SPEED_MODEL_NAME,
        "aqi_model_registry":       AQI_MODEL_NAME,
        "dataset_rows":             len(df),
        "speed_model":              speed_info,
        "aqi_model":                aqi_info,
    }
    (MODELS_DIR / "model_metadata.json").write_text(json.dumps(metadata, indent=2))

    logger.info("=" * 60)
    logger.info("[OK] MLflow Tracked Training Complete!")
    logger.info(f"  Speed RMSE : {speed_info['metrics'].get('rmse', 'N/A')} km/h")
    logger.info(f"  AQI RMSE   : {aqi_info['metrics'].get('rmse', 'N/A')}")
    logger.info(f"  Experiments: {DATABRICKS_HOST}/ml/experiments")
    logger.info(f"  Models     : {DATABRICKS_HOST}/ml/models")
    logger.info("=" * 60)
