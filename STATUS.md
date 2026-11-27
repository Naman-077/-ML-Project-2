# Project status

- [x] Replaced the annual-only pilot with monthly DPIIT source observations and genuine quarterly aggregation.
- [x] Aggregated 135 monthly observations into 45 complete Indian financial quarters.
- [x] Added lagged exchange-rate and dated policy-regime predictors.
- [x] Used a chronological 28/13 train/test split among 41 usable observations.
- [x] Selected regularisation with expanding-window cross-validation inside training only.
- [x] Compared Linear, Ridge, Lasso, polynomial-Ridge, persistence and seasonal-naive models.
- [x] Added monthly and quarterly datasets, Python analysis script, notebook, metrics, predictions, quality checks and methodology documentation.
- [x] Added the short communication PDF, LaTeX source and all three SVG chart figures under report/figures/ for inline GitHub display..

**Final selected model:** Ridge Regression (alpha = 100)  
**Chronological test R²:** 0.1 when rounded to one decimal (unrounded: 0.0891).  
**Interpretation:** positive but modest; not high forecasting accuracy.

The sum of displayed monthly source values differs from the separately published cumulative total by INR 8 crore (about 0.0002%), consistent with rounding in the displayed monthly rows. See docs/DATA_SOURCES_AND_LIMITATIONS.md and results/data_quality_checks.json.

The supplementary sector-wise cumulative Excel workbook is not included; it was supplementary reference material and was not used as a quarterly target.
