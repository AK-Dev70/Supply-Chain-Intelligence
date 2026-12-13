"""Create one self-contained UTF-8 script for MySQL Workbench. Assumes a new schema."""

import inputs as run
from pathlib import Path
import pandas as pd

base = run.ROOT / "mysql"
tables = run.load()
tables["risk_queue"] = pd.read_csv(
    run.OUT / "queue.csv", parse_dates=["order_placement_date"]
)
keys = [
    "customer_id",
    "product_id",
    "date",
    "customer_id",
    "order_id",
    "order_id,product_id",
    "order_id",
]


def literal(v):
    if isinstance(v, pd.Timestamp):
        return "'" + v.strftime("%Y-%m-%d") + "'"
    if isinstance(v, str):
        return "'" + v.replace("'", "''") + "'"
    return str(v)


with (base / "setup.sql").open("w", encoding="utf-8") as f:

    def emit(s):
        f.write(s + ";\n")

    emit("CREATE DATABASE atliq_review CHARACTER SET utf8mb4")
    emit("USE atliq_review")
    for (name, df), key in zip(tables.items(), keys):
        cols = [
            "`"
            + k
            + "` "
            + {"i": "INT", "O": "VARCHAR(90)", "M": "DATE", "f": "DOUBLE"}[v.kind]
            + " NOT NULL"
            for k, v in df.dtypes.items()
        ]
        cols += [
            "PRIMARY KEY (" + ",".join("`" + x + "`" for x in key.split(",")) + ")"
        ]
        if name in [
            "fact_orders_aggregate",
            "fact_order_lines",
            "dim_targets_orders",
            "risk_queue",
        ]:
            cols += ["FOREIGN KEY(customer_id) REFERENCES dim_customers(customer_id)"]
        if "order_placement_date" in df:
            cols += ["FOREIGN KEY(order_placement_date) REFERENCES dim_date(`date`)"]
        if name in ["fact_order_lines", "risk_queue"]:
            cols += ["FOREIGN KEY(order_id) REFERENCES fact_orders_aggregate(order_id)"]
        if name == "fact_order_lines":
            cols += ["FOREIGN KEY(product_id) REFERENCES dim_products(product_id)"]
        emit("CREATE TABLE " + name + " (" + ", ".join(cols) + ") ENGINE=InnoDB")
        emit("START TRANSACTION")
        for i in range(0, len(df), 100):
            emit(
                "INSERT INTO "
                + name
                + " VALUES "
                + ",".join(
                    "(" + ",".join(map(literal, row)) + ")"
                    for row in df.iloc[i : i + 100].itertuples(index=False, name=None)
                )
            )
        emit("COMMIT")
    f.write((base / "views.sql").read_text())
