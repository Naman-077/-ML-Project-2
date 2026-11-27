# Quarterly FDI Equity Inflow Forecasting in India

**Project Allocation Serial No.: 72 | Problem No.: 71**  
**Student:** Naman Bansal | **University Roll No.:** 24020570065  
**Course:** Machine Learning, B.Sc. (Hons.) Computer Science, University of Delhi

## Project objective

Forecast quarterly FDI equity inflows into India using past inflows, exchange-rate information and a dated policy-regime indicator. The task is a regression application that also discusses the limitations of forecasting volatile capital flows.

## Dataset and modelling design

- Source: DPIIT month-wise and route-wise FDI equity inflow statement, October 2014–December 2025.
- 135 monthly observations are aggregated into 45 complete Indian financial quarters.
- Quarterly FDI equity inflow is the sum of the three monthly inflows; the quarter's exchange-rate feature is the mean of the three monthly rates.
- Predictors include lagged FDI inflows, lagged exchange rates, a lagged post-Press Note No. 3 regime indicator, and known financial-quarter seasonality terms.
- 41 usable modelling observations: 28 training and 13 later test observations.
- Model selection uses expanding-window time-series cross-validation within the training period only.

## Final test result

The selected model is Ridge Regression (alpha = 100).

| Metric | Test result |
|---|---:|
| R² | **0.1** (unrounded: 0.0891) |
| RMSE | 24,643.43 INR crore |
| MAE | 21,116.42 INR crore |
| MAPE | 21.18% |

The positive R² is modest; it should not be described as high predictive accuracy. This is an educational forecasting exercise, not a production forecast or causal estimate.

## Repository contents

```text
data/
  dpiit_monthly_fdi_raw.csv
  dpiit_monthly_fdi_clean.csv
  quarterly_fdi_equity_inflows.csv
src/
  run_analysis.py
notebooks/
  01_quarterly_fdi_analysis.ipynb
results/
  model_metrics.csv
  test_predictions.csv
  all_model_test_predictions.csv
  analysis_summary.json
  data_quality_checks.json
docs/
  DATA_SOURCES_AND_LIMITATIONS.md
  MODEL_CARD.md
report/
  FDI_Quarterly_Short_Communication.pdf
  FDI_Quarterly_Short_Communication.tex
  figures/
    quarterly_fdi_trend.svg
    quarterly_model_comparison.svg
    quarterly_test_forecasts.svg
PROBLEM.md
STATUS.md
requirements.txt
```

The report PDF is also retained at the repository root for convenience: [open PDF](FDI_Quarterly_FDI_Forecasting_Problem_71_Serial_72.pdf).

## Figures

### Quarterly FDI trend
![Quarterly FDI equity inflows in India](report/figures/quarterly_fdi_trend.svg)

### Test RMSE comparison
![Model comparison on the chronological test set](report/figures/quarterly_model_comparison.svg)

### Observed versus forecast values
![Observed and forecast FDI equity inflows](report/figures/quarterly_test_forecasts.svg)

## Reproduce the analysis

From the repository root:

```bash
pip install -r requirements.txt
python src/run_analysis.py
```

The script writes model metrics, forecasts, data-quality checks and report figures to the project folders. The three repository preview charts are stored as SVG so GitHub can display them inline. The checked-in TeX source uses the same SVG figures; to rebuild the PDF, install Inkscape and run `pdflatex -shell-escape FDI_Quarterly_Short_Communication.tex` from the `report/` directory (run twice for references and figure placement). The supplementary sector-wise cumulative workbook is reference material; it is not used as a quarterly time series and is not included in this repository version.

## Data provenance and limitations

Read [DATA_SOURCES_AND_LIMITATIONS.md](docs/DATA_SOURCES_AND_LIMITATIONS.md) and [MODEL_CARD.md](docs/MODEL_CARD.md) before interpreting the outputs. The 135 displayed monthly values sum to INR 4,053,460 crore, INR 8 crore below the separately published cumulative total; the tiny difference (about 0.0002%) is disclosed as a display-rounding discrepancy.
