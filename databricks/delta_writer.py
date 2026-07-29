"""
Databricks Delta Lake Writer.

Drop-in replacement for local Parquet writes in etl/bronze.py, etl/silver.py, etl/gold.py.
When Databricks mode is enabled (DATABRICKS_HOST set in .env), DataFrames are written to
Delta tables in Unity Catalog instead of local Parquet files.

Table mapping:
    Bronze Traffic  → flowsphere.bronze.traffic
    Bronze Weather  → flowsphere.bronze.weather
    Silver Traffic  → flowsphere.silver.traffic
    Silver Weather  → flowsphere.silver.weather
    Gold FeatureMart→ flowsphere.gold.feature_mart
    Gold Analytics  → flowsphere.gold.analytics
"""

import sys
from pathlib import Path
from typing import Optional, List

try:
    PROJECT_ROOT = Path(__file__).resolve().parent.parent
except NameError:
    PROJECT_ROOT = Path.cwd()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.logger import get_logger
from databricks.config import db_config

logger = get_logger("DeltaWriter")


class DeltaTableWriter:
    """
    Writes PySpark DataFrames to Databricks Delta tables in Unity Catalog.

    Supports:
        - Overwrite mode (default for Bronze/Silver batch loads)
        - Merge/upsert via Delta MERGE INTO for incremental Silver loads
        - Partition-by-column for performance
    """

    def __init__(self):
        db_config.assert_configured()

    def write_bronze_traffic(self, df, mode: str = "append") -> None:
        """
        Writes raw traffic events to flowsphere.bronze.traffic Delta table.

        Args:
            df: PySpark DataFrame with Bronze traffic schema
            mode: 'append' (default, preserves history) or 'overwrite'
        """
        table = db_config.bronze_traffic_table
        self._write_delta(df, table, mode=mode, partition_by=["city_name"])
        logger.info(f"[OK] Bronze Traffic -> {table} ({mode} mode) | {df.count()} rows")

    def write_bronze_weather(self, df, mode: str = "append") -> None:
        """
        Writes raw weather/AQI events to flowsphere.bronze.weather Delta table.

        Args:
            df: PySpark DataFrame with Bronze weather schema
            mode: 'append' or 'overwrite'
        """
        table = db_config.bronze_weather_table
        self._write_delta(df, table, mode=mode, partition_by=["city_name"])
        logger.info(f"[OK] Bronze Weather -> {table} ({mode} mode) | {df.count()} rows")

    def write_silver_traffic(self, df, mode: str = "overwrite") -> None:
        """
        Writes cleansed traffic data to flowsphere.silver.traffic Delta table.

        Args:
            df: PySpark DataFrame with Silver traffic schema (includes temporal features)
            mode: 'overwrite' (default, idempotent batch) or 'append'
        """
        table = db_config.silver_traffic_table
        self._write_delta(df, table, mode=mode, partition_by=["city_name"])
        logger.info(f"[OK] Silver Traffic -> {table} ({mode} mode) | {df.count()} rows")

    def write_silver_weather(self, df, mode: str = "overwrite") -> None:
        """
        Writes cleansed weather data to flowsphere.silver.weather Delta table.

        Args:
            df: PySpark DataFrame with Silver weather schema
            mode: 'overwrite' or 'append'
        """
        table = db_config.silver_weather_table
        self._write_delta(df, table, mode=mode, partition_by=["city_name"])
        logger.info(f"[OK] Silver Weather -> {table} ({mode} mode) | {df.count()} rows")

    def write_gold_feature_mart(self, df, mode: str = "overwrite") -> None:
        """
        Writes ML feature mart to flowsphere.gold.feature_mart Delta table.

        Args:
            df: PySpark DataFrame with Gold feature engineering columns
            mode: 'overwrite' or 'append'
        """
        table = db_config.gold_feature_mart_table
        self._write_delta(df, table, mode=mode, partition_by=["city_name"])
        logger.info(f"[OK] Gold Feature Mart -> {table} ({mode} mode) | {df.count()} rows")

    def write_gold_analytics(self, df, mode: str = "overwrite") -> None:
        """
        Writes business KPI analytics to flowsphere.gold.analytics Delta table.

        Args:
            df: PySpark DataFrame with aggregated analytics (avg speed, congestion KPIs)
            mode: 'overwrite' or 'append'
        """
        table = db_config.gold_analytics_table
        self._write_delta(df, table, mode=mode, partition_by=["city_name"])
        logger.info(f"[OK] Gold Analytics -> {table} ({mode} mode) | {df.count()} rows")

    def _write_delta(
        self,
        df,
        table_name: str,
        mode: str = "overwrite",
        partition_by: Optional[List[str]] = None,
    ) -> None:
        """
        Core Delta write operation with Unity Catalog table target.

        Args:
            df: PySpark DataFrame
            table_name: Fully-qualified table name (catalog.schema.table)
            mode: Spark write mode ('overwrite', 'append', 'ignore', 'error')
            partition_by: List of column names to partition by
        """
        try:
            writer = (
                df.write
                .format("delta")
                .mode(mode)
                .option("mergeSchema", "true")        # Allow schema evolution
                .option("overwriteSchema", "false")   # Don't drop existing schema
            )

            if partition_by:
                writer = writer.partitionBy(*partition_by)

            writer.saveAsTable(table_name)

        except Exception as e:
            logger.error(f"[ERROR] Delta write failed for table '{table_name}': {e}")
            raise

    def run_optimize(self, table_name: str, z_order_cols: Optional[List[str]] = None) -> None:
        """
        Runs OPTIMIZE + optional ZORDER on a Delta table to improve query performance.
        Call this after large batch writes.

        Args:
            table_name: Fully-qualified Delta table name
            z_order_cols: Columns to Z-ORDER BY for data skipping
        """
        try:
            from pyspark.sql import SparkSession
            spark = SparkSession.getActiveSession()
            if spark is None:
                logger.warning("No active Spark session — skipping OPTIMIZE.")
                return

            sql = f"OPTIMIZE {table_name}"
            if z_order_cols:
                sql += f" ZORDER BY ({', '.join(z_order_cols)})"

            logger.info(f"Running: {sql}")
            spark.sql(sql)
            logger.info(f"[OK] OPTIMIZE complete on {table_name}")

        except Exception as e:
            logger.warning(f"[WARN] OPTIMIZE skipped (non-critical): {e}")

    def vacuum_table(self, table_name: str, retain_hours: int = 168) -> None:
        """
        Runs VACUUM to clean up old Delta files beyond the retention window.

        Args:
            table_name: Fully-qualified Delta table name
            retain_hours: Retention threshold in hours (default: 168h = 7 days)
        """
        try:
            from pyspark.sql import SparkSession
            spark = SparkSession.getActiveSession()
            if spark is None:
                return

            spark.sql(f"VACUUM {table_name} RETAIN {retain_hours} HOURS")
            logger.info(f"[OK] VACUUM complete on {table_name} (retained {retain_hours}h)")

        except Exception as e:
            logger.warning(f"[WARN] VACUUM skipped (non-critical): {e}")


def read_delta_table(table_name: str):
    """
    Reads a Delta table from Unity Catalog into a PySpark DataFrame.

    Args:
        table_name: Fully-qualified table name (e.g., 'flowsphere.silver.traffic')

    Returns:
        PySpark DataFrame
    """
    try:
        from pyspark.sql import SparkSession
        spark = SparkSession.getActiveSession()
        if spark is None:
            raise RuntimeError("No active Spark session available.")

        df = spark.read.format("delta").table(table_name)
        logger.info(f"[READ] Delta table: {table_name} ({df.count()} rows)")
        return df

    except Exception as e:
        logger.error(f"[ERROR] Failed to read Delta table '{table_name}': {e}")
        raise
