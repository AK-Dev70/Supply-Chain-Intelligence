# Power BI Desktop handoff

## First launch on Windows

1. Extract the entire project to a short local path, for example `C:\BI\SupplyChain`. Keep the two folders next to the PBIP file. Install a current [Power BI Desktop](https://www.microsoft.com/en-us/download/details.aspx?id=58494).
2. Check that `PowerBI/AtliQ.SemanticModel/model.bim` exists. If it is absent, follow the [rebuild instructions](../README.md#reproduce-locally). The model uses TMSL. Back up changes before running the generator.
3. Open `PowerBI/AtliQ.pbip`. If there is no file association, open `PowerBI/AtliQ.Report/definition.pbir` from Desktop. If your version lists Power BI projects or enhanced report format as preview options, enable them in Options and restart.
4. Select **Home → Refresh**. The default import uses compressed CSV snapshots in Power Query. There is no local data cache in the project. The first refresh populates it without a MySQL server.
5. In DAX Query View paste the full [test query](SmokeTest.dax) and run it. Compare all 13 results to the expected values in the file. Rate values use decimal fractions.
6. Use the page tabs or Ctrl+click the page navigator in edit mode. Follow the checks below. Save a separate local PBIX with **File → Save As** and select Power BI Desktop format. Reopen that copy and verify the totals before sharing it.
7. If you export a PDF, inspect scrolling tables and slicer states. Capture genuine Power BI screenshots only after rendering. A PBIX or exported data can include source rows. Keep the cache and PBIX out of the public repository.

## Acceptance checklist

| View | Action and expected result |
|---|---|
| Overview | Clear filters. Expect 31,729 orders, OTIF 29.02%, weighted target 65.10% and a signed gap of −36.08 points. Vadodara gives 27.78% OTIF. |
| Customers | Clear filters. Acclaimed Stores has the largest gap in expected order count, about 1,486. |
| Trends | Choose OTIF. The equal-location target is 65.91%. Switch to LIFR and VOFR. Targets are intentionally blank for those two. |
| Products | Select Dairy. Missing units should total 360,470. |
| Failures | Expect 9,208 passes, 7,539 late only, 9,522 short only and 5,460 both. |
| Risk | At 20 daily reviews expect 600 reviews and 451 boosting hits. At 100 expect 2,963 reviews and 1,761 hits. |
| What if | With timing 20% and supply 30%, expect 43.81%. Both 0% gives 29.02%. Both 100% gives 100%. |
| Allocation | With 20% expect 91,548 units, 8,167 smallest first and 3,903 oldest first. |
| Guide | Check readable text and navigation back to Overview. |

Power BI filters are page-specific. The web edition carries filters where applicable. Trends in Power BI uses the 19 original measures with equal-location targets. The web edition uses order-weighted targets. The Guide and web Trends explain which measure applies.

## Optional MySQL source

First run the local schema setup described in [Technical.md](Technical.md). Install the [compatible MySQL provider](https://learn.microsoft.com/en-us/power-query/connectors/mysql-database). Close Desktop and run `.\.venv\Scripts\python.exe analysis/model.py --mysql localhost` from the root. Reopen and refresh. Supply credentials through Desktop. Review the generated SELECT statements before allowing native queries. The seven database tables replace the embedded business data. Allocation remains a precomputed scenario. Rerun the model generator without the MySQL flag to restore the embedded version.

A refresh does not retrain Python models. This project targets the fixed 2022 case. Live data would require a new training schedule, source mappings and updated checks.

[Microsoft project documentation](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) · [Semantic model folder](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset)
