"""Offline verification for the GitHub package. No raw order data required."""

import csv, json, zipfile, re
from pathlib import Path
from math import isclose

root = Path(__file__).resolve().parents[1]


def rows(name):
    with (root / "results" / f"{name}.csv").open(encoding="utf8") as f:
        return list(csv.DictReader(f))


data = json.loads((root / "results/validation.json").read_text())
assert all(data["checks"].values()) and len(data["checks"]) == 26
k = data["kpis"]
assert (
    k["orders"] == 31729
    and k["lines"] == 57096
    and sum(k["failure"].values()) == k["orders"]
)
for name in ("accounts", "daily"):
    a = rows(name)
    assert sum(int(r["orders"]) for r in a) == 31729
    assert sum(int(r["passed"]) for r in a) == 9208
    assert isclose(sum(float(r["plan"]) for r in a), 20656.22)
assert sum(int(r["missing"]) for r in rows("products")) == 457779
assert [int(r["boost_hits"]) for r in rows("capacity")] == [
    123,
    230,
    451,
    661,
    1050,
    1420,
    1761,
]
assert len(rows("backtest")) == 9
assert [
    int(rows("allocation_total")[2][k])
    for k in ("units", "smallest_gap", "oldest_first")
] == [91548, 8167, 3903]
for r in rows("scenarios"):
    a, b = float(r["late_fix_pct"]) / 100, float(r["short_fix_pct"]) / 100
    assert isclose(
        float(r["simulated_otif"]), (9208 + 7539 * a + 9522 * b + 5460 * a * b) / 31729
    )
assert len(rows("scenarios")) == 121
html = (root / "site/index.html").read_text(encoding="utf8")
assert (
    "__AGGREGATE_TABLES__" not in html
    and "order_id" not in html
    and "customer_id" not in html
)
assert (root / "LICENSE").read_text().startswith("MIT License")
with zipfile.ZipFile(root / "report/Executive_Review.pptx") as z:
    assert not z.testzip()
    assert (
        len([n for n in z.namelist() if re.fullmatch("ppt/slides/slide[0-9]+.xml", n)])
        == 12
    )
    for i in range(1, 13):
        b = z.read(f"ppt/notesSlides/notesSlide{i}.xml")
        assert b"Notes" in b and b"Sources" in b
for f in (root / "report").glob("*.pdf"):
    assert f.read_bytes().startswith(b"%PDF")
pages = root / "PowerBI/AtliQ.Report/definition/pages"
order = json.loads((pages / "pages.json").read_text())["pageOrder"]
assert len(set(order)) == 9
for uid in order:
    folder = pages / uid
    page = json.loads((folder / "page.json").read_text())
    boxes = []
    for v in folder.glob("visuals/*/visual.json"):
        obj = json.loads(v.read_text(encoding="utf8"))
        b = obj["position"]
        x, y = b["x"], b["y"]
        X, Y = x + b["width"], y + b["height"]
        assert 0 <= x < X <= page["width"] and 0 <= y < Y <= page["height"]
        for l, t, r, bottom in boxes:
            assert x >= r or l >= X or y >= bottom or t >= Y, (v, l, t)
        boxes.append((x, y, X, Y))
    assert len(boxes) >= 8
print(
    "Release checks passed for metrics, simulations, 9 page layouts, site and executive files."
)
