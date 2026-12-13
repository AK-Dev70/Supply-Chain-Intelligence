"""Check the local embedded model, source files and regenerated rankings."""

from pathlib import Path
import pandas as pd
import zlib, base64, io, hashlib, json, sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "analysis"))
import inputs

data = inputs.load()
val = json.loads((root / "results/validation.json").read_text())
for f, digest in val["source_sha256"].items():
    assert hashlib.sha256((root / "data" / f).read_bytes()).hexdigest() == digest
p = root / "PowerBI"
m = json.loads((p / "AtliQ.SemanticModel/model.bim").read_text(encoding="utf8"))[
    "model"
]
fields = {}
assert len(m["relationships"]) == 8
for t in m["tables"]:
    cols = [c["name"] for c in t["columns"]]
    fields[t["name"]] = set(cols + [a["name"] for a in t.get("measures", [])])
    e = t["partitions"][0]["source"]["expression"]
    packed = "".join(x.strip(' ",') for x in e[2 : e.index("    }),")])
    raw = zlib.decompress(base64.b64decode(packed), -15)
    src = pd.read_csv(io.BytesIO(raw))
    assert list(src) == cols
    if t["name"] in data:
        orig = (
            data[t["name"]]
            .to_csv(
                index=False,
                date_format="%Y-%m-%d",
                lineterminator="\n",
                float_format="%.9f",
            )
            .encode()
        )
        assert raw == orig
    if t["name"] == "risk_queue":
        q = src
        assert len(q) == 5100 and q.late.sum() == 2097
        for col, v in [("risk_rank", 409), ("baseline_rank", 428), ("boost_rank", 451)]:
            assert q.loc[q[col] <= 20, "late"].sum() == v
            for day, g in q.groupby("order_placement_date"):
                assert sorted(g[col]) == list(range(1, len(g) + 1))
    if t["name"] == "Measures table":
        assert len(t["measures"]) == 56
        ms = {o["name"]: o["expression"].strip() for o in t["measures"]}
        for s in json.loads((root / "analysis/core.json").read_text(encoding="utf8")):
            assert ms[s["Name"]] == s["Expression"].strip()


def check(v):
    if isinstance(v, list):
        for x in v:
            check(x)
    if isinstance(v, dict):
        if "Property" in v:
            tab = v.get("Expression", {}).get("SourceRef", {}).get("Entity")
            if tab:
                assert v["Property"] in fields[tab]
        for x in v.values():
            check(x)


for f in p.glob("*/definition/**/visual.json"):
    check(json.loads(f.read_text(encoding="utf8")))
print(
    "All embedded data tables decoded. Source files, model fields and August ranks passed."
)
