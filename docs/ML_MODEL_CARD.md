# 📄 UrbanPulse: Machine Learning Model Card

> **Model Card Version**: v2.0.0  
> **Model Name**: UrbanPulse Time-Series Traffic Speed & AQI Regressors  
> **Primary Developers**: UrbanPulse AI & ML Engineering Team  
> **Last Retrained**: July 27, 2026  

---

## 🎯 1. Model Details & Intended Purpose

- **Primary Task**: Multi-horizon time-series regression forecasting traffic speed (km/h) and Air Quality Index (AQI 1-5) across **15 Mumbai corridor junctions**.
- **Supported Prediction Horizons**: $15\text{m}$, $30\text{m}$, and $60\text{m}$ future forecast windows.
- **Intended Users**: Traffic Control Center Operators, Smart City Authorities, Emergency Response Dispatchers, and Urban Mobility Planners.
- **Out-of-Scope Use Cases**: Individual vehicle speed tracking, law enforcement ticketing, or autonomous driving motion planning.

---

## 📊 2. Feature Contract & Target Definition

### Feature Matrix $X$
1. `avg_current_speed`: Observed velocity at timestamp $t$ (km/h).
2. `avg_free_flow_speed`: Road capacity speed limit (km/h).
3. `speed_ratio`: Capacity utilization ratio ($\text{speed} / \text{free\_flow}$).
4. `speed_lag_1`: Velocity observed 10 minutes prior ($t-10\text{m}$).
5. `speed_lag_2`: Velocity observed 20 minutes prior ($t-20\text{m}$).
6. `speed_rolling_avg_3`: 3-sample moving average velocity.
7. `hour`: Hour of day ($0 \le h \le 23$).
8. `day_of_week`: Day of week ($1 = \text{Sun}, 7 = \text{Sat}$).
9. `is_weekend`: Binary weekend flag ($1/0$).
10. `is_peak_hour`: Commuting peak hour flag ($1$ if Hour $\in [8..10, 17..20]$ else $0$).
11. `avg_temperature`: Ambient temperature (°C).
12. `avg_humidity`: Humidity percentage.
13. `avg_aqi`: Air Quality Index ($1 \le \text{AQI} \le 5$).

### Target Variable $Y$
- `target_speed_30m`: Traffic velocity at timestamp $t+30\text{m}$ (shifted per location group to ensure **zero target data leakage**).

---

## 🔬 3. Validation Strategy & Benchmark Metrics

### Time-Aware Validation Method
Models are evaluated using chronological time-series splitting (oldest 80% train, newest 20% test) to prevent look-ahead bias.

### Benchmark Results (Target: Traffic Speed $t+30\text{m}$)

| Model Algorithm | MAE (km/h) | RMSE (km/h) | $R^2$ Score | MAPE (%) | Status |
|---|---|---|---|---|---|
| **Baseline (Persistence $y_{t+30\text{m}} = x_t$)** | 4.82 km/h | 6.14 km/h | 0.5820 | 18.4% | Benchmark Baseline |
| **Random Forest Regressor (100 Trees)** | **2.12 km/h** | **2.95 km/h** | **0.8946** | **9.2%** | **Production Selected** |
| **XGBoost Regressor (120 Estimators)** | 2.24 km/h | 3.08 km/h | 0.8810 | 9.8% | Production Alternative |

---

## 🚨 4. Limitations & Known Biases

1. **Extreme Event Bias**: Major unannounced road closures or severe flooding during monsoon season may cause temporary over-prediction until stream processors detect the speed drop anomaly.
2. **Geographical Scope**: Trained specifically on Mumbai urban corridors; requires recalibration before deployment in other metropolitan cities.

---

## 🔄 5. Automated Retraining Strategy

- **Trigger Schedule**: Automated nightly retraining triggered at 02:00 UTC via PySpark Gold Feature Mart pipeline execution.
- **Model Registry**: Models meeting $R^2 \ge 0.85$ and $\text{RMSE} \le 3.5$ km/h are automatically promoted to `models/mumbai_traffic_speed_rf.joblib`.
