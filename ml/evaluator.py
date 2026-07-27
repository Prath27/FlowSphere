"""
Model Evaluation and Benchmark Module for UrbanPulse ML Pipeline.

Calculates regression (MAE, RMSE, R2, MAPE) and classification metrics,
providing comparative performance benchmarks between Baseline, Random Forest, and XGBoost.
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, accuracy_score, precision_score, recall_score, f1_score


class MLEvaluator:
    """Evaluates regression & classification model metrics and benchmarks against baseline."""

    @staticmethod
    def evaluate_regression(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        """Calculates MAE, RMSE, R2 Score, and MAPE for regression predictions."""
        mse = mean_squared_error(y_true, y_pred)
        rmse = float(np.sqrt(mse))
        mae = float(mean_absolute_error(y_true, y_pred))
        r2 = float(r2_score(y_true, y_pred)) if len(y_true) > 1 else 1.0

        # Mean Absolute Percentage Error (MAPE)
        epsilon = 1e-5
        mape = float(np.mean(np.abs((y_true - y_pred) / (y_true + epsilon))) * 100.0)

        return {
            "rmse": round(rmse, 4),
            "mae": round(mae, 4),
            "r2_score": round(r2, 4),
            "mape": round(mape, 2)
        }

    @staticmethod
    def evaluate_classification(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        """Calculates Accuracy, Precision, Recall, and F1 Score for classification predictions."""
        acc = float(accuracy_score(y_true, y_pred))
        prec = float(precision_score(y_true, y_pred, average="weighted", zero_division=0))
        rec = float(recall_score(y_true, y_pred, average="weighted", zero_division=0))
        f1 = float(f1_score(y_true, y_pred, average="weighted", zero_division=0))

        return {
            "accuracy": round(acc, 4),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1_score": round(f1, 4)
        }

    @staticmethod
    def compute_baseline_persistence(X_test: pd.DataFrame, y_test: pd.Series) -> Dict[str, float]:
        """Computes Baseline Persistence model metrics (predicting y_t+30m = x_t)."""
        baseline_pred = X_test["avg_current_speed"].values if "avg_current_speed" in X_test.columns else np.full_like(y_test, y_test.mean())
        return MLEvaluator.evaluate_regression(y_test.values, baseline_pred)
