# 🤖 FlowSphere: Machine Learning & Traffic Forecasting Architecture

> **Supervised ML Subsystem**: Multi-Horizon Time-Series Forecasting & Explainable AI (XAI)

---

## 🔬 Model Specifications

- **Target Variable**: $y_{t+30\text{m}}$ (Predicted corridor speed in km/h 30 minutes in advance).
- **Validation Methodology**: `TimeSeriesSplit` cross-validation preventing data leakage.
- **Model Regressors**:
  1. **Random Forest Regressor** ($R^2 = 0.8946$, $\text{RMSE} = 2.95$ km/h, $\text{MAE} = 2.12$ km/h).
  2. **XGBoost Regressor** ($R^2 = 0.8872$, $\text{RMSE} = 3.10$ km/h).
- **Explainable AI (XAI)**: Integrated TreeSHAP feature attributions explaining model outputs.
- **Drift Monitoring**: Kolmogorov-Smirnov feature drift detection (`ml/drift_monitor.py`) accessible via `GET /api/v1/ml/drift`.
