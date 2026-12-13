# Verification record

| Check | Result |
|---|---|
| Original six files | Matching source SHA-256 values, including a fresh retrieval of the pinned revision |
| Python pipeline | 26 checks passed, including order reconciliation, temporal cutoffs and ranking consistency |
| SQL | MySQL 8.4.13 initialized the schema and returned output for 12 queries. The 20% allocation query produced 8,167 and 3,903 recovered lines. |
| Power BI source | 132 project and report definitions passed JSON schema checks. All 13 table snapshots decoded. Explicit fields resolved and all 117 visual boxes fit within the nine canvases. |
| Browser | Chromium at 1440 and 390 pixels. Nine views, eight CSV downloads, filters and slider boundaries passed at both widths. |
| Documents | Twelve editable slides with notes, slide PDF and eight-page analytical report. Screenshots in assets come from the browser. |
| GitHub | [Project checks](https://github.com/AK-Dev70/Supply-Chain-Intelligence/actions/runs/49141631446) and [Pages deployment](https://github.com/AK-Dev70/Supply-Chain-Intelligence/actions/runs/49141404456) passed. The live HTML matched the tested file byte for byte. Chromium passed all nine pages and eight downloads on the public URL at both widths. |
| Pending environment checks | Power BI Desktop refresh, Power Query and DAX execution, chart rendering, Windows launcher, optional connector refresh and PBIX export. |

The GitHub archive also passed a clean rebuild using freshly downloaded CSVs. The regenerated model, MySQL setup script and web dashboard matched the local bundle byte for byte.

## Repeat checks

From the project root with Python 3.12, run `python tests/release_test.py` to check the aggregate data, page geometry, site and presentation. This step uses the standard library. For the embedded model, install the project dependencies and run `python rebuild.py` with the six source files. This also runs `tests/model_test.py` and the release checks.

For browser testing, install Playwright into the same Python environment.

```powershell
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe tests/browser_test.py
```

Append `--capture` to refresh the web previews. Set CHROME_PATH to an installed Chromium executable if needed. The tests use a local file and require no running server.

The [schema log](../results/schema_checks.txt) records the separate Microsoft JSON schema validation run. The local regression tests check fields, geometry and decoded snapshots. None of these checks runs the Power BI engine. Use the [Desktop acceptance checklist](PowerBI.md) for final verification.
