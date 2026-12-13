# Interview walkthrough

## Business decision

An operations lead must decide which accounts to investigate first and how to allocate limited daily reviews. Start with Acclaimed Stores, Lotus Mart and Coolblue. Their on-time rates were close to 29%. Compare Elite Mart, where about 72% were on time but only 38% were in full. Ask dispatch teams about cutoffs and carrier pickups for the former. Ask warehouse teams for pick accuracy, inventory snapshots and substitutions for the latter. These are hypotheses to test. The dataset cannot identify a specific carrier or stockout as the cause.

## How can 96.59% of units be delivered but only 29.02% of orders pass?

The first rate divides 12,969,157 units delivered by 13,426,936 units ordered. Each missing unit matters proportionally. OTIF requires every line on an order to arrive in full and on time. If one of 100 units is missing from an otherwise timely single-line order, volume fill is 99% and that order fails both in-full and OTIF.

## What did the data audit establish?

All six source tables matched the original PBIX cache after type and header normalization and category capitalization. Recomputing each line’s status from dates and quantities and taking the minimum flag within each order reproduced every aggregate order. Joining facts directly would count multi-product orders more than once. Use the order table for OT, IF and OTIF and the line table for fill metrics.

## Why are there two targets?

The original DAX target measures follow the average of the 35 customer-location targets, 65.91%. The extension assigns each order its location target and averages over orders, yielding 65.10%. Equal weighting answers what an average location expects. Order weighting answers how many passes the actual mix implies. The difference from 29.02% is 36.08 percentage points on the order-weighted basis.

## Which problem is larger?

9,208 orders passed. Of the 22,521 misses, 9,522 were short only, 7,539 late only and 5,460 both. Solving timing alone could recover at most the 7,539 late-only failures if fulfilment stayed fixed. The dual failures require both changes. Product-level unit shortfalls and line fill answer different questions. AM Milk 100 had 44,211 units short. AM Butter 250 had a lower fill rate of about 63.5%.

## What does the simulation assume?

For late recovery probability a and short recovery probability b, estimated additional passes equal 7,539a + 9,522b + 5,460ab. The interaction term assumes independent success for the two actions. With a = 20% and b = 30%, the expected gain is 4,692 orders and OTIF reaches 43.81%. This is a sensitivity calculation. A pilot should measure actual effectiveness and costs.

## How did the delay model avoid leakage?

The model uses customer location ID, number of lines and agreed lead time, treated as categorical values. It assumes the complete order and promise are known at scoring. The target is one minus the order on-time flag. No delivered quantities, actual delivery dates, line outcomes or order outcomes enter the predictors. Training covered 25,433 orders through 24 July. The next seven days are excluded, and the code verifies all training outcomes were known by August. August has 5,100 test orders and 2,097 late orders. The case includes unusual relationships between basket size and timeliness. Do not assume these patterns transfer to another retailer.

## Why might a higher AUC lose?

The logistic model scored 0.787 ROC-AUC, compared with 0.687 for historical late rates by customer location. Its Brier score was also lower, 0.183 versus 0.203. AUC compares rankings across thresholds. The team reviews only the top part of each daily list. Using a limit of 20, the historical rule found 428 late orders and the model found 409. At 100, the model found 1,749 versus 1,493. The rule produces many ties. Both rankings use order ID to break ties, so test sensitivity to alternative tie-breaking. The simulation assumes the daily batch is available at ranking time. A streaming operation needs a separate evaluation.

## What would you recommend next?

Treat the observed capacity comparison as exploratory because the August capacity comparison covers one month. Select a capacity based on actual staffing. Retest on later data with confidence intervals by day. Compare the new policy against the simpler rule, then randomly assign eligible high-risk orders to review or standard handling. Measure delays, customer complaints, extra cost and unintended effects. A flagged late order is not a prevented delay. No realised savings are claimed.

## What changed with gradient boosting?

The boosted model adds total requested units and booking weekday. It can also capture interactions. At 20 reviews per day it identified 460, 446 and 451 late orders in June, July and August. The simple history rule found 428, 436 and 428 respectively. In August boosting scored 0.806 ROC AUC and 0.169 Brier. Because both the inputs and algorithm changed, a separate experiment using equal features would help isolate the source of the improvement.

## Why avoid calling the allocation result a stock recommendation?

The method gives each product the same fraction of its own missing units. At 20%, 91,548 units can complete 8,167 lines by prioritizing small gaps and 3,903 under oldest-first allocation. The comparison assumes a common pool across dates. Purchase costs, replenishment times and available stock are missing. The policy can also leave large orders waiting. The result is useful for designing a pilot.
