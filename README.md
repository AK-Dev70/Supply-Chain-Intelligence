# Supply Chain Intelligence

**Project owner** [Aniket Kumar Shaw](https://www.linkedin.com/in/aniket-kumar-shaw07)

**AtliQ Mart** · Predictive delivery analytics and operational optimization · Gujarat, India

Only **29.02%** of orders arrived on time and in full, even though customers received **96.59%** of the units they ordered. This project investigates that gap and tests how a dispatch team could prioritize a limited number of daily reviews.

**[Open the live dashboard](https://ak-dev70.github.io/Supply-Chain-Intelligence/)** · [Executive slides](report/Executive_Review.pptx) · [Slides as PDF](report/Executive_Review.pdf) · [Analytical report](report/Supply_Chain_Analysis.pdf) · [Power BI setup](docs/PowerBI.md)

[![Web dashboard showing delivery performance across three cities](assets/overview.png)](https://ak-dev70.github.io/Supply-Chain-Intelligence/)

*Select the preview to explore the interactive web dashboard. For offline use, open `site/index.html` from a downloaded copy of the project.*

## Findings

| Decision | Evidence | Proposed action |
|---|---|---|
| Which accounts need dispatch review? | Acclaimed Stores, Lotus Mart and Coolblue placed 9,497 orders. Each had an on-time rate below 30%. | Match order cutoffs with carrier pickup scans. |
| Which products need an audit? | Three milk products account for 128,892 of 457,779 missing units. | Reconcile physical counts, stock movements and pick lists. |
| Which orders should dispatchers review? | At 20 reviews a day, gradient boosting flagged 451 late August orders. History flagged 428 and logistic regression flagged 409. | Compare the ranking against usual handling in a controlled trial. |
| Could extra stock improve fill? | In a simulation, the same 91,548 extra units completed 8,167 lines when filling small gaps first and 3,903 when filling oldest orders first. | Check waiting time and customer commitments before changing priorities. |

The historical sample covers **31,729 orders, 57,096 lines, 35 customer locations and 18 products** from 1 March to 30 August 2022. A few deliveries occurred in September. There is no live company connection. Correct predictions do not measure prevented delays, and the allocation exercise assumes units are available across the full period.

## Explore the project

1. Open [site/index.html](site/index.html) in a browser. No installation, login or network connection is needed. Choose a city, compare the August rankings at 20 and 100 reviews, then move both recovery sliders. Export CSV saves the first table in the current view.
2. Open the [Power BI project](PowerBI/AtliQ.pbip) with its model and report folders together. The local bundle contains the model. **For a GitHub checkout, rebuild first** using the instructions below. Refresh in Power BI Desktop and run the [DAX check](docs/SmokeTest.dax).
3. For SQL, run the generated setup script in MySQL Workbench on a fresh schema. Then run [12 analysis queries](mysql/queries.sql). See [the technical guide](docs/Technical.md) for details.

| Dashboard area | What to examine |
|---|---|
| [Overview](assets/overview.png) and [Customers](assets/customers.png) | Compare customer commitments with actual performance. |
| [Trends](assets/trends.png) and [Products](assets/products.png) | Compare daily performance and product shortages. |
| [Failures](assets/failures.png) | Partition orders into four non-overlapping outcomes. |
| [Risk](assets/risk.png) | Compare three daily rankings at seven capacities. |
| [What if](assets/scenario.png) and [Allocation](assets/allocation.png) | Simulate independent fixes and limited extra supply. |
| [Guide](assets/guide.png) | Review denominators, filters and assumptions. |

All linked screenshots show the web edition. The Power BI edition uses native visuals and 56 DAX measures across nine pages. Static model and report checks passed. Refresh, DAX execution and rendering in Windows Power BI Desktop remain to be confirmed. No verified PBIX is included.

## Reproduce locally

Use Python 3.12. Close Power BI Desktop and save any edits to the model elsewhere before rebuilding. The pipeline replaces generated outputs including the embedded model. Use the six original CSVs under [data](data/README.md). The GitHub package excludes the raw inputs, generated SQL inserts, order-level scores and embedded data model. The web dashboard, aggregate results and documents work immediately.

Run the following in PowerShell from the project root. The optional download command verifies file hashes and skips matching local inputs. Use it only if you can use the upstream data.

```powershell
py -3.12 tools/fetch_inputs.py
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe rebuild.py
```

On Windows, [start_windows.cmd](tools/start_windows.cmd) opens an existing model or builds one when the six inputs and Python 3.12 are available. The [testing guide](docs/Validation.md) explains automated checks and the outstanding Desktop steps.

## Project structure

| Folder | Contents |
|---|---|
| [PowerBI](PowerBI) | PBIP project, report definitions, theme and semantic model metadata |
| [analysis](analysis) | Input reconciliation, time-based backtests, simulations, SQL generation, model builder and HTML template |
| [mysql](mysql) | Six views and SQL analysis using window functions and common table expressions |
| [results](results) | [Data checks](results/validation.json), [backtests](results/backtest.csv), [capacity](results/capacity.csv), [calibration](results/calibration.csv) and scenario tables |
| [tests](tests) | Release, embedded model and browser regression tests |
| [docs](docs) | [DAX reference](docs/Measures.dax), [development journal](docs/Journal.md), [interview guide](docs/Interview.md) and [publishing guide](docs/Publishing.md) |

## Credits and license

This portfolio adaptation builds on [Rishab Arya’s FMCG Supply Chain Dashboard](https://github.com/Rishabharya810/FMCG-Supply-Chain-Dashboard/tree/dae5cd59f7e28e9ed2d68e09218ddc51050b60d6). It retains the original 19 measures, parts of the report configuration and the [MIT notice](LICENSE). The redesigned report adds 37 measures, SQL reconciliation, predictive backtests, scenario tools and an offline dashboard. Development and documentation used AI assistance.

The scenario and historical dataset come from **Codebasics Resume Project Challenge 2**. The upstream software license and the terms for third-party data are distinct. Review the data terms before distributing source records.
