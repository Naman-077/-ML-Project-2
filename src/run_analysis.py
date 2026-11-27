"""Quarterly FDI equity forecast analysis for Problem 71 / Allocation Serial No. 72.

Source series: DPIIT, monthly and route-wise FDI equity inflow, Oct-2014 to Dec-2025.
The monthly values are summed into Indian financial quarters. The official conversion
rate is averaged within each quarter. Only lagged predictors are used for one-quarter-
ahead forecasts. The final hold-out is chronological (latest 30% of usable quarters).
"""
from __future__ import annotations
from pathlib import Path
import json
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.base import clone
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import StandardScaler, PolynomialFeatures
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.model_selection import TimeSeriesSplit, GridSearchCV
from sklearn.metrics import (mean_squared_error, mean_absolute_error,
                             mean_absolute_percentage_error, r2_score)

ROOT = Path(__file__).resolve().parents[1]
DATA, RESULTS = ROOT / "data", ROOT / "results"
FIGURES = ROOT / "report" / "figures"
for folder in (RESULTS, FIGURES):
    folder.mkdir(parents=True, exist_ok=True)

SOURCE_URL = "https://www.dpiit.gov.in/static/uploads/2026/04/6ccfc96c34d2eafca90cd491e2ec0b4a.pdf"
POLICY_URL = "https://www.dpiit.gov.in/static/uploads/2025/07/e6c4b62b2af92e19a3ffd3092dd2902b.pdf"
TARGET = "fdi_equity_inflow_inr_crore"


def fiscal_period(dt: pd.Timestamp):
    fy_start = dt.year if dt.month >= 4 else dt.year - 1
    q = ((dt.month - 4) % 12) // 3 + 1
    return f"FY{fy_start}-{str(fy_start + 1)[-2:]}", q


def build_quarters() -> pd.DataFrame:
    monthly = pd.read_csv(DATA / "dpiit_monthly_fdi_raw.csv", parse_dates=["month"])
    required = {"month", "fx_inr_per_usd", TARGET}
    if not required.issubset(monthly.columns):
        raise ValueError(f"Missing source columns: {sorted(required - set(monthly.columns))}")
    monthly = monthly.sort_values("month").reset_index(drop=True)
    expected = pd.Series(pd.date_range(monthly.month.min(), monthly.month.max(), freq="MS"), name="month")
    if monthly.month.duplicated().any() or not monthly.month.reset_index(drop=True).equals(expected):
        raise ValueError("Monthly data must have unique, consecutive month starts")
    if monthly[list(required)].isna().any().any():
        raise ValueError("Missing observations in the monthly source data")
    monthly[["fiscal_year", "fiscal_quarter"]] = monthly.month.apply(
        lambda d: pd.Series(fiscal_period(d)))
    monthly["fiscal_quarter"] = monthly["fiscal_quarter"].astype(int)
    q = (monthly.groupby(["fiscal_year", "fiscal_quarter"], as_index=False)
         .agg(quarter_start=("month", "min"), quarter_end=("month", "max"),
              months_in_quarter=("month", "count"),
              fdi_equity_inflow_inr_crore=(TARGET, "sum"),
              fx_inr_per_usd_avg=("fx_inr_per_usd", "mean")))
    if not (q.months_in_quarter == 3).all():
        raise ValueError("Incomplete quarter found; no imputation or interpolation performed")
    q["quarter"] = q.fiscal_year + " Q" + q.fiscal_quarter.astype(str)
    # Policy dummy: Press Note No. 3 (2020 Series) was dated 17-Apr-2020.
    # The rule is treated as an ongoing post-event regime, not a causal effect.
    q["pn3_policy_active"] = (q.quarter_start >= pd.Timestamp("2020-04-01")).astype(int)
    q["sin_quarter"] = np.sin(2 * np.pi * (q.fiscal_quarter - 1) / 4)
    q["cos_quarter"] = np.cos(2 * np.pi * (q.fiscal_quarter - 1) / 4)
    q["fdi_lag1"] = q[TARGET].shift(1)
    q["fdi_lag4"] = q[TARGET].shift(4)
    q["fx_lag1"] = q.fx_inr_per_usd_avg.shift(1)
    q["fx_lag2"] = q.fx_inr_per_usd_avg.shift(2)
    q["pn3_policy_lag1"] = q.pn3_policy_active.shift(1)
    q["quarter_index"] = np.arange(len(q))
    q.to_csv(DATA / "quarterly_fdi_equity_inflows.csv", index=False, float_format="%.6f")
    monthly.to_csv(DATA / "dpiit_monthly_fdi_clean.csv", index=False, float_format="%.6f")

    # Reproducible audit of the transcription and aggregation. The official PDF
    # separately reports INR 4,053,468 crore for the full period; displayed
    # monthly rows sum to INR 4,053,460 crore, a small rounding difference.
    published_total = 4053468.0
    monthly_total = float(monthly[TARGET].sum())
    difference = monthly_total - published_total
    checks = {
        "source": "DPIIT Table No. 17(a), October 2014 to December 2025",
        "monthly_rows": int(len(monthly)),
        "first_month": monthly.month.min().strftime("%Y-%m-%d"),
        "last_month": monthly.month.max().strftime("%Y-%m-%d"),
        "monthly_sequence_has_no_gaps": bool(monthly.month.reset_index(drop=True).equals(expected)),
        "duplicate_months": int(monthly.month.duplicated().sum()),
        "monthly_sum_inr_crore": monthly_total,
        "official_published_cumulative_inr_crore": published_total,
        "difference_due_to_monthly_display_rounding_inr_crore": difference,
        "difference_percent_of_published_cumulative": float(difference / published_total * 100),
        "complete_quarters": int(len(q)),
        "all_quarters_have_three_months": bool((q.months_in_quarter == 3).all()),
        "quarterly_sum_equals_monthly_sum": bool(np.isclose(q[TARGET].sum(), monthly_total)),
        "quarterly_start": str(q.iloc[0].quarter),
        "quarterly_end": str(q.iloc[-1].quarter),
        "monthly_fx_range_inr_per_usd": [float(monthly.fx_inr_per_usd.min()), float(monthly.fx_inr_per_usd.max())],
    }
    if checks["monthly_rows"] != 135 or checks["complete_quarters"] != 45:
        raise ValueError("Unexpected source coverage: expected 135 months and 45 full quarters")
    if checks["duplicate_months"] or not checks["monthly_sequence_has_no_gaps"]:
        raise ValueError("Monthly source validation failed")
    if not checks["all_quarters_have_three_months"] or not checks["quarterly_sum_equals_monthly_sum"]:
        raise ValueError("Quarterly aggregation validation failed")
    (RESULTS / "data_quality_checks.json").write_text(json.dumps(checks, indent=2))
    return q


def metrics(y_true, y_pred):
    return {
        "RMSE_INR_crore": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "MAE_INR_crore": float(mean_absolute_error(y_true, y_pred)),
        "MAPE_percent": float(mean_absolute_percentage_error(y_true, y_pred) * 100),
        "R2": float(r2_score(y_true, y_pred)),
    }


def baseline_cv_rmse(y: pd.Series, lag_values: pd.Series, splitter) -> float:
    scores = []
    # Use the lag as the one-step forecast in each validation fold.
    for _, va in splitter.split(y):
        scores.append(np.sqrt(mean_squared_error(y.iloc[va], lag_values.iloc[va])))
    return float(np.mean(scores))


def run_models(q: pd.DataFrame):
    features = ["fdi_lag1", "fdi_lag4", "fx_lag1", "fx_lag2",
                "pn3_policy_lag1", "sin_quarter", "cos_quarter"]
    d = q.dropna(subset=features + [TARGET]).reset_index(drop=True)
    X, y = d[features].astype(float), d[TARGET].astype(float)
    split = int(len(d) * 0.70)
    X_train, X_test = X.iloc[:split], X.iloc[split:]
    y_train, y_test = y.iloc[:split], y.iloc[split:]
    dates = d.loc[split:, ["quarter", "quarter_start"]].reset_index(drop=True)
    if len(X_train) < 20 or len(X_test) < 10:
        raise ValueError("Chronological split produced too few observations")

    # Expanding-window CV is performed only within the first 70% of the series.
    cv = TimeSeriesSplit(n_splits=4)
    candidate_models = {
        "Linear regression with lags": (
            make_pipeline(StandardScaler(), LinearRegression()), {}),
        "Ridge regression": (
            make_pipeline(StandardScaler(), Ridge()),
            {"ridge__alpha": [0.1, 1, 10, 30, 100, 300, 1000]}),
        "Lasso regression": (
            make_pipeline(StandardScaler(), Lasso(max_iter=100000)),
            {"lasso__alpha": [0.01, 0.1, 1, 10, 100]}),
        "Polynomial degree 2 + Ridge": (
            Pipeline([("poly", PolynomialFeatures(degree=2, include_bias=False)),
                      ("scale", StandardScaler()), ("ridge", Ridge())]),
            {"ridge__alpha": [10, 30, 100, 300, 1000]}),
    }
    fitted, rows, cv_predictions = {}, [], {}
    for name, (pipe, grid) in candidate_models.items():
        if grid:
            search = GridSearchCV(pipe, grid, cv=cv,
                                  scoring="neg_root_mean_squared_error", n_jobs=None)
            search.fit(X_train, y_train)
            estimator, cv_rmse, best_params = search.best_estimator_, -float(search.best_score_), search.best_params_
        else:
            cv_scores = []
            for tr, va in cv.split(X_train):
                model = clone(pipe).fit(X_train.iloc[tr], y_train.iloc[tr])
                cv_scores.append(np.sqrt(mean_squared_error(y_train.iloc[va], model.predict(X_train.iloc[va]))))
            estimator = clone(pipe).fit(X_train, y_train)
            cv_rmse, best_params = float(np.mean(cv_scores)), {}
        fitted[name] = estimator
        pred = estimator.predict(X_test)
        rows.append({"Model": name, "Forward_CV_RMSE_INR_crore": cv_rmse,
                     "Selected_parameters": json.dumps(best_params, sort_keys=True), **metrics(y_test, pred)})
        cv_predictions[name] = pred

    # Baselines: last quarter and same quarter previous year.
    for name, col in [("Persistence baseline", "fdi_lag1"), ("Seasonal naive baseline", "fdi_lag4")]:
        # CV predictions are formed only where the lag is present, with the same
        # expanding validation folds as the ML models.
        cv_rmse = baseline_cv_rmse(y_train.reset_index(drop=True),
                                   d.loc[:split - 1, col].reset_index(drop=True), cv)
        pred = X_test[col].to_numpy(dtype=float)
        rows.append({"Model": name, "Forward_CV_RMSE_INR_crore": cv_rmse,
                     "Selected_parameters": f"{{'forecast':'{col}'}}", **metrics(y_test, pred)})
        cv_predictions[name] = pred

    comparison = pd.DataFrame(rows).sort_values("Forward_CV_RMSE_INR_crore").reset_index(drop=True)
    comparison.to_csv(RESULTS / "model_metrics.csv", index=False, float_format="%.6f")
    # Select based only on training-window forward CV RMSE.
    selected_name = str(comparison.iloc[0]["Model"])
    if selected_name not in fitted:
        # A baseline can win CV; it remains the selected production forecast.
        selected_pred = cv_predictions[selected_name]
    else:
        selected_pred = fitted[selected_name].predict(X_test)
    pred = dates.copy()
    pred["actual_fdi_inr_crore"] = y_test.to_numpy()
    pred["forecast_fdi_inr_crore"] = selected_pred
    pred["selected_model"] = selected_name
    pred["persistence_forecast_inr_crore"] = X_test["fdi_lag1"].to_numpy()
    pred["seasonal_naive_forecast_inr_crore"] = X_test["fdi_lag4"].to_numpy()
    pred.to_csv(RESULTS / "test_predictions.csv", index=False, float_format="%.6f")
    allp = dates.copy(); allp["actual_fdi_inr_crore"] = y_test.to_numpy()
    for name, arr in cv_predictions.items():
        allp[name] = arr
    allp.to_csv(RESULTS / "all_model_test_predictions.csv", index=False, float_format="%.6f")

    summary = {
        "project_allocation_serial_no": 72,
        "problem_no": 71,
        "monthly_observations": int(len(pd.read_csv(DATA / "dpiit_monthly_fdi_clean.csv"))),
        "quarterly_observations": int(len(q)),
        "usable_modeling_observations": int(len(d)),
        "train_observations": int(len(X_train)),
        "test_observations": int(len(X_test)),
        "train_first_quarter": str(d.iloc[0].quarter),
        "train_last_quarter": str(d.iloc[split - 1].quarter),
        "test_first_quarter": str(d.iloc[split].quarter),
        "test_last_quarter": str(d.iloc[-1].quarter),
        "selected_model_by_training_only_forward_cv": selected_name,
        "selected_test_metrics": metrics(y_test, selected_pred),
        "data_source": SOURCE_URL,
        "policy_source": POLICY_URL,
        "policy_dummy": "Post-17-Apr-2020 Press Note No. 3 regime, lagged one quarter; not a causal estimate.",
        "r2_interpretation": "R2 is not restricted to [0,1]; the reported value is the untouched chronological test-set result.",
    }
    (RESULTS / "analysis_summary.json").write_text(json.dumps(summary, indent=2))
    return d, X_train, X_test, y_train, y_test, comparison, selected_name, selected_pred, pred


def create_figures(q, predictions, comparison):
    plt.figure(figsize=(10, 4.8))
    plt.plot(q.quarter, q[TARGET], marker="o", linewidth=1.5)
    plt.title("India quarterly FDI equity inflows (DPIIT)")
    plt.xlabel("Indian financial quarter"); plt.ylabel("FDI equity inflow (INR crore)")
    plt.xticks(np.arange(0, len(q), 4), q.quarter.iloc[::4], rotation=45, ha="right")
    plt.grid(alpha=0.25); plt.tight_layout()
    plt.savefig(FIGURES / "quarterly_fdi_trend.png", dpi=180); plt.close()

    plt.figure(figsize=(10, 4.8))
    plt.plot(predictions.quarter, predictions.actual_fdi_inr_crore, marker="o", label="Observed")
    plt.plot(predictions.quarter, predictions.forecast_fdi_inr_crore, marker="s", linestyle="--", label="Selected forecast")
    plt.plot(predictions.quarter, predictions.persistence_forecast_inr_crore, marker="x", linestyle=":", label="Persistence baseline")
    plt.plot(predictions.quarter, predictions.seasonal_naive_forecast_inr_crore, marker="^", linestyle="-.", label="Seasonal naive baseline")
    plt.title("Observed and one-quarter-ahead forecasts: chronological test set")
    plt.xlabel("Indian financial quarter"); plt.ylabel("FDI equity inflow (INR crore)")
    plt.xticks(rotation=45, ha="right"); plt.legend(fontsize=8); plt.grid(alpha=0.25); plt.tight_layout()
    plt.savefig(FIGURES / "quarterly_test_forecasts.png", dpi=180); plt.close()

    m = comparison.sort_values("RMSE_INR_crore")
    plt.figure(figsize=(9, 4.8)); plt.barh(m.Model, m.RMSE_INR_crore); plt.gca().invert_yaxis()
    plt.title("Model comparison on the final chronological test set")
    plt.xlabel("RMSE (INR crore; lower is better)"); plt.tight_layout()
    plt.savefig(FIGURES / "quarterly_model_comparison.png", dpi=180); plt.close()


def main():
    q = build_quarters()
    d, Xtr, Xte, ytr, yte, comparison, selected_name, selected_pred, predictions = run_models(q)
    create_figures(q, predictions, comparison)
    summary = json.loads((RESULTS / "analysis_summary.json").read_text())
    print(json.dumps(summary, indent=2))
    print("\nMODEL COMPARISON\n" + comparison.to_string(index=False))

if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=FutureWarning)
    main()