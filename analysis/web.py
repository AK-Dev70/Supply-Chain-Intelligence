"""Build a standalone file with aggregate data only."""

from inputs import ROOT, OUT
import json, pandas as pd

tables = {}
for key in (
    "accounts",
    "products",
    "daily",
    "capacity",
    "backtest",
    "allocation",
    "allocation_total",
):
    x = pd.read_csv(OUT / (key + ".csv"))
    if key == "accounts":
        x = (
            x.drop(columns=["customer_id"])
            .groupby(["city", "customer_name", "month"], as_index=False)
            .sum(numeric_only=True)
        )
    tables[key] = json.loads(x.to_json(orient="records"))
html = (ROOT / "analysis/dashboard.html").read_text(encoding="utf8")
(ROOT / "site").mkdir(exist_ok=True)
(ROOT / "site/index.html").write_text(
    html.replace(
        "__AGGREGATE_TABLES__",
        json.dumps(tables, separators=(",", ":")).replace("<", r"\u003c"),
    ),
    encoding="utf8",
)
