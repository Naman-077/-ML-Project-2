# Data sources, construction and limitations

## Primary target source

Department for Promotion of Industry and Internal Trade (DPIIT), Ministry of Commerce and Industry, Government of India, **Table No. 17(a): Month-wise & Route-wise FDI Equity Inflow Received During October 2014 to December 2025**.

Official PDF: <https://www.dpiit.gov.in/static/uploads/2026/04/6ccfc96c34d2eafca90cd491e2ec0b4a.pdf>

The statement gives the monthly conversion rate from INR to USD, equity inflow through Government route, Automatic route, Acquisition of shares, and Grand Total. Amounts are reported in INR crore with USD million equivalents. The source note states that figures are provisional and subject to notification by RBI in its monthly bulletin.

## Quarterly construction

- The monthly window contains 135 consecutive observations from October 2014 to December 2025.
- Each three-month Indian financial quarter is grouped as April-June (Q1), July-September (Q2), October-December (Q3), January-March (Q4).
- Quarterly FDI equity inflow is the **sum** of the three monthly Grand Total values in INR crore.
- Quarterly exchange rate is the **arithmetic mean** of the three monthly INR-per-USD conversion rates.
- This yields 45 complete quarters: FY2014-15 Q3 through FY2025-26 Q3.

### Source-total reconciliation

The 135 displayed monthly Grand Total amounts in the source transcription sum to INR **4,053,460 crore**. The DPIIT PDF reports a cumulative total of INR **4,053,468 crore** for October 2014-December 2025. The INR 8 crore difference (about 0.0002%) is consistent with the monthly table displaying rounded whole-crore amounts while the cumulative total is separately reported. The discrepancy is retained and disclosed rather than silently adjusted.

## Exchange-rate feature

The target is kept in INR crore (the native reported unit). The model uses the previous one or two quarter's average INR-per-USD rate. It does not use the exchange rate from the quarter being forecast. This avoids using information that would not yet be known at a one-quarter-ahead forecast origin and avoids using contemporaneous USD conversion as a mechanically related feature.

## Policy indicator

DPIIT Press Note No. 3 (2020 Series), dated 17 April 2020:
<https://www.dpiit.gov.in/static/uploads/2025/07/e6c4b62b2af92e19a3ffd3092dd2902b.pdf>

The note amended the FDI policy for investments from entities in countries sharing a land border with India, requiring the Government route in the stated circumstances. A post-event indicator is set from April 2020 onwards and lagged by one quarter in the forecasting features. This indicator marks a dated policy regime only; it is not a causal estimate of the policy's effect on total FDI.

## Additional dataset metadata

Dataful's catalogue record for the DPIIT month-wise dataset describes the original source as DPIIT and lists monthly granularity with separate rupee and USD values:
<https://dataful.in/datasets/18635/>

The model in this package uses the monthly rows transcribed from the linked official DPIIT Table 17(a) PDF, not the catalogue metadata preview.

## User-supplied sector spreadsheet

`data/user_supplied_sector_cumulative_fdi.xls` is retained as supplementary material. It contains cumulative sector-wise totals and does not provide quarter-stamped observations suitable for constructing a quarterly target series. It is therefore not merged into the forecasting dataset.

## Important limitations

1. The specific DPIIT route-wise table begins in October 2014. This study therefore uses 45 quarters, not a full 2000-onward quarterly series.
2. After lag feature construction, 41 observations remain; 28 are used for training and 13 for final testing.
3. DPIIT marks the underlying amounts provisional.
4. One simplified policy dummy cannot represent the full sequence of sector-specific FDI policy changes.
5. The model does not include external variables such as world risk sentiment, interest-rate spreads, GDP growth, or large transaction announcements.
6. The final positive test R-squared is small (0.1 when rounded to one decimal place; unrounded 0.0891); this should be interpreted as a modest improvement, not high forecast accuracy.