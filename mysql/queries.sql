USE atliq_review;
-- Keep order and line denominators separate.
SELECT COUNT(*) AS orders, AVG(on_time) AS ot, AVG(in_full) AS if_rate, AVG(otif) AS otif, AVG(target) AS weighted_target FROM v_service;
SELECT COUNT(*) AS order_lines, AVG(in_full) AS lifr, SUM(delivery_qty)/SUM(order_qty) AS vofr, SUM(order_qty-delivery_qty) AS units_short FROM fact_order_lines;
SELECT failure,COUNT(*) AS orders FROM v_service GROUP BY failure;
SELECT COUNT(*) AS mismatches FROM v_reconciliation;
SELECT * FROM v_capacity ORDER BY daily_slots;
-- Rank locations by the number of additional successful orders needed.
WITH priorities AS (SELECT *, DENSE_RANK() OVER (PARTITION BY city ORDER BY gap_orders DESC) AS city_rank FROM v_customer)
SELECT * FROM priorities WHERE city_rank<=3 ORDER BY city,city_rank;
WITH m AS (SELECT DATE_FORMAT(order_placement_date,'%Y-%m') AS period, AVG(otif) AS otif FROM v_service GROUP BY period)
SELECT *, ROUND(100*(otif-LAG(otif) OVER (ORDER BY period)),2) AS change_points FROM m ORDER BY period;
SELECT p.category,p.product_name, SUM(l.order_qty-l.delivery_qty) AS short_units,AVG(l.in_full) AS lifr FROM fact_order_lines l JOIN dim_products p USING(product_id) GROUP BY p.category,p.product_name ORDER BY short_units DESC;
-- Cumulative contribution to unfilled units across products.
SELECT product_name,missing,ROUND(SUM(missing) OVER (ORDER BY missing DESC,product_id ROWS UNBOUNDED PRECEDING)/SUM(missing) OVER (),6) AS share_to_date FROM v_product ORDER BY missing DESC,product_id;
-- The latest line determines the delay for the entire order.
SELECT days_late,COUNT(*) AS orders,SUM(missing) AS missing FROM v_delay GROUP BY days_late ORDER BY days_late;
-- Equal per-product unit budgets. Both policies stop when the next line will not fit.
WITH gaps AS (SELECT product_id,order_id,order_placement_date,order_qty-delivery_qty AS gap_qty FROM fact_order_lines WHERE delivery_qty<order_qty),
r AS (SELECT *,FLOOR(SUM(gap_qty) OVER (PARTITION BY product_id)*0.20) AS budget,
SUM(gap_qty) OVER (PARTITION BY product_id ORDER BY gap_qty,order_id ROWS UNBOUNDED PRECEDING) AS small_used,
SUM(gap_qty) OVER (PARTITION BY product_id ORDER BY order_placement_date,order_id ROWS UNBOUNDED PRECEDING) AS fifo_used FROM gaps)
SELECT SUM(small_used<=budget) AS smallest_gap,SUM(fifo_used<=budget) AS oldest_first FROM r;
-- Use a ratio of rolling sums to weight each order equally over seven days.
WITH d AS (SELECT order_placement_date AS day_start,COUNT(*) AS orders,SUM(otif) AS passes FROM v_service GROUP BY order_placement_date),
r AS (SELECT day_start,SUM(passes) OVER w / SUM(orders) OVER w AS trailing_otif,COUNT(*) OVER w AS n FROM d WINDOW w AS (ORDER BY day_start ROWS BETWEEN 6 PRECEDING AND CURRENT ROW))
SELECT day_start,trailing_otif FROM r WHERE n=7 ORDER BY day_start;
