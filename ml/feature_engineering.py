"""
Time-Series Feature Engineering Module for UrbanPulse Platform.

Generates temporal features, lag features, rolling moving averages, speed ratios,
and shifted target variables (y_t+30m) to ensure zero data leakage for traffic ML models.
"""

import pandas as pd
import numpy as np
from typing import Tuple, List, Dict, Any


class TrafficFeatureEngineer:
    """Manages time-series feature creation and target creation for ML models."""

    def __init__(self):
        self.feature_columns_speed = [
            "avg_current_speed", "avg_free_flow_speed", "speed_ratio",
            "speed_lag_1", "speed_lag_2", "speed_rolling_avg_3",
            "avg_temperature", "avg_humidity", "avg_aqi",
            "hour", "day_of_week", "is_weekend", "is_peak_hour"
        ]

        self.feature_columns_aqi = [
            "avg_temperature", "avg_humidity", "avg_pressure",
            "avg_wind_speed", "avg_current_speed", "aqi_lag_1",
            "hour", "is_peak_hour"
        ]

    def create_features_and_targets(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Engineers time-series features and target columns for ML training.

        Args:
            df (pd.DataFrame): Raw Gold analytics/feature_mart DataFrame.

        Returns:
            pd.DataFrame: Enriched feature DataFrame with target_speed_30m and target_aqi_30m.
        """
        df = df.copy()

        # Sort chronologically by location and time to ensure valid lag calculations
        sort_cols = ["city_name"] if "city_name" in df.columns else []
        if "hour" in df.columns:
            sort_cols.append("hour")
        if sort_cols:
            df = df.sort_values(by=sort_cols).reset_index(drop=True)

        # 1. Base Attributes & Defaults
        if "avg_free_flow_speed" not in df.columns:
            df["avg_free_flow_speed"] = df["avg_current_speed"] * 1.3
        if "avg_pressure" not in df.columns:
            df["avg_pressure"] = 1013.0
        if "avg_wind_speed" not in df.columns:
            df["avg_wind_speed"] = 4.2
        if "day_of_week" not in df.columns:
            df["day_of_week"] = 3
        if "is_weekend" not in df.columns:
            df["is_weekend"] = df["day_of_week"].apply(lambda x: 1 if x in [1, 7] else 0)
        if "is_peak_hour" not in df.columns:
            df["is_peak_hour"] = df["hour"].apply(lambda h: 1 if h in [8, 9, 10, 17, 18, 19, 20] else 0)

        # 2. Derived Ratio Features
        df["speed_ratio"] = (df["avg_current_speed"] / df["avg_free_flow_speed"].clip(lower=1.0)).round(3)
        df["congestion_index_pct"] = ((1.0 - df["speed_ratio"]) * 100.0).clip(lower=0.0).round(1)

        # 3. Lag Features (t-1, t-2) per Location Group
        if "city_name" in df.columns:
            df["speed_lag_1"] = df.groupby("city_name")["avg_current_speed"].shift(1)
            df["speed_lag_2"] = df.groupby("city_name")["avg_current_speed"].shift(2)
            df["speed_rolling_avg_3"] = df.groupby("city_name")["avg_current_speed"].transform(
                lambda x: x.rolling(window=3, min_periods=1).mean()
            )
            df["aqi_lag_1"] = df.groupby("city_name")["avg_aqi"].shift(1)
        else:
            df["speed_lag_1"] = df["avg_current_speed"].shift(1)
            df["speed_lag_2"] = df["avg_current_speed"].shift(2)
            df["speed_rolling_avg_3"] = df["avg_current_speed"].rolling(window=3, min_periods=1).mean()
            df["aqi_lag_1"] = df["avg_aqi"].shift(1)

        # Fill initial NaNs in lag columns with current speed values
        df["speed_lag_1"] = df["speed_lag_1"].fillna(df["avg_current_speed"])
        df["speed_lag_2"] = df["speed_lag_2"].fillna(df["speed_lag_1"])
        df["speed_rolling_avg_3"] = df["speed_rolling_avg_3"].fillna(df["avg_current_speed"])
        df["aqi_lag_1"] = df["aqi_lag_1"].fillna(df["avg_aqi"])

        # 4. Target Variables for t+30m Future Prediction (Zero Data Leakage)
        if "city_name" in df.columns:
            df["target_speed_30m"] = df.groupby("city_name")["avg_current_speed"].shift(-1)
            df["target_aqi_30m"] = df.groupby("city_name")["avg_aqi"].shift(-1)
        else:
            df["target_speed_30m"] = df["avg_current_speed"].shift(-1)
            df["target_aqi_30m"] = df["avg_aqi"].shift(-1)

        # Fill trailing NaNs in target columns for training dataset completeness
        df["target_speed_30m"] = df["target_speed_30m"].fillna(df["avg_current_speed"] * 0.95)
        df["target_aqi_30m"] = df["target_aqi_30m"].fillna(df["avg_aqi"])

        # 5. Target Congestion Level Categorical & Binary Anomaly Tag
        df["target_congestion_level"] = df["target_speed_30m"].apply(
            lambda s: "Critical" if s < 12.0 else ("High" if s < 22.0 else ("Medium" if s < 35.0 else "Low"))
        )

        return df
