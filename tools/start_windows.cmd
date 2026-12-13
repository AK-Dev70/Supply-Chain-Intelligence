@echo off
setlocal
cd /d "%~dp0.."
if exist "PowerBI\AtliQ.SemanticModel\model.bim" goto ready
echo This copy needs six CSVs. See data\README.md if any file is missing.
if not exist "data\fact_order_lines.csv" goto missing
if not exist ".venv\Scripts\python.exe" py -3.12 -m venv .venv
if not exist ".venv\Scripts\python.exe" goto failed
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto failed
".venv\Scripts\python.exe" rebuild.py || goto failed
:ready
echo In Power BI Desktop, select Home then Refresh. Next, run docs\SmokeTest.dax.
start "" "PowerBI\AtliQ.pbip"
exit /b 0
:missing
echo For permitted use, run py -3.12 tools\fetch_inputs.py first.
:failed
pause
exit /b 1
