"""
Databricks Catalog Setup Script.

Run this ONCE to create the Unity Catalog, schemas (bronze, silver, gold),
and base Delta tables inside your Databricks workspace.

Usage:
    python databricks/catalog_setup.py

What it creates in Databricks:
    - Catalog:  flowsphere
    - Schemas:  flowsphere.bronze | flowsphere.silver | flowsphere.gold
    - Comment:  Each schema tagged with FlowSphere metadata
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.logger import get_logger
from databricks.config import db_config

logger = get_logger("DatabricksCatalogSetup")


def setup_catalog_and_schemas():
    """
    Creates the Unity Catalog and three Medallion schemas via Databricks SQL REST API.
    Uses the /api/2.0/sql/statements endpoint (Databricks SQL Warehouse).
    """
    db_config.assert_configured()

    try:
        import requests
    except ImportError:
        raise ImportError("requests library not found. Run: pip install requests")

    headers = {
        "Authorization": f"Bearer {db_config.token}",
        "Content-Type": "application/json",
    }
    sql_endpoint = f"{db_config.host}/api/2.0/sql/statements"

    # SQL statements to execute in order
    statements = [
        # Create Catalog
        f"CREATE CATALOG IF NOT EXISTS {db_config.catalog} COMMENT 'FlowSphere Smart City Traffic Intelligence Platform'",

        # Create Schemas
        f"CREATE SCHEMA IF NOT EXISTS {db_config.catalog}.{db_config.bronze_schema} "
        f"COMMENT 'FlowSphere Bronze Layer - Raw ingestion zone for traffic and weather events'",

        f"CREATE SCHEMA IF NOT EXISTS {db_config.catalog}.{db_config.silver_schema} "
        f"COMMENT 'FlowSphere Silver Layer - Cleansed, deduplicated, and enriched data'",

        f"CREATE SCHEMA IF NOT EXISTS {db_config.catalog}.{db_config.gold_schema} "
        f"COMMENT 'FlowSphere Gold Layer - ML feature mart and business analytics KPIs'",
    ]

    # We need a SQL warehouse ID to execute statements
    # Auto-discover the first available SQL warehouse
    warehouse_id = _get_sql_warehouse_id(headers)
    if not warehouse_id:
        logger.warning(
            "No SQL Warehouse found. Cannot execute SQL statements directly. "
            "The ETL pipelines will create tables automatically via Delta write."
        )
        logger.info("Tip: Create a SQL Warehouse in Databricks UI → SQL → SQL Warehouses → Create")
        return False

    logger.info(f"Using SQL Warehouse: {warehouse_id}")

    for stmt in statements:
        logger.info(f"Executing: {stmt[:80]}...")
        payload = {
            "statement": stmt,
            "warehouse_id": warehouse_id,
            "wait_timeout": "30s",
        }
        response = requests.post(sql_endpoint, headers=headers, json=payload)

        if response.status_code in (200, 201):
            result = response.json()
            state = result.get("status", {}).get("state", "UNKNOWN")
            if state in ("SUCCEEDED", "PENDING", "RUNNING"):
                logger.info(f"  [OK] Statement status: {state}")
            else:
                logger.warning(f"  [WARN] Statement state: {state} | Response: {result}")
        else:
            logger.error(f"  [ERROR] HTTP {response.status_code}: {response.text}")

    logger.info(
        f"\nCatalog setup complete!\n"
        f"   View in Databricks: {db_config.host}/explore/data/{db_config.catalog}\n"
        f"   Catalog : {db_config.catalog}\n"
        f"   Schemas : {db_config.bronze_schema} | {db_config.silver_schema} | {db_config.gold_schema}"
    )
    return True


def _get_sql_warehouse_id(headers: dict) -> str:
    """Auto-discovers the first running SQL Warehouse in the workspace."""
    import requests
    try:
        response = requests.get(
            f"{db_config.host}/api/2.0/sql/warehouses",
            headers=headers,
            timeout=15,
        )
        if response.status_code == 200:
            warehouses = response.json().get("warehouses", [])
            # Prefer running warehouses
            for wh in warehouses:
                if wh.get("state") in ("RUNNING", "STARTING"):
                    return wh["id"]
            # Fallback to first available
            if warehouses:
                return warehouses[0]["id"]
    except Exception as e:
        logger.warning(f"Could not discover SQL Warehouse: {e}")
    return ""


def verify_catalog_exists() -> bool:
    """
    Verifies that the FlowSphere catalog and schemas exist in Unity Catalog.
    Returns True if all three schemas are found.
    """
    db_config.assert_configured()
    import requests

    headers = {"Authorization": f"Bearer {db_config.token}"}
    schemas_found = []

    for schema in [db_config.bronze_schema, db_config.silver_schema, db_config.gold_schema]:
        url = f"{db_config.host}/api/2.1/unity-catalog/schemas/{db_config.catalog}.{schema}"
        resp = requests.get(url, headers=headers, timeout=10)
        if resp.status_code == 200:
            schemas_found.append(schema)
            logger.info(f"  [OK] Schema exists: {db_config.catalog}.{schema}")
        else:
            logger.warning(f"  [MISSING] Schema missing: {db_config.catalog}.{schema} (HTTP {resp.status_code})")

    return len(schemas_found) == 3


if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("FlowSphere -> Databricks Catalog Setup")
    logger.info("=" * 60)
    logger.info(f"Workspace : {db_config.host}")
    logger.info(f"Catalog   : {db_config.catalog}")
    logger.info("")

    success = setup_catalog_and_schemas()
    if success:
        logger.info("\nVerifying catalog existence...")
        verify_catalog_exists()
