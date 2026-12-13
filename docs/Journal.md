# Development journal

| Stage | Decision | Reason |
|---|---|---|
| Source audit | Match the six files by SHA-256 and preserve the 19 upstream DAX expressions. | The results must remain comparable with the original case. |
| Reconciliation | Parse two date formats, normalize headers and compare each order with its lines. | One missing line can invalidate a complete order. |
| Model | Keep both equal-location and order-weighted targets. | Customer benchmarking and expected order counts use different denominators. |
| Report | Rebuild the eight existing pages in a common navy and teal theme, retaining the guide and adding Allocation as a ninth page. | A separate page distinguishes extra lines from extra successful orders. |
| SQL | Use one fresh schema, six views and twelve queries. | An independent calculation helps detect mistakes in the Python outputs. |
| Backtesting | Compare location history and logistic regression with a boosted model in three monthly tests. | Global ranking quality alone did not predict success at a daily review limit of 20. |
| Simulation | Compare equal unit budgets within each product. | Products cannot substitute for one another in the source data. |
| Delivery | Provide a self-contained web dashboard and a private local build with source records. | The public repository can demonstrate the analysis without shipping the raw CSVs or an embedded copy. |

## Open items

Verify Power Query, DAX and native rendering in Power BI Desktop using the [checklist](PowerBI.md). Capture Desktop screenshots there and keep the full PBIX private until sharing rights are clear. Run the GitHub workflows only in the intended repository after authorization.
