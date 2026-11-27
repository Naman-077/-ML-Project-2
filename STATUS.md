# Project status

- [x] Replaced annual target with monthly DPIIT data and genuine quarterly aggregation
- [x] Aggregated to Indian financial-year quarters (45 complete observations)
- [x] Added lagged exchange-rate and dated policy-regime predictors
- [x] Used chronological 70/30 train/test split
- [x] Selected regularisation with expanding-window CV inside training only
- [x] Compared Linear, Ridge, Lasso, polynomial-Ridge, persistence and seasonal-naive models
- [x] Generated test predictions, metrics, figures and journal-format PDF
- [x] Verified PDF renders across all five pages

**Final selected model:** Ridge Regression (alpha 100)  
**Final chronological test R-squared:** +0.1 (one decimal; unrounded +0.0891)  
**Interpretation:** positive but modest; not high forecasting accuracy.

Important: monthly source values are transcribed from DPIIT's official PDF statement. Their sum differs from the PDF's separately reported cumulative total by INR 8 crore (about 0.0002%), consistent with whole-crore rounding in the displayed monthly rows; this is disclosed in `docs/DATA_SOURCES_AND_LIMITATIONS.md` and `results/data_quality_checks.json`.
