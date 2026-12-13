USE atliq_review;
CREATE OR REPLACE SQL SECURITY INVOKER VIEW v_service AS
SELECT c.city,c.customer_name,o.customer_id,o.order_id,o.order_placement_date,o.on_time,o.in_full,o.otif,
       t.otif_target/100 AS target,
       CASE WHEN o.otif=1 THEN 'Passed' WHEN o.on_time=1 THEN 'Short only'
            WHEN o.in_full=1 THEN 'Late only' ELSE 'Both' END AS failure
FROM fact_orders_aggregate o JOIN dim_customers c USING(customer_id) JOIN dim_targets_orders t USING(customer_id);
CREATE OR REPLACE SQL SECURITY INVOKER VIEW v_customer AS
SELECT city,customer_name,customer_id, COUNT(*) AS orders, AVG(otif) AS otif_rate, AVG(target) AS weighted_target,
       SUM(target)-SUM(otif) AS gap_orders, SUM(failure='Short only') AS short_only, SUM(failure='Late only') AS late_only, SUM(failure='Both') AS both_failed
FROM v_service GROUP BY city,customer_name,customer_id;
CREATE OR REPLACE SQL SECURITY INVOKER VIEW v_reconciliation AS
SELECT o.order_id FROM fact_orders_aggregate o LEFT JOIN
(SELECT order_id,MIN(agreed_delivery_date>=actual_delivery_date) AS timely,MIN(delivery_qty=order_qty) AS complete_flag FROM fact_order_lines GROUP BY order_id) l USING(order_id)
WHERE l.timely IS NULL OR o.on_time<>l.timely OR o.in_full<>l.complete_flag OR o.otif<>l.timely*l.complete_flag;
CREATE OR REPLACE SQL SECURITY INVOKER VIEW v_capacity AS
SELECT c.daily_slots,COUNT(*) AS reviewed, SUM(q.late) AS model_hits, AVG(q.late) AS model_precision,
(SELECT SUM(b.late) FROM risk_queue b WHERE b.baseline_rank<=c.daily_slots) AS baseline_hits, (SELECT SUM(b.late) FROM risk_queue b WHERE b.boost_rank<=c.daily_slots) AS boost_hits
FROM (SELECT 5 daily_slots UNION ALL SELECT 10 UNION ALL SELECT 20 UNION ALL SELECT 30 UNION ALL SELECT 50 UNION ALL SELECT 75 UNION ALL SELECT 100) c
JOIN risk_queue q ON q.risk_rank<=c.daily_slots GROUP BY c.daily_slots;
CREATE OR REPLACE SQL SECURITY INVOKER VIEW v_product AS
SELECT p.product_id,p.product_name, LOWER(p.category) AS category,
COUNT(*) AS line_count, SUM(l.order_qty-l.delivery_qty) AS missing,
SUM(l.delivery_qty)/SUM(l.order_qty) AS volume_fill,
AVG(l.in_full) AS line_fill
FROM fact_order_lines l JOIN dim_products p USING(product_id) GROUP BY p.product_id,p.product_name,p.category;
CREATE OR REPLACE SQL SECURITY INVOKER VIEW v_delay AS
SELECT order_id,MAX(GREATEST(0,DATEDIFF(actual_delivery_date,agreed_delivery_date))) AS days_late,
SUM(order_qty-delivery_qty) AS missing FROM fact_order_lines GROUP BY order_id;
