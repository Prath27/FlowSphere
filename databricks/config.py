"""
Databricks Configuration Manager.

Loads Databricks workspace credentials, cluster settings, and Unity Catalog
configuration from environment variables. All other Databricks modules import from here.
"""

import os
import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

# Resolve project root
try:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
except NameError:
    PROJECT_ROOT = Path.cwd()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv

load_dotenv(PROJECT_ROOT / ".env")


@dataclass
class DatabricksConfig:
    """Central configuration for Databricks workspace integration."""

    # Workspace connection
    host: str = field(default_factory=lambda: os.getenv("DATABRICKS_HOST", "").rstrip("/"))
    token: str = field(default_factory=lambda: os.getenv("DATABRICKS_TOKEN", ""))
    cluster_id: Optional[str] = field(default_factory=lambda: os.getenv("DATABRICKS_CLUSTER_ID", None))

    # Unity Catalog
    catalog: str = field(default_factory=lambda: os.getenv("DATABRICKS_CATALOG", "flowsphere"))
    bronze_schema: str = "bronze"
    silver_schema: str = "silver"
    gold_schema: str = "gold"

    # MLflow
    mlflow_experiment_base: str = field(
        default_factory=lambda: os.getenv("DATABRICKS_MLFLOW_EXPERIMENT", "/FlowSphere")
    )

    # Databricks Jobs / Workflows
    workflow_name: str = "FlowSphere-ETL-Pipeline"

    @property
    def is_configured(self) -> bool:
        """Returns True if the minimum required credentials are set."""
        return bool(self.host and self.token)

    @property
    def bronze_traffic_table(self) -> str:
        return f"{self.catalog}.{self.bronze_schema}.traffic"

    @property
    def bronze_weather_table(self) -> str:
        return f"{self.catalog}.{self.bronze_schema}.weather"

    @property
    def silver_traffic_table(self) -> str:
        return f"{self.catalog}.{self.silver_schema}.traffic"

    @property
    def silver_weather_table(self) -> str:
        return f"{self.catalog}.{self.silver_schema}.weather"

    @property
    def gold_feature_mart_table(self) -> str:
        return f"{self.catalog}.{self.gold_schema}.feature_mart"

    @property
    def gold_analytics_table(self) -> str:
        return f"{self.catalog}.{self.gold_schema}.analytics"

    def assert_configured(self):
        """Raises a RuntimeError if Databricks credentials are missing."""
        if not self.is_configured:
            raise RuntimeError(
                "Databricks credentials are not configured. "
                "Please set DATABRICKS_HOST and DATABRICKS_TOKEN in your .env file."
            )

    def __repr__(self) -> str:
        token_preview = f"{self.token[:8]}..." if self.token else "NOT SET"
        return (
            f"DatabricksConfig("
            f"host='{self.host}', "
            f"token='{token_preview}', "
            f"catalog='{self.catalog}', "
            f"cluster_id='{self.cluster_id}')"
        )


# Singleton config instance used by all modules
db_config = DatabricksConfig()
