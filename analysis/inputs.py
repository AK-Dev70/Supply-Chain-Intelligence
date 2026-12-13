"""Normalize the six challenge files and reconcile order outcomes."""

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)
checks = {}


def check(name, condition):
    checks[name] = bool(condition)
    if not condition:
        raise ValueError(name)


def read(name):
    return pd.read_csv(ROOT / "data" / f"{name}.csv")


def load():
    c, p, d, t, o, l = map(
        read,
        [
            "dim_customers",
            "dim_products",
            "dim_date",
            "dim_targets_orders",
            "fact_orders_aggregate",
            "fact_order_lines",
        ],
    )
    t.columns = t.columns.str.rstrip("%")
    l.columns = l.columns.str.lower().str.replace(" ", "_")
    for df in (o, d, l):
        for key in df.columns:
            if "date" in key or key == "mmm_yy":
                df[key] = pd.to_datetime(
                    df[key], format="%A, %B %d, %Y" if df is l else "%d-%b-%y"
                )
    check("complete input", all(not df.isna().any().any() for df in (c, p, d, t, o, l)))
    check(
        "primary keys",
        all(
            a.is_unique
            for a in (c.customer_id, t.customer_id, d.date, p.product_id, o.order_id)
        )
        and not l.duplicated(["order_id", "product_id"]).any(),
    )
    check(
        "customer coverage",
        set(c.customer_id)
        == set(t.customer_id)
        == set(o.customer_id)
        == set(l.customer_id),
    )
    check("product coverage", l.product_id.isin(p.product_id).all())
    check(
        "placement calendar",
        set(d.date) == set(o.order_placement_date)
        and d.date.nunique() == (d.date.max() - d.date.min()).days + 1,
    )
    check(
        "quantity bounds",
        (
            (l.order_qty > 0) & (l.delivery_qty >= 0) & (l.delivery_qty <= l.order_qty)
        ).all(),
    )
    check(
        "date order",
        (
            (l.order_placement_date <= l.agreed_delivery_date)
            & (l.order_placement_date <= l.actual_delivery_date)
        ).all(),
    )
    check(
        "targets in percent",
        t.iloc[:, 1:].apply(lambda s: s.between(0, 100)).all().all(),
    )
    check(
        "line timeliness",
        (l.on_time == (l.actual_delivery_date <= l.agreed_delivery_date)).all(),
    )
    check("line fill", (l.in_full == (l.delivery_qty == l.order_qty)).all())
    check("line OTIF", (l.on_time_in_full == l.in_full * l.on_time).all())
    g = l.groupby("order_id")
    check(
        "common order fields",
        g[["customer_id", "order_placement_date", "agreed_delivery_date"]]
        .nunique()
        .eq(1)
        .all()
        .all(),
    )
    agg = g.agg(
        customer_id=("customer_id", "first"),
        order_placement_date=("order_placement_date", "first"),
        on_time=("on_time", "min"),
        in_full=("in_full", "min"),
        otif=("on_time_in_full", "min"),
    )
    check("order rollup", agg.equals(o.set_index("order_id").sort_index()))
    return dict(
        dim_customers=c,
        dim_products=p,
        dim_date=d,
        dim_targets_orders=t,
        fact_orders_aggregate=o,
        fact_order_lines=l,
    )
