"""Daily service, SKU exceptions and a constrained line recovery experiment."""

import pandas as pd
from inputs import OUT, check


def prepare(tables):
    c, p, d, t, o, l = tables.values()
    x = l.merge(p, validate="many_to_one").merge(c, validate="many_to_one")
    x.category = x.category.str.title()
    x["missing"] = x.order_qty - x.delivery_qty
    x["delay"] = (x.actual_delivery_date - x.agreed_delivery_date).dt.days.clip(lower=0)
    x["month"] = x.order_placement_date.dt.strftime("%Y-%m")
    z = o.merge(c).merge(t)
    z["month"] = z.order_placement_date.dt.strftime("%Y-%m")
    z["late_only"] = z.in_full - z.otif
    z["short_only"] = z.on_time - z.otif
    z["both"] = 1 - z.on_time - z.in_full + z.otif
    z["target"] = z.otif_target / 100
    for keys, name in [
        (["city", "customer_id", "customer_name", "month"], "accounts"),
        (["city", "order_placement_date"], "daily"),
    ]:
        a = (
            z.groupby(keys)
            .agg(
                orders=("order_id", "size"),
                passed=("otif", "sum"),
                late=("late_only", "sum"),
                short=("short_only", "sum"),
                both=("both", "sum"),
                plan=("target", "sum"),
            )
            .reset_index()
        )
        a.plan = a.plan.round(2)
        check(name + " coverage", a.orders.sum() == len(o))
        a.to_csv(OUT / (name + ".csv"), index=False)
    sku = (
        x.groupby(["city", "month", "category", "product_name"])
        .agg(
            lines=("order_id", "size"),
            filled=("in_full", "sum"),
            qty=("order_qty", "sum"),
            missing=("missing", "sum"),
            late_lines=("on_time", lambda v: len(v) - v.sum()),
        )
        .reset_index()
    )
    sku.to_csv(OUT / "products.csv", index=False)
    sums = (
        sku.groupby("product_name")[["lines", "filled", "qty", "missing", "late_lines"]]
        .sum()
        .sort_values("missing", ascending=False)
    )
    sums["cumulative_short_share"] = sums.missing.cumsum() / sums.missing.sum()
    sums.to_csv(OUT / "sku_priority.csv")
    x.groupby("delay").size().rename("lines").to_csv(OUT / "delay.csv")
    # Each extra unit can only fill the same SKU. Compare equal budgets at each SKU.
    rows = []
    for key, g in x[x.missing > 0].groupby("product_name"):
        g = g.sort_values(["order_placement_date", "order_id"])
        for share in (0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100):
            budget = int(g.missing.sum() * share // 100)
            small = g.missing.sort_values().cumsum()
            a = int((small <= budget).sum())
            b = int((g.missing.cumsum() <= budget).sum())
            rows.append([key, share, budget, a, b])
    k = pd.DataFrame(
        rows, columns=["product", "budget_pct", "units", "smallest_gap", "oldest_first"]
    )
    k.to_csv(OUT / "allocation.csv", index=False)
    totals = k.groupby("budget_pct").sum(numeric_only=True)
    totals.to_csv(OUT / "allocation_total.csv")
    check(
        "allocation bounds",
        (k.smallest_gap >= k.oldest_first).all()
        and totals.loc[100, "smallest_gap"] == (l.in_full == 0).sum(),
    )
    check(
        "units accounted for", sku.missing.sum() == (l.order_qty - l.delivery_qty).sum()
    )
    check(
        "order outcomes partition",
        (a1 := z[["late_only", "short_only", "both", "otif"]]).sum(axis=1).eq(1).all()
        and a1.min().min() == 0,
    )
