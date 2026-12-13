# Technical design

## Model grain and relationships

The order table counts orders once. An order passes only if every line was timely and complete. The line table measures quantities and item completeness. Joining these two tables before counting orders would give multi-item orders extra weight.

| Table | One row per | Filtered by |
|---|---|---|
| fact_orders_aggregate | Order | Customer, date |
| fact_order_lines | Order and product | Customer, date, product |
| risk_queue | August order | Customer, date |
| dim_targets_orders | Location | Customer |
| Allocation | Product and budget share | Its own product and budget fields |

The 13-table model has eight one-way relationships. Timing, Supply, Capacity and Metrics provide independent selections. The measures table stores 56 definitions. The model builder writes compressed snapshots into Power Query, which decodes the data, sets types and normalizes category names. The static report definitions remain editable independently.

## MySQL Workbench

Use MySQL 8.0 or later. Use a fresh instance or an instance with no schema named `atliq_review`. Run the complete generated `mysql/setup.sql` once. It creates seven tables, inserts the dataset and August rankings, and creates six views. If the schema already exists, stop and use a clean instance. The setup never drops a database. Run [queries.sql](../mysql/queries.sql) after setup. [views.sql](../mysql/views.sql) refreshes only view definitions.

| Queries | Output |
|---|---|
| 1 to 4 | Order rates, line rates, exclusive failures and mismatch count |
| 5 to 8 | Capacity, top three locations per city, monthly change using LAG and product gaps |
| 9 to 12 | Cumulative shortage contribution, order lateness, allocation at 20% and trailing seven-day OTIF |

Query 10 uses the latest line on each order. The delay CSV counts individual lines. Query 12 sums successes and orders separately over a full window. The complete calendar check makes seven consecutive rows equal seven days.

## Predictive validation

The positive label is one minus the order on-time flag. Training expands from March through the day preceding a seven-day exclusion window. For August this leaves 25,433 training orders through 24 July and 5,100 test orders. All training outcomes must be observed before each cutoff. June and July provide earlier comparisons. The 2022 sample informed model development. Confirm performance on a future period before using the ranking operationally.

The baseline is the historical late rate for the customer ID, with the global mean for unseen IDs. Logistic regression one-hot encodes the customer, number of lines and promised lead days. Histogram gradient boosting adds booking weekday and total requested quantity. It uses 75 iterations, learning rate 0.08, up to nine leaves, minimum 60 samples per leaf and seed 23. Differences reflect both features and algorithm. The August comparison is descriptive.

All features must be available at booking. Each ranking sorts the daily batch by descending score then ascending order ID. The daily limit cannot exceed the available orders. The generated queue stores logistic scores as `risk`, historical rates as `baseline` and boosting scores as `boosting`. Use the corresponding ranks. Never expose the observed `late` flag as a feature. Calibration data groups probabilities by tenths. Precision divides correct late flags by reviews. Recall divides by all late orders.

## Inventory and recovery

The allocation process gives each product a budget equal to its observed missing units times the chosen percentage, rounded down. Under each policy the cumulative sum of missing units must stay within the product budget. Oldest first sorts by order date and order ID. The smallest-first method maximizes the count of completed lines when each unit has equal cost within a product. It cannot determine optimal stock levels or cost savings without inventory history, replenishment times and unit economics.

For recovery fractions a and b, expected additional complete and timely orders are `7539a + 9522b + 5460ab` for the full sample. The last term assumes independent fixes. The dashboard recalculates counts within the selected slice. Existing successful orders remain successful by assumption.
