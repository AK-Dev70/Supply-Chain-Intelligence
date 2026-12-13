"""Reconcile the challenge inputs, diagnose service failures and backtest a daily queue."""

from inputs import ROOT, OUT, check, checks, load
import json, hashlib
import pandas as pd
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss


def queue(z):
    # Scores use only booking-time predictors. Actual completion is used only for training eligibility.
    cutoff = pd.Timestamp("2022-08-01")
    train = z[z.order_placement_date < cutoff - pd.Timedelta(days=7)].copy()
    check("training outcomes available", train.complete.max() < cutoff)
    test = z[z.order_placement_date >= cutoff].copy()
    check("unseen orders", not set(train.order_id) & set(test.order_id))

    def features(df):
        return pd.get_dummies(
            df[["customer_id", "lines", "lead_days"]].astype(str), dtype=float
        )

    X = features(train)
    model = LogisticRegression(C=1, max_iter=1000).fit(X, 1 - train.on_time)
    test["risk"] = model.predict_proba(
        features(test).reindex(columns=X.columns, fill_value=0)
    )[:, 1]
    test["baseline"] = test.customer_id.map(
        1 - train.groupby("customer_id").on_time.mean()
    ).fillna(1 - train.on_time.mean())
    test["late"] = 1 - test.on_time
    results = {}
    for score in ["baseline", "risk"]:
        test = test.sort_values(
            ["order_placement_date", score, "order_id"], ascending=[True, False, True]
        )
        test[score + "_rank"] = test.groupby("order_placement_date").cumcount() + 1
        results[score] = {
            "auc": roc_auc_score(test.late, test[score]),
            "brier": brier_score_loss(test.late, test[score]),
        }
    test = test[
        [
            "order_id",
            "order_placement_date",
            "customer_id",
            "lead_days",
            "lines",
            "risk",
            "risk_rank",
            "baseline",
            "baseline_rank",
            "late",
        ]
    ]
    test.to_csv(OUT / "queue.csv", index=False, float_format="%.9f")
    pd.DataFrame({"feature": X.columns, "log_odds_coefficient": model.coef_[0]}).to_csv(
        OUT / "coefficients.csv", index=False
    )
    results.update(
        train_orders=len(train),
        test_orders=len(test),
        late_orders=int(test.late.sum()),
        intercept=model.intercept_[0],
        days=test.order_placement_date.nunique(),
    )
    rows = []
    for cap in [5, 10, 20, 30, 50, 75, 100]:
        f = test[test.risk_rank <= cap]
        b = test[test.baseline_rank <= cap]
        rows.append(
            [
                cap,
                len(f),
                f.late.sum(),
                b.late.sum(),
                f.late.mean(),
                b.late.mean(),
                f.late.sum() / test.late.sum(),
            ]
        )
    pd.DataFrame(
        rows,
        columns=[
            "daily_slots",
            "reviewed",
            "model_hits",
            "baseline_hits",
            "precision",
            "baseline_precision",
            "recall",
        ],
    ).to_csv(OUT / "capacity.csv", index=False)
    return results


def run():
    import operations, challenger

    tables = load()
    operations.prepare(tables)
    c, p, d, t, o, l = tables.values()
    z = (
        o.merge(c)
        .merge(t)
        .merge(
            l.groupby("order_id").agg(
                lines=("product_id", "size"),
                due=("agreed_delivery_date", "first"),
                complete=("actual_delivery_date", "max"),
            ),
            on="order_id",
        )
    )
    z = z.merge(l.groupby("order_id").order_qty.sum().rename("qty"), on="order_id")
    z["lead_days"] = (z.due - z.order_placement_date).dt.days
    z["failure"] = np.select(
        [z.otif.eq(1), z.on_time.eq(1), z.in_full.eq(1)],
        ["Passed", "Short only", "Late only"],
        "Both",
    )
    check("join preserves orders", len(z) == len(o))
    for key in ["customer_name", "city", "lines", "lead_days"]:
        summary = z.groupby(key).agg(
            orders=("order_id", "size"),
            ot=("on_time", "mean"),
            if_rate=("in_full", "mean"),
            otif=("otif", "mean"),
            target=("otif_target", "mean"),
        )
        summary.target /= 100
        summary["gap_orders"] = (summary.target - summary.otif) * summary.orders
        summary.sort_values("gap_orders", ascending=False).to_csv(OUT / (key + ".csv"))
    kpi = {
        "orders": len(o),
        "lines": len(l),
        "ot": o.on_time.mean(),
        "if": o.in_full.mean(),
        "otif": o.otif.mean(),
        "lifr": l.in_full.mean(),
        "vofr": l.delivery_qty.sum() / l.order_qty.sum(),
        "target": t.otif_target.mean() / 100,
        "weighted_target": z.otif_target.mean() / 100,
        "short_units": int((l.order_qty - l.delivery_qty).sum()),
        "failure": z.failure.value_counts().to_dict(),
    }
    sc = []
    for delay in range(0, 101, 10):
        for stock in range(0, 101, 10):
            f = kpi["failure"]
            gain = (
                f["Late only"] * delay / 100
                + f["Short only"] * stock / 100
                + f["Both"] * delay * stock / 10000
            )
            sc.append([delay, stock, gain, kpi["otif"] + gain / len(z)])
    pd.DataFrame(
        sc,
        columns=[
            "late_fix_pct",
            "short_fix_pct",
            "expected_additional_passes",
            "simulated_otif",
        ],
    ).to_csv(OUT / "scenarios.csv", index=False)
    results = {
        "kpis": kpi,
        "model": queue(z),
        "checks": checks,
        "source_sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted((ROOT / "data").glob("*.csv"))
        },
    }
    challenger.evaluate(z)
    results["model"]["boosting"] = (
        pd.read_csv(OUT / "backtest.csv")
        .iloc[-1][["auc", "avg_precision", "brier", "hits20", "hits100"]]
        .to_dict()
    )
    (OUT / "validation.json").write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    run()
