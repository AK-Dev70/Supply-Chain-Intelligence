"""Optional download of the six inputs from the pinned upstream revision."""

import hashlib
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://raw.githubusercontent.com/Rishabharya810/FMCG-Supply-Chain-Dashboard/dae5cd59f7e28e9ed2d68e09218ddc51050b60d6/data/"
expected = json.loads((ROOT / "results/validation.json").read_text())["source_sha256"]
assert len(expected) == 6
pending = {}
for name, sha in expected.items():
    if not name.endswith(".csv") or Path(name).name != name:
        raise ValueError(name)
    f = ROOT / "data" / name
    if f.exists():
        data = f.read_bytes()
    else:
        print("Downloading", name)
        with urllib.request.urlopen(BASE + name, timeout=60) as r:
            data = r.read(10_000_000)
        pending[f] = data
    if hashlib.sha256(data).hexdigest() != sha:
        raise SystemExit(f"Unexpected {name}. No files written. See data/README.md.")
for file, data in pending.items():
    with file.open("xb") as stream:
        stream.write(data)
print("All six files match the source hashes.")
