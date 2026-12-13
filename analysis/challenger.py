"""Time-ordered comparisons. Compare three daily rankings using a seven-day training gap."""

import pandas as pd
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss, average_precision_score
from threadpoolctl import threadpool_limits
from inputs import OUT, check


def evaluate(z):
    rows = []
    bins = []
    scores = []
    with threadpool_limits(limits=1):
        for month in (6, 7, 8):
            cut = pd.Timestamp(2022, month, 1)
            tr = z[z.order_placement_date < cut - pd.Timedelta(days=7)]
            te = z[z.order_placement_date.dt.month == month].copy()
            check(
                "training closed " + str(month),
                tr.complete.max() < cut and not set(te.order_id) & set(tr.order_id),
            )

            def design(d):
                return pd.get_dummies(
                    d[["customer_id", "lines", "lead_days"]].astype(str), dtype=float
                )

            X = design(tr)
            X2 = design(te).reindex(columns=X.columns, fill_value=0)
            y = 1 - tr.on_time
            te["actual"] = 1 - te.on_time
            te["history"] = te.customer_id.map(
                1 - tr.groupby("customer_id").on_time.mean()
            ).fillna(y.mean())
            te["logistic"] = (
                LogisticRegression(max_iter=1000).fit(X, y).predict_proba(X2)[:, 1]
            )
            for df, mat in [(tr, X), (te, X2)]:
                mat["weekday"] = df.order_placement_date.dt.weekday
                mat["qty"] = df.qty
            te["boosting"] = (
                HistGradientBoostingClassifier(
                    max_iter=75,
                    max_leaf_nodes=9,
                    min_samples_leaf=60,
                    learning_rate=0.08,
                    random_state=23,
                    early_stopping=False,
                )
                .fit(X, y)
                .predict_proba(X2)[:, 1]
            )
            for name in ["history", "logistic", "boosting"]:
                a = te.sort_values(
                    ["order_placement_date", name, "order_id"],
                    ascending=[True, False, True],
                )
                rank = a.groupby("order_placement_date").cumcount() + 1
                v = a.actual
                prob = a[name]
                rows.append(
                    [
                        month,
                        name,
                        len(tr),
                        len(a),
                        int(v.sum()),
                        roc_auc_score(v, prob),
                        average_precision_score(v, prob),
                        brier_score_loss(v, prob),
                        int(v[rank <= 20].sum()),
                        int(v[rank <= 100].sum()),
                    ]
                )
                for j, b in a.groupby((prob * 10).astype(int).clip(0, 9)):
                    bins.append(
                        [month, name, j / 10, len(b), b[name].mean(), b.actual.mean()]
                    )
            scores.append(
                te[
                    [
                        "order_id",
                        "order_placement_date",
                        "history",
                        "logistic",
                        "boosting",
                        "actual",
                    ]
                ]
            )
    pd.DataFrame(
        rows,
        columns=[
            "month",
            "method",
            "train",
            "orders",
            "late",
            "auc",
            "avg_precision",
            "brier",
            "hits20",
            "hits100",
        ],
    ).to_csv(OUT / "backtest.csv", index=False, float_format="%.6f")
    pd.DataFrame(
        bins,
        columns=[
            "month",
            "method",
            "bin_start",
            "orders",
            "mean_score",
            "observed_rate",
        ],
    ).to_csv(OUT / "calibration.csv", index=False, float_format="%.6f")
    q = pd.read_csv(OUT / "queue.csv")
    s = scores[-1].merge(q, on="order_id", validate="one_to_one")
    check(
        "independent August scores",
        len(s) == len(q) and np.allclose(s.logistic, s.risk, atol=1e-7),
    )
    s[["order_id", "boosting"]].to_csv(OUT / "challenger_scores.csv", index=False)
    q = q.merge(s[["order_id", "boosting"]], validate="one_to_one")
    q = q.sort_values(
        ["order_placement_date", "boosting", "order_id"], ascending=[True, False, True]
    )
    q["boost_rank"] = q.groupby("order_placement_date").cumcount() + 1
    q.to_csv(OUT / "queue.csv", index=False, float_format="%.9f")
    a = pd.read_csv(OUT / "capacity.csv")
    a["boost_hits"] = [
        int(q.loc[q.boost_rank <= v, "late"].sum()) for v in a.daily_slots
    ]
    a["boost_precision"] = a.boost_hits / a.reviewed
    a["boost_recall"] = a.boost_hits / q.late.sum()
    a.to_csv(OUT / "capacity.csv", index=False)
    check(
        "queue ranking",
        a.loc[a.daily_slots == 20, "boost_hits"].item() == rows[-1][-2]
        and a.loc[a.daily_slots == 100, "boost_hits"].item() == rows[-1][-1],
    )
