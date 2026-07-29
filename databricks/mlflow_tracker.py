"""
MLflow Experiment Tracker for FlowSphere ML Pipeline.

Wraps the existing TrafficMLPipeline training with MLflow tracking so every
training run is automatically logged to your Databricks workspace under:

    Databricks UI → Experiments → /FlowSphere/SpeedModel
    Databricks UI → Experiments → /FlowSphere/AQIModel

Logged per run:
    Parameters  : n_estimators, max_depth, learning_rate, random_state, train_size
    Metrics     : RMSE, MAE, R2-Score, baseline RMSE
    Artifacts   : SHAP feature importance JSON, scaler files, model metadata
    Models      : Registered to Databricks Model Registry with versioning

Usage:
    from databricks.mlflow_tracker import FlowSphereMLflowTracker
    tracker = FlowSphereMLflowTracker()
    tracker.run_tracked_training()
"""

import sys
import os
import json
import datetime
from pathlib import Path
from typing import Dict, Any, Tuple, Optional

try:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
except NameError:
    curr = Path.cwd().resolve()
    if (curr / "config").exists():
        PROJECT_ROOT = curr
    elif (curr.parent / "config").exists():
        PROJECT_ROOT = curr.parent
    elif Path("/Workspace/FlowSphere").exists():
        PROJECT_ROOT = Path("/Workspace/FlowSphere")
    else:
        PROJECT_ROOT = curr

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    from utils.logger import get_logger
    logger = get_logger("MLflowTracker")
except Exception:
    import logging
    logging.basicConfig(level=logging.INFO, format="[%(asctime)s] [%(levelname)s] [%(name)s] - %(message)s")
    logger = logging.getLogger("MLflowTracker")

try:
    from databricks.config import db_config
except Exception:
    class _DBConfigFallback:
        host = os.getenv("DATABRICKS_HOST", "")
        token = os.getenv("DATABRICKS_TOKEN", "")
        catalog = os.getenv("DATABRICKS_CATALOG", "flowsphere")
        mlflow_experiment_base = os.getenv("DATABRICKS_MLFLOW_EXPERIMENT", "/FlowSphere")
        is_configured = True
        def assert_configured(self):
            pass
    db_config = _DBConfigFallback()

# Registered model names (visible in Databricks Unity Catalog Model Registry)
catalog_name = getattr(db_config, "catalog", "flowsphere")
SPEED_MODEL_NAME = f"{catalog_name}.gold.mumbai_speed_rf"
AQI_MODEL_NAME   = f"{catalog_name}.gold.mumbai_aqi_xgboost"


class FlowSphereMLflowTracker:
    """
    Wraps FlowSphere ML training with full MLflow experiment tracking.
    Logs runs to Databricks-hosted MLflow and registers best models.
    """

    def __init__(self):
        db_config.assert_configured()
        self._setup_mlflow()
        self.models_dir = PROJECT_ROOT / "models"
        self.models_dir.mkdir(parents=True, exist_ok=True)

    def _setup_mlflow(self):
        """Configure MLflow to use Databricks as the tracking server using direct PAT auth."""
        try:
            import mlflow
            # Use direct HTTPS URI with PAT — avoids the databricks.sdk namespace
            # conflict caused by our local databricks/ directory shadowing the pip package.
            tracking_uri = f"databricks"
            os.environ["DATABRICKS_HOST"] = db_config.host
            os.environ["DATABRICKS_TOKEN"] = db_config.token
            os.environ["MLFLOW_TRACKING_URI"] = tracking_uri
            mlflow.set_tracking_uri(tracking_uri)
            logger.info(f"MLflow tracking URI set to: databricks ({db_config.host})")
        except ImportError:
            raise ImportError(
                "mlflow is not installed. Run: pip install mlflow>=2.14.0"
            )

    def _get_or_create_experiment(self, experiment_name: str) -> str:
        """
        Gets or creates an MLflow experiment in Databricks workspace.
        Uses the /FlowSphere/ExperimentName path convention.

        Args:
            experiment_name: Short name like 'SpeedModel'

        Returns:
            experiment_id string
        """
        import mlflow
        import sys

        # Temporarily remove our local 'databricks' folder from sys.path
        # so mlflow can find the real databricks-sdk package.
        local_db_path = str(PROJECT_ROOT / "databricks")
        local_root_path = str(PROJECT_ROOT)
        filtered_paths = [p for p in sys.path if p not in (local_db_path, local_root_path, "")]
        original_path = sys.path[:]
        sys.path = filtered_paths

        try:
            full_path = f"{db_config.mlflow_experiment_base}/{experiment_name}"
            experiment = mlflow.get_experiment_by_name(full_path)

            if experiment is None:
                experiment_id = mlflow.create_experiment(
                    name=full_path,
                    tags={
                        "project": "FlowSphere",
                        "team": "SmartCity-DataEngineering",
                        "environment": os.getenv("APP_ENV", "development"),
                    }
                )
                logger.info(f"Created MLflow experiment: {full_path} (ID: {experiment_id})")
            else:
                experiment_id = experiment.experiment_id
                logger.info(f"Using existing MLflow experiment: {full_path} (ID: {experiment_id})")

            return experiment_id
        finally:
            sys.path = original_path

    def track_speed_model(self, df, pipeline) -> Tuple[Any, Dict]:
        """
        Trains the Random Forest Speed model with full MLflow tracking.

        Args:
            df: Gold feature DataFrame
            pipeline: TrafficMLPipeline instance

        Returns:
            Tuple of (trained_model, metrics_dict)
        """
        import mlflow
        import mlflow.sklearn

        experiment_id = self._get_or_create_experiment("SpeedModel")
        mlflow.set_experiment(experiment_id=experiment_id)

        with mlflow.start_run(run_name=f"RF-Speed-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}") as run:
            logger.info(f"MLflow Run started: {run.info.run_id}")
            logger.info(f"View run: {db_config.host}/ml/experiments/{experiment_id}/runs/{run.info.run_id}")

            # --- Train ---
            model, info = pipeline.train_speed_regressor(df)
            metrics = info["metrics"]
            importances = info["feature_importances"]

            # --- Log Parameters ---
            mlflow.log_params({
                "model_type": "RandomForestRegressor",
                "n_estimators": 100,
                "max_depth": 12,
                "random_state": 42,
                "train_size_pct": 0.80,
                "target_horizon": "t+30m",
                "feature_count": len(importances),
                "city": "Mumbai",
                "pipeline_version": "v2.0.0",
            })

            # --- Log Metrics ---
            mlflow.log_metrics({
                "rmse": float(metrics.get("rmse", 0)),
                "mae": float(metrics.get("mae", 0)),
                "r2_score": float(metrics.get("r2_score", 0)),
                "baseline_rmse": float(metrics.get("baseline_rmse", 0)),
            })

            # --- Log Feature Importances as JSON artifact ---
            importance_path = self.models_dir / "speed_feature_importances.json"
            with open(importance_path, "w") as f:
                json.dump(importances, f, indent=2)
            mlflow.log_artifact(str(importance_path), artifact_path="feature_importances")

            # --- Log Model Metadata JSON ---
            meta = {
                "trained_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "model": "RandomForestRegressor",
                "target": "speed_km/h_t+30m",
                "metrics": metrics,
                "feature_importances": importances,
            }
            meta_path = self.models_dir / "speed_model_run_meta.json"
            with open(meta_path, "w") as f:
                json.dump(meta, f, indent=2)
            mlflow.log_artifact(str(meta_path), artifact_path="metadata")

            # --- Log Scaler ---
            scaler_path = self.models_dir / "scaler_speed.joblib"
            if scaler_path.exists():
                mlflow.log_artifact(str(scaler_path), artifact_path="scalers")

            # --- Register Model to Databricks Model Registry ---
            from mlflow.models import infer_signature
            features = pipeline.engineer.feature_columns_speed
            X_sample = df[features].fillna(20.0).head(10)
            try:
                scaler = __import__('joblib').load(self.models_dir / "scaler_speed.joblib")
                X_scaled = scaler.transform(X_sample)
                y_pred = model.predict(X_scaled)
                sig = infer_signature(X_sample, y_pred)
            except Exception:
                sig = None

            mlflow.sklearn.log_model(
                sk_model=model,
                name="model",
                signature=sig,
                input_example=X_sample,
                registered_model_name=SPEED_MODEL_NAME,
            )
            logger.info(f"[OK] Speed model registered as '{SPEED_MODEL_NAME}' in Databricks Model Registry")
            logger.info(f"   View: {db_config.host}/ml/models/{SPEED_MODEL_NAME}")

            # --- Tag the run ---
            mlflow.set_tags({
                "model_name": SPEED_MODEL_NAME,
                "data_layer": "Gold",
                "mlflow.source.name": "FlowSphere/ml/train_models.py",
            })

        return model, info

    def track_aqi_model(self, df, pipeline) -> Tuple[Any, Dict]:
        """
        Trains the XGBoost AQI model with full MLflow tracking.

        Args:
            df: Gold feature DataFrame
            pipeline: TrafficMLPipeline instance

        Returns:
            Tuple of (trained_model, metrics_dict)
        """
        import mlflow
        import mlflow.xgboost

        experiment_id = self._get_or_create_experiment("AQIModel")
        mlflow.set_experiment(experiment_id=experiment_id)

        with mlflow.start_run(run_name=f"XGB-AQI-{datetime.datetime.now().strftime('%Y%m%d-%H%M%S')}") as run:
            logger.info(f"MLflow Run started: {run.info.run_id}")
            logger.info(f"View run: {db_config.host}/ml/experiments/{experiment_id}/runs/{run.info.run_id}")

            # --- Train ---
            model, info = pipeline.train_aqi_regressor(df)
            metrics = info["metrics"]
            importances = info["feature_importances"]

            # --- Log Parameters ---
            mlflow.log_params({
                "model_type": "XGBRegressor",
                "n_estimators": 120,
                "learning_rate": 0.05,
                "max_depth": 6,
                "random_state": 42,
                "train_size_pct": 0.80,
                "target_horizon": "t+30m",
                "feature_count": len(importances),
                "city": "Mumbai",
                "pipeline_version": "v2.0.0",
            })

            # --- Log Metrics ---
            mlflow.log_metrics({
                "rmse": float(metrics.get("rmse", 0)),
                "mae": float(metrics.get("mae", 0)),
                "r2_score": float(metrics.get("r2_score", 0)),
            })

            # --- Log Feature Importances ---
            importance_path = self.models_dir / "aqi_feature_importances.json"
            with open(importance_path, "w") as f:
                json.dump(importances, f, indent=2)
            mlflow.log_artifact(str(importance_path), artifact_path="feature_importances")

            # --- Log Scaler ---
            scaler_path = self.models_dir / "scaler_aqi.joblib"
            if scaler_path.exists():
                mlflow.log_artifact(str(scaler_path), artifact_path="scalers")

            # --- Register Model ---
            from mlflow.models import infer_signature
            features_aqi = pipeline.engineer.feature_columns_aqi
            X_sample_aqi = df[features_aqi].fillna(2.0).head(10)
            try:
                scaler_aqi = __import__('joblib').load(self.models_dir / "scaler_aqi.joblib")
                X_scaled_aqi = scaler_aqi.transform(X_sample_aqi)
                y_pred_aqi = model.predict(X_scaled_aqi)
                sig_aqi = infer_signature(X_sample_aqi, y_pred_aqi)
            except Exception:
                sig_aqi = None

            mlflow.xgboost.log_model(
                xgb_model=model,
                name="model",
                signature=sig_aqi,
                input_example=X_sample_aqi,
                registered_model_name=AQI_MODEL_NAME,
            )
            logger.info(f"[OK] AQI model registered as '{AQI_MODEL_NAME}' in Databricks Model Registry")
            logger.info(f"   View: {db_config.host}/ml/models/{AQI_MODEL_NAME}")

            mlflow.set_tags({
                "model_name": AQI_MODEL_NAME,
                "data_layer": "Gold",
                "mlflow.source.name": "FlowSphere/ml/train_models.py",
            })

        return model, info

    def run_tracked_training(self) -> Dict[str, Any]:
        """
        Executes the full FlowSphere ML training pipeline with MLflow tracking.
        Replaces pipeline.execute_full_training() for Databricks-integrated runs.

        Returns:
            Dict with training metadata and MLflow run info
        """
        logger.info("=" * 60)
        logger.info("FlowSphere MLflow Tracked Training")
        logger.info(f"Workspace: {db_config.host}")
        logger.info("=" * 60)

        # Import here to avoid circular imports
        from ml.train_models import TrafficMLPipeline

        pipeline = TrafficMLPipeline()
        df = pipeline.load_and_prepare_data()

        logger.info(f"Loaded {len(df)} Gold feature rows for training")

        # Train both models with MLflow tracking
        speed_model, speed_info = self.track_speed_model(df, pipeline)
        aqi_model, aqi_info = self.track_aqi_model(df, pipeline)

        # Persist metadata locally too (backward compatibility)
        metadata = {
            "trained_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "model_version": "v2.0.0",
            "mlflow_tracking_uri": "databricks",
            "databricks_host": db_config.host,
            "speed_model_registry_name": SPEED_MODEL_NAME,
            "aqi_model_registry_name": AQI_MODEL_NAME,
            "dataset_rows": len(df),
            "speed_model": speed_info,
            "aqi_model": aqi_info,
        }

        meta_path = PROJECT_ROOT / "models" / "model_metadata.json"
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)

        logger.info("\n" + "=" * 60)
        logger.info("[OK] MLflow Tracked Training Complete!")
        logger.info(f"   Speed RMSE : {speed_info['metrics'].get('rmse', 'N/A')} km/h")
        logger.info(f"   AQI RMSE   : {aqi_info['metrics'].get('rmse', 'N/A')}")
        logger.info(f"\n   View Experiments: {db_config.host}/ml/experiments")
        logger.info(f"   View Models    : {db_config.host}/ml/models")
        logger.info("=" * 60)

        return metadata


if __name__ == "__main__":
    tracker = FlowSphereMLflowTracker()
    tracker.run_tracked_training()
