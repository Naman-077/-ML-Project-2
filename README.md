# Quarterly FDI Equity Inflow Forecasting in India

**Project Allocation Serial No.: 72 | Problem No.: 71**  
**Student:** Naman Bansal | **University Roll No.:** 24020570065  
**Course:** Machine Learning, B.Sc. (Hons.) Computer Science, University of Delhi  
**Article type:** Short Communication

## Project result

This revised project replaces the earlier annual-only pilot with a genuine quarterly target series constructed from DPIIT's official monthly FDI equity inflow table (October 2014-December 2025).

- 135 monthly rows -> 45 complete Indian financial quarters.
- Target: quarterly FDI equity inflow in INR crore.
- Predictors: previous-quarter FDI, same-quarter-previous-year FDI, lagged exchange-rate averages, a lagged Press Note 3 policy-regime flag, and known quarter-of-year seasonality terms.
- Time split: first 70% of usable observations for training and the final 30% for testing (28 train / 13 test).
- Model selection: four expanding-window `TimeSeriesSplit` folds, using training data only.
- Selected model: Ridge Regression, alpha=100.

| Metric | Final test value |
|---|---:|
| RMSE | 24,643.43 INR crore |
| MAE | 21,116.42 INR crore |
| MAPE | 21.18% |
| R-squared | **0.1** (unrounded: 0.0891) |

The R-squared is positive but low. The report displays it to one decimal place (0.1); the machine-readable results retain the unrounded value 0.0891315. It indicates a modest improvement over the test-mean benchmark, not high accuracy. Negative R-squared values for other models are retained honestly. R-squared can be negative and is not mathematically restricted to 0-1.

## Project structure

- `data/dpiit_monthly_fdi_raw.csv` - monthly values transcribed from the official DPIIT statement.
- `data/dpiit_monthly_fdi_clean.csv` - validated monthly data used by the script.
- `data/quarterly_fdi_equity_inflows.csv` - 45 financial-quarter observations and lag features.
- `data/user_supplied_sector_cumulative_fdi.xls` - original supplementary spreadsheet (not used as a quarterly target).
- `src/run_analysis.py` - builds quarters, fits models, evaluates them and creates figures.
- `results/model_metrics.csv` - training-CV and final-test metrics.
- `results/test_predictions.csv` - selected-model predictions for the held-out quarters.
- `results/all_model_test_predictions.csv` - predictions from all evaluated models and baselines.
- `results/analysis_summary.json` - machine-readable experiment summary.
- `results/data_quality_checks.json` - monthly and quarterly source validation.
- `report/FDI_Quarterly_Short_Communication.pdf` - final journal-format report.
- `report/FDI_Quarterly_Short_Communication.tex` - editable LaTeX source.
- `report/figures/` - all report figures.
- `notebooks/01_quarterly_fdi_analysis.ipynb` - notebook walkthrough.

## Reproduce the analysis

```bash
python -m pip install -r requirements.txt
python src/run_analysis.py
```

The analysis script regenerates the cleaned monthly file, quarterly file, metrics, predictions, JSON summary and report figures. The PDF is built from the LaTeX source in `report/` using `pdflatex` (run twice for references/floats).

## Data sources

1. DPIIT Table No. 17(a), month-wise and route-wise FDI equity inflow, October 2014-December 2025: <https://www.dpiit.gov.in/static/uploads/2026/04/6ccfc96c34d2eafca90cd491e2ec0b4a.pdf>
2. DPIIT Press Note No. 3 (2020 Series), 17 April 2020: <https://www.dpiit.gov.in/static/uploads/2025/07/e6c4b62b2af92e19a3ffd3092dd2902b.pdf>
3. Dataful metadata record for DPIIT's month-wise FDI equity series: <https://dataful.in/datasets/18635/>
4. RBI Database on Indian Economy: <https://data.rbi.org.in/>

See `docs/DATA_SOURCES_AND_LIMITATIONS.md` for source definitions, reconciliation and limitations.
