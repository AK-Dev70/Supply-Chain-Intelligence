"""Build the import model with portable, compressed CSV snapshots or MySQL queries."""

import inputs as run, json, zlib, base64, uuid, argparse
import pandas as pd
from pathlib import Path


def build(mysql=None):
    root = run.ROOT
    model = root / "PowerBI" / "AtliQ.SemanticModel"
    model.mkdir(exist_ok=True, parents=True)
    t = run.load()
    t["risk_queue"] = pd.read_csv(
        run.OUT / "queue.csv", parse_dates=["order_placement_date"]
    )
    remote = list(t)
    t["Allocation"] = pd.read_csv(run.OUT / "allocation.csv")
    t["Metrics"] = pd.DataFrame(
        {"Metric": ["OT %", "IF %", "OTIF %", "LIFR %", "VOFR %"]}
    )
    t["Measures table"] = pd.DataFrame({"Anchor": [1]})
    for name in ["Timing", "Supply"]:
        t[name] = pd.DataFrame({"Recovery": list(range(0, 101, 10))})
    t["Capacity"] = pd.DataFrame({"Slots": [5, 10, 20, 30, 50, 75, 100]})
    tables = []
    rels = []
    for name, df in t.items():
        cols = []
        types = []
        for k, v in df.dtypes.items():
            data, kind = {
                "M": ("dateTime", "type date"),
                "i": ("int64", "Int64.Type"),
                "O": ("string", "type text"),
                "f": ("double", "type number"),
            }[v.kind]
            col = dict(name=k, dataType=data, sourceColumn=k, summarizeBy="none")
            if k == "Anchor":
                col["isHidden"] = True
            if data == "dateTime":
                col["formatString"] = "MMM yyyy" if k == "mmm_yy" else "dd MMM yyyy"
                col["annotations"] = [
                    dict(name="UnderlyingDateTimeDataType", value="Date")
                ]
            if k in ["risk", "baseline", "boosting"]:
                col["formatString"] = "0.0%"
            cols.append(col)
            types.append('{"' + k + '", ' + kind + "}")
        if mysql and name in remote:
            if not all(ch.isalnum() or ch in ".:-_" for ch in mysql):
                raise ValueError("Use a host or host:port")
            expr = [
                "let",
                '    Raw = MySQL.Database("'
                + mysql
                + '", "atliq_review", [Query="SELECT * FROM `'
                + name
                + '`"]),',
            ]
        else:
            raw = df.to_csv(
                index=False,
                date_format="%Y-%m-%d",
                lineterminator="\n",
                float_format="%.9f",
            ).encode()
            b = base64.b64encode(zlib.compress(raw, 9)[2:-4]).decode()
            parts = [b[i : i + 16000] for i in range(0, len(b), 16000)]
            expr = (
                ["let", "    Packed = Text.Combine({"]
                + [
                    '        "' + s + '"' + ("," if i < len(parts) - 1 else "")
                    for i, s in enumerate(parts)
                ]
                + [
                    "    }),",
                    "    Bytes = Binary.Decompress(Binary.FromText(Packed, BinaryEncoding.Base64), Compression.Deflate),",
                    '    Raw = Table.PromoteHeaders(Csv.Document(Bytes, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]), [PromoteAllScalars=true]),',
                ]
            )
        expr += [
            "    Typed = Table.TransformColumnTypes(Raw, {"
            + ", ".join(types)
            + '}, "en-US")'
        ]
        if name == "dim_products":
            expr[-1] += ","
            expr += [
                '    Clean = Table.TransformColumns(Typed, {{"category", Text.Proper, type text}})',
                "in",
                "    Clean",
            ]
        else:
            expr += ["in", "    Typed"]
        tables.append(
            dict(
                name=name,
                columns=cols,
                partitions=[
                    dict(
                        name=name, mode="import", source=dict(type="m", expression=expr)
                    )
                ],
            )
        )
    for fact in [
        "fact_orders_aggregate",
        "fact_order_lines",
        "risk_queue",
        "dim_targets_orders",
    ]:
        for fk, dim, pk in [
            ("customer_id", "dim_customers", "customer_id"),
            ("order_placement_date", "dim_date", "date"),
            ("product_id", "dim_products", "product_id"),
        ]:
            if fk in t[fact]:
                rels.append(
                    dict(
                        name=str(uuid.uuid5(uuid.NAMESPACE_DNS, fact + fk)),
                        fromTable=fact,
                        fromColumn=fk,
                        toTable=dim,
                        toColumn=pk,
                        crossFilteringBehavior="oneDirection",
                    )
                )
    ms = []

    def measure(name, expr, fmt="#,0", folder="Service review"):
        m = dict(name=name, expression=expr.strip(), displayFolder=folder)
        if fmt:
            m["formatString"] = fmt
        ms.append(m)

    pct = "0.00%"
    for d in json.loads((root / "analysis/core.json").read_text(encoding="utf-8")):
        name = d["Name"]
        fmt = (
            None
            if name.endswith(("Color", "Title"))
            else (
                pct
                if "%" in name or name.startswith("Selected")
                else "0.0" if name.endswith("Gap") else "#,0"
            )
        )
        measure(name, d["Expression"], fmt, "Core KPIs")
    for name, cond in [
        ("Late only", "[on_time] = 0 && fact_orders_aggregate[in_full] = 1"),
        ("Short only", "[on_time] = 1 && fact_orders_aggregate[in_full] = 0"),
        ("Both failed", "[on_time] = 0 && fact_orders_aggregate[in_full] = 0"),
        ("Passed", "[otif] = 1"),
    ]:
        measure(
            name,
            "COALESCE(CALCULATE([Total Orders], fact_orders_aggregate" + cond + "), 0)",
        )
    measure(
        "Weighted target",
        "DIVIDE(SUMX(fact_orders_aggregate, LOOKUPVALUE(dim_targets_orders[otif_target], dim_targets_orders[customer_id], fact_orders_aggregate[customer_id])), 100 * [Total Orders])",
        pct,
    )
    measure(
        "Orders below plan", "[Total Orders] * [Weighted target] - [Passed]", "#,0.0"
    )
    measure(
        "Units short",
        "SUM(fact_order_lines[order_qty]) - SUM(fact_order_lines[delivery_qty])",
    )
    measure("Late fix", "DIVIDE(SELECTEDVALUE(Timing[Recovery],20),100)", pct)
    measure("Short fix", "DIVIDE(SELECTEDVALUE(Supply[Recovery],30),100)", pct)
    measure(
        "Extra passes",
        "[Late only]*[Late fix]+[Short only]*[Short fix]+[Both failed]*[Late fix]*[Short fix]",
        "#,0.0",
    )
    measure("Scenario OTIF", "DIVIDE([Passed]+[Extra passes],[Total Orders])", pct)
    measure("Change in points", "100*([Scenario OTIF]-[OTIF %])", "+0.0;-0.0;0.0")
    measure("Daily slots", "SELECTEDVALUE(Capacity[Slots],20)")
    for key, expr in [
        ("Reviewed", "COUNTROWS(risk_queue)"),
        ("Late found", "SUM(risk_queue[late])"),
        ("Baseline hits", "SUM(risk_queue[late])"),
    ]:
        col = "baseline_rank" if key == "Baseline hits" else "risk_rank"
        measure(
            key,
            "VAR N = [Daily slots] RETURN CALCULATE("
            + expr
            + ", KEEPFILTERS(risk_queue["
            + col
            + "] <= N))",
        )
    measure("Model precision", "DIVIDE([Late found],[Reviewed])", pct)
    measure("Rule precision", "DIVIDE([Baseline hits],[Reviewed])", pct)
    measure("Extra flags", "[Late found]-[Baseline hits]", "+#,0;-#,0;0")
    measure("Recall", "DIVIDE([Late found],SUM(risk_queue[late]))", pct)
    measure("In queue", "IF(MIN(risk_queue[risk_rank]) <= [Daily slots],1,0)")
    measure(
        "Boost hits",
        "VAR N = [Daily slots] RETURN CALCULATE(SUM(risk_queue[late]), KEEPFILTERS(risk_queue[boost_rank] <= N))",
    )
    measure("Boost precision", "DIVIDE([Boost hits],[Reviewed])", pct)
    measure("Boost recall", "DIVIDE([Boost hits],SUM(risk_queue[late]))", pct)
    measure("Gain vs history", "[Boost hits]-[Baseline hits]", "+#,0;-#,0;0")
    measure("Lines short", "[Total Order Lines] - SUM(fact_order_lines[in_full])")
    measure("Units ordered", "SUM(fact_order_lines[order_qty])")
    measure("Units delivered", "SUM(fact_order_lines[delivery_qty])")
    measure("Late lines", "[Total Order Lines] - SUM(fact_order_lines[on_time])")
    measure(
        "Mean days late",
        "AVERAGEX(FILTER(fact_order_lines,fact_order_lines[on_time]=0), DATEDIFF(fact_order_lines[agreed_delivery_date],fact_order_lines[actual_delivery_date],DAY))",
        "0.00",
    )
    measure("Target gap (pts)", "100*([OTIF %]-[Weighted target])", "+0.00;-0.00;0.00")
    measure(
        "Weekly OTIF",
        "CALCULATE([OTIF %],DATESINPERIOD(dim_date[date],MAX(dim_date[date]),-7,DAY))",
        pct,
    )
    measure(
        "SKU shortage share",
        "DIVIDE([Units short],CALCULATE([Units short],ALLSELECTED(dim_products[product_name])))",
        pct,
    )
    measure(
        "Line budget",
        "CALCULATE(SUM(Allocation[units]), Allocation[budget_pct]=SELECTEDVALUE(Allocation[budget_pct],20))",
    )
    measure(
        "Smallest first",
        "CALCULATE(SUM(Allocation[smallest_gap]), Allocation[budget_pct]=SELECTEDVALUE(Allocation[budget_pct],20))",
    )
    measure(
        "Oldest first",
        "CALCULATE(SUM(Allocation[oldest_first]), Allocation[budget_pct]=SELECTEDVALUE(Allocation[budget_pct],20))",
    )
    measure("Line advantage", "[Smallest first]-[Oldest first]")
    next(tb for tb in tables if tb["name"] == "Measures table")["measures"] = ms
    obj = dict(
        name="AtliQ",
        compatibilityLevel=1600,
        model=dict(
            culture="en-US",
            defaultPowerBIDataSourceVersion="powerBI_V3",
            sourceQueryCulture="en-US",
            dataAccessOptions={
                "legacyRedirects": True,
                "returnErrorValuesAsNull": False,
            },
            tables=tables,
            relationships=rels,
            annotations=[dict(name="__PBI_TimeIntelligenceEnabled", value="0")],
        ),
    )
    (model / "model.bim").write_text(
        json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (root / "docs/Measures.dax").write_text(
        "\n\n".join(m["name"] + " = " + m["expression"] for m in ms), encoding="utf-8"
    )
    print(len(ms), "measures,", len(tables), "tables,", len(rels), "relationships")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mysql",
        help="Optional MySQL host. Omitting this restores the embedded snapshot.",
    )
    build(parser.parse_args().mysql)
