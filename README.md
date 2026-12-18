# Student Attendance Portal — Day 21
Reproducible DS tooling setup using pandas, NumPy, SciPy and scikit-learn. Generates, validates and analyses 45,000 synthetic attendance records.

## Windows PowerShell
```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
python run.py
pytest -q
pip-audit
```
`python run.py` is the one-command pipeline after environment setup.

## Outputs
`data/attendance_records.csv`, `data/student_summary.csv`, `data/daily_summary.csv`, `reports/attendance_report.json`, `reports/benchmark.json`.

## Tooling
pandas: tabular operations; NumPy: reproducible synthetic data; SciPy: descriptive statistics; scikit-learn: StandardScaler feature preparation. Present and Late are counted as attended.

## Quality and privacy
Validation checks schema, positive IDs, valid dates/status, finite nonnegative lateness and status/lateness consistency. GitHub Actions runs tests, pip-audit and the pipeline on pushes and pull requests. All data is synthetic. Real attendance systems need authentication, role permissions, encryption, audit logs, retention rules and institutional privacy controls.
