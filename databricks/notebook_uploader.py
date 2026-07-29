"""
Databricks Workspace Notebook Uploader.

Uploads FlowSphere Python source files to your Databricks workspace as notebooks
so they can be executed by the FlowSphere-ETL-Pipeline Workflow.

Files uploaded to Databricks Workspace:
    /FlowSphere/etl/bronze
    /FlowSphere/etl/silver
    /FlowSphere/etl/gold
    /FlowSphere/databricks/mlflow_tracker

Usage:
    py -3 databricks/notebook_uploader.py
"""

import sys
import os
import base64
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.logger import get_logger
from databricks.config import db_config

logger = get_logger("NotebookUploader")

# Map: local file path -> Databricks workspace path
NOTEBOOKS_TO_UPLOAD = {
    "etl/bronze.py":                     "/FlowSphere/etl/bronze",
    "etl/silver.py":                     "/FlowSphere/etl/silver",
    "etl/gold.py":                       "/FlowSphere/etl/gold",
    "databricks/mlflow_tracker.py":      "/FlowSphere/databricks/mlflow_tracker",
    "databricks/delta_writer.py":        "/FlowSphere/databricks/delta_writer",
    "databricks/config.py":              "/FlowSphere/databricks/config",
    "config/settings.py":                "/FlowSphere/config/settings",
    "utils/logger.py":                   "/FlowSphere/utils/logger",
    "utils/exceptions.py":               "/FlowSphere/utils/exceptions",
    "utils/data_quality.py":             "/FlowSphere/utils/data_quality",
    "ml/train_models.py":                "/FlowSphere/ml/train_models",
    "ml/feature_engineering.py":         "/FlowSphere/ml/feature_engineering",
    "ml/evaluator.py":                   "/FlowSphere/ml/evaluator",
    "spark/spark_session.py":            "/FlowSphere/spark/spark_session",
}


def create_workspace_folder(headers: dict, folder_path: str) -> bool:
    """Creates a folder in the Databricks workspace if it does not exist."""
    import requests
    resp = requests.post(
        f"{db_config.host}/api/2.0/workspace/mkdirs",
        headers=headers,
        json={"path": folder_path},
        timeout=15,
    )
    return resp.status_code in (200, 201)


def upload_notebook(headers: dict, local_path: str, workspace_path: str) -> bool:
    """
    Uploads a Python file to the Databricks workspace as a Python notebook.

    Args:
        headers: Auth headers with Bearer token
        local_path: Path to local .py file (relative to project root)
        workspace_path: Target path in Databricks workspace

    Returns:
        True if upload succeeded
    """
    import requests

    full_local_path = PROJECT_ROOT / local_path
    if not full_local_path.exists():
        logger.warning(f"[SKIP] File not found: {local_path}")
        return False

    with open(full_local_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Encode content to base64 for the Workspace API
    encoded = base64.b64encode(content.encode("utf-8")).decode("utf-8")

    payload = {
        "path": workspace_path,
        "format": "SOURCE",
        "language": "PYTHON",
        "content": encoded,
        "overwrite": True,
    }

    resp = requests.post(
        f"{db_config.host}/api/2.0/workspace/import",
        headers=headers,
        json=payload,
        timeout=30,
    )

    if resp.status_code in (200, 201):
        logger.info(f"[OK] Uploaded: {local_path} -> {workspace_path}")
        return True
    else:
        logger.error(f"[ERROR] Failed to upload {local_path}: HTTP {resp.status_code} | {resp.text}")
        return False


def upload_all_notebooks() -> dict:
    """
    Uploads all FlowSphere notebooks to the Databricks workspace.

    Returns:
        Dict with counts of successful and failed uploads
    """
    db_config.assert_configured()
    import requests

    headers = {
        "Authorization": f"Bearer {db_config.token}",
        "Content-Type": "application/json",
    }

    logger.info("=" * 60)
    logger.info("FlowSphere -> Databricks Notebook Uploader")
    logger.info("=" * 60)
    logger.info(f"Workspace : {db_config.host}")
    logger.info(f"Uploading {len(NOTEBOOKS_TO_UPLOAD)} notebooks...")
    logger.info("")

    # Create workspace folders first
    folders = {"/FlowSphere", "/FlowSphere/etl", "/FlowSphere/databricks",
                "/FlowSphere/ml", "/FlowSphere/spark", "/FlowSphere/config", "/FlowSphere/utils"}
    for folder in folders:
        create_workspace_folder(headers, folder)
        logger.info(f"[OK] Folder ready: {folder}")

    logger.info("")

    # Upload each notebook
    success, failed = 0, 0
    for local_path, workspace_path in NOTEBOOKS_TO_UPLOAD.items():
        if upload_notebook(headers, local_path, workspace_path):
            success += 1
        else:
            failed += 1

    logger.info("")
    logger.info("=" * 60)
    logger.info(f"Upload complete: {success} succeeded | {failed} failed")
    logger.info("")
    logger.info("View notebooks in Databricks:")
    logger.info(f"  {db_config.host}/explore/files/FlowSphere")
    logger.info("")
    logger.info("Your workflow is now ready to run:")
    logger.info(f"  {db_config.host}/jobs/129850721460060")
    logger.info("=" * 60)

    return {"success": success, "failed": failed}


if __name__ == "__main__":
    upload_all_notebooks()
