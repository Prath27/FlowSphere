"""
Databricks Workflow (Jobs) Definition Script.

Creates the 'FlowSphere-ETL-Pipeline' Databricks Workflow via the Jobs API v2.1.
The workflow has 4 tasks in a dependency chain:

    [Bronze] → [Silver] → [Gold] → [MLTrain]

What you see in Databricks UI after running this:
    Databricks Workspace → Workflows → FlowSphere-ETL-Pipeline
    ↳ DAG view with 4 tasks
    ↳ Run history with logs
    ↳ Email alerts on failure

Usage:
    python databricks/workflow_definitions.py

Prerequisites:
    - DATABRICKS_HOST and DATABRICKS_TOKEN set in .env
    - DATABRICKS_CLUSTER_ID set in .env (existing cluster to attach to)
      OR a new cluster spec will be auto-created (on-demand cluster per run)
"""

import sys
import json
import os
from pathlib import Path
from typing import Dict, Any, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.logger import get_logger
from databricks.config import db_config

logger = get_logger("WorkflowDefinitions")


# ─────────────────────────────────────────────────────────────────────────────
# Cluster Configuration
# ─────────────────────────────────────────────────────────────────────────────

def _get_new_cluster_spec() -> Dict[str, Any]:
    """
    Defines an on-demand job cluster spec using Databricks Runtime 15.4 LTS ML.
    Used when no existing cluster ID is configured.
    """
    return {
        "spark_version": "15.4.x-ml-scala2.12",  # DBR 15.4 LTS with ML libraries
        "node_type_id": "i3.xlarge",              # 4 cores, 30.5 GB RAM
        "num_workers": 2,
        "spark_conf": {
            "spark.sql.extensions": "io.delta.sql.DeltaSparkSessionExtension",
            "spark.sql.catalog.spark_catalog": "org.apache.spark.sql.delta.catalog.DeltaCatalog",
        },
        "spark_env_vars": {
            "DATABRICKS_HOST": db_config.host,
            "DATABRICKS_TOKEN": db_config.token,
            "DATABRICKS_CATALOG": db_config.catalog,
        },
        "aws_attributes": {
            "first_on_demand": 1,
            "availability": "SPOT_WITH_FALLBACK",
            "spot_bid_price_percent": 100,
        },
    }


def _get_cluster_config() -> Dict[str, Any]:
    """
    Returns serverless compute config (required for this workspace).
    Serverless compute auto-scales and requires no cluster ID.
    """
    return {"environment_key": "Default"}


def _get_serverless_environments() -> list:
    """Returns the serverless environment definition for the job."""
    return [
        {
            "environment_key": "Default",
            "spec": {
                "client": "2",
            }
        }
    ]


# ─────────────────────────────────────────────────────────────────────────────
# Task Definitions
# ─────────────────────────────────────────────────────────────────────────────

def _build_notebook_task(notebook_path: str, params: Optional[dict] = None) -> Dict[str, Any]:
    """
    Creates a Databricks notebook task spec for serverless compute.
    The notebook must be uploaded to the workspace first.

    Args:
        notebook_path: Absolute path in Databricks workspace (e.g., '/FlowSphere/etl/bronze')
        params: Optional key-value parameters passed as notebook widgets
    """
    task: Dict[str, Any] = {
        "notebook_path": notebook_path,
        "source": "WORKSPACE",
    }
    if params:
        task["base_parameters"] = params
    return {"notebook_task": task}


def build_workflow_payload() -> Dict[str, Any]:
    """
    Builds the full JSON payload for creating the FlowSphere Databricks Workflow.

    Returns:
        Dict that maps to the Databricks Jobs API v2.1 create/update payload
    """
    cluster_config = _get_cluster_config()

    tasks = [
        # -- Task 1: Bronze Layer ---------------------------------------------
        {
            "task_key": "bronze_ingestion",
            "description": "Ingest raw JSON traffic & weather events into Bronze Delta tables",
            **_build_notebook_task("/FlowSphere/etl/bronze"),
            "environment_key": "Default",
            "timeout_seconds": 1800,
            "max_retries": 2,
            "retry_on_timeout": True,
        },

        # -- Task 2: Silver Layer ---------------------------------------------
        {
            "task_key": "silver_cleansing",
            "description": "Deduplicate, cleanse, and enrich Bronze data into Silver Delta tables",
            **_build_notebook_task("/FlowSphere/etl/silver"),
            "environment_key": "Default",
            "depends_on": [{"task_key": "bronze_ingestion"}],
            "timeout_seconds": 1800,
            "max_retries": 1,
        },

        # -- Task 3: Gold Layer -----------------------------------------------
        {
            "task_key": "gold_feature_mart",
            "description": "Join Silver data, engineer ML features, compute KPI analytics",
            **_build_notebook_task("/FlowSphere/etl/gold"),
            "environment_key": "Default",
            "depends_on": [{"task_key": "silver_cleansing"}],
            "timeout_seconds": 2400,
            "max_retries": 1,
        },

        # -- Task 4: ML Training ----------------------------------------------
        {
            "task_key": "ml_training_mlflow",
            "description": "Train RF Speed & XGBoost AQI models with MLflow experiment tracking",
            **_build_notebook_task("/FlowSphere/databricks/mlflow_tracker"),
            "environment_key": "Default",
            "depends_on": [{"task_key": "gold_feature_mart"}],
            "timeout_seconds": 3600,
            "max_retries": 1,
        },
    ]

    return {
        "name": db_config.workflow_name,
        "description": (
            "FlowSphere Smart City Traffic Platform -- Full Medallion ETL Pipeline. "
            "Bronze (Raw Ingestion) -> Silver (Cleansing) -> Gold (Feature Mart & KPIs) -> ML Training (MLflow)"
        ),
        "tasks": tasks,
        "environments": _get_serverless_environments(),
        "timeout_seconds": 14400,
        "max_concurrent_runs": 1,
        "tags": {
            "project": "FlowSphere",
            "team": "SmartCity-DataEngineering",
            "pipeline": "Medallion-ETL",
            "version": "v2.0.0",
        },
        "format": "MULTI_TASK",
    }


# ─────────────────────────────────────────────────────────────────────────────
# API Operations
# ─────────────────────────────────────────────────────────────────────────────

def create_or_update_workflow() -> Optional[int]:
    """
    Creates the FlowSphere workflow in Databricks via the Jobs API.
    If a job with the same name already exists, it updates (resets) it instead.

    Returns:
        job_id (int) of the created or updated workflow
    """
    db_config.assert_configured()
    import requests

    headers = {
        "Authorization": f"Bearer {db_config.token}",
        "Content-Type": "application/json",
    }

    payload = build_workflow_payload()

    # Check if job already exists
    existing_job_id = _find_existing_job(headers)

    if existing_job_id:
        # Update existing job
        logger.info(f"Found existing job ID: {existing_job_id} — updating...")
        payload["job_id"] = existing_job_id
        resp = requests.post(
            f"{db_config.host}/api/2.1/jobs/reset",
            headers=headers,
            json={"job_id": existing_job_id, "new_settings": payload},
            timeout=30,
        )
        job_id = existing_job_id
        action = "Updated"
    else:
        # Create new job
        logger.info("Creating new Databricks Workflow...")
        resp = requests.post(
            f"{db_config.host}/api/2.1/jobs/create",
            headers=headers,
            json=payload,
            timeout=30,
        )
        if resp.status_code in (200, 201):
            job_id = resp.json().get("job_id")
        else:
            job_id = None
        action = "Created"

    if resp.status_code in (200, 201):
        logger.info(f"\n[OK] {action} Databricks Workflow successfully!")
        logger.info(f"   Job ID   : {job_id}")
        logger.info(f"   Job Name : {db_config.workflow_name}")
        logger.info(f"   View in Databricks UI:")
        logger.info(f"   {db_config.host}/jobs/{job_id}")
        return job_id
    else:
        logger.error(f"[ERROR] Failed to {action.lower()} workflow: HTTP {resp.status_code}")
        logger.error(f"   Response: {resp.text}")
        return None


def _find_existing_job(headers: dict) -> Optional[int]:
    """Searches for an existing job with the FlowSphere workflow name."""
    import requests
    try:
        resp = requests.get(
            f"{db_config.host}/api/2.1/jobs/list",
            headers=headers,
            params={"name": db_config.workflow_name},
            timeout=15,
        )
        if resp.status_code == 200:
            jobs = resp.json().get("jobs", [])
            if jobs:
                return jobs[0]["job_id"]
    except Exception as e:
        logger.warning(f"Could not search existing jobs: {e}")
    return None


def trigger_workflow_run(job_id: int) -> Optional[int]:
    """
    Manually triggers a one-time run of the FlowSphere workflow.

    Args:
        job_id: Databricks job ID

    Returns:
        run_id of the triggered run
    """
    import requests

    headers = {
        "Authorization": f"Bearer {db_config.token}",
        "Content-Type": "application/json",
    }

    resp = requests.post(
        f"{db_config.host}/api/2.1/jobs/run-now",
        headers=headers,
        json={"job_id": job_id},
        timeout=15,
    )

    if resp.status_code in (200, 201):
        run_id = resp.json().get("run_id")
        logger.info(f"[OK] Workflow triggered! Run ID: {run_id}")
        logger.info(f"   Monitor: {db_config.host}/jobs/{job_id}/runs/{run_id}")
        return run_id
    else:
        logger.error(f"[ERROR] Failed to trigger run: HTTP {resp.status_code} | {resp.text}")
        return None


if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("FlowSphere -> Databricks Workflow Setup")
    logger.info("=" * 60)
    logger.info(f"Workspace  : {db_config.host}")
    logger.info(f"Workflow   : {db_config.workflow_name}")
    logger.info(f"Cluster ID : {db_config.cluster_id or 'Serverless (auto)'}")
    logger.info("")

    job_id = create_or_update_workflow()

    if job_id:
        trigger = input("\nTrigger a test run now? (y/N): ").strip().lower()
        if trigger == "y":
            trigger_workflow_run(job_id)
