# Model card: quarterly India FDI equity inflow

## Intended use
An educational one-quarter-ahead regression exercise for the assigned Machine Learning application problem. It is not an investment recommendation, policy decision system, or production-grade FDI forecast.

## Target
Sum of monthly DPIIT Grand Total FDI equity inflows within each Indian financial quarter, INR crore.

## Predictors
- Previous quarter's FDI equity inflow.
- Same quarter of the previous financial year FDI inflow.
- Previous quarter's mean INR-per-USD conversion rate.
- Mean INR-per-USD conversion rate from two quarters earlier.
- Previous quarter's Press Note No. 3 post-event regime indicator.
- Sine and cosine encodings of the known financial quarter.

All value-based inputs are lagged to avoid using information from the forecast quarter.

## Model selection
Four syllabus-aligned regressors are compared. The selected estimator is Ridge Regression with alpha 100, chosen by minimum expanding-window cross-validation RMSE within the first 70% of usable observations.

## Evaluation
The final 30% of usable observations (13 quarters, FY2022-23 Q3 to FY2025-26 Q3) are kept as a chronological hold-out. Test results: RMSE 24,643.43 INR crore, MAE 21,116.42 INR crore, MAPE 21.18%, R-squared 0.1 when rounded to one decimal place (unrounded 0.0891).

## Known limitations
The test R-squared is low and the model under-predicts exceptional spikes. The dataset includes 45 quarters only; the policy indicator is simplified; DPIIT marks source figures provisional; macroeconomic and transaction-level predictors are omitted. Do not treat this output as a reliable standalone forecast.