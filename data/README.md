# Source data

The Codebasics Resume Project Challenge 2 dataset is available in the [upstream data directory](https://github.com/Rishabharya810/FMCG-Supply-Chain-Dashboard/tree/dae5cd59f7e28e9ed2d68e09218ddc51050b60d6/data). For a permitted local analysis, use the six files below without opening and resaving them in Excel. Keep the original names and bytes. The [manifest](../results/validation.json) records SHA-256 hashes.

| File | Rows | Grain |
|---|---:|---|
| dim_customers.csv | 35 | Customer location |
| dim_products.csv | 18 | Product |
| dim_date.csv | 183 | Calendar date |
| dim_targets_orders.csv | 35 | Location commitments |
| fact_orders_aggregate.csv | 31,729 | Order |
| fact_order_lines.csv | 57,096 | Order and product |

The full local package includes these files. The repository excludes them. From the project root, run `py -3.12 tools/fetch_inputs.py` to check existing files and retrieve missing ones from the pinned source. Alternatively, copy the six matching CSVs into this directory. If a download or hash check fails, check the source revision and keep the original line endings. The helper never replaces an existing file.
