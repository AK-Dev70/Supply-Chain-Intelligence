"""Rebuild from the six unchanged CSV inputs. Close Desktop before running."""

import json, hashlib, os, sys, subprocess
from pathlib import Path

base = Path(__file__).resolve().parent
manifest = json.loads((base / "results/validation.json").read_text())["source_sha256"]
for name, sha in manifest.items():
    f = base / "data" / name
    if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != sha:
        sys.exit(
            f"Expected original {name} in data/. See data/README.md for the exact source version."
        )
env = dict(
    os.environ,
    OPENBLAS_NUM_THREADS="1",
    OMP_NUM_THREADS="1",
    LOKY_MAX_CPU_COUNT="2",
    PYTHONUTF8="1",
)
for s in [
    "analysis/run.py",
    "analysis/export_sql.py",
    "analysis/model.py",
    "analysis/web.py",
    "tests/model_test.py",
    "tests/release_test.py",
]:
    subprocess.run([sys.executable, str(base / s)], cwd=base, env=env, check=True)
