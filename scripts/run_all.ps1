# Full end-to-end pipeline (run from project root with venv activated)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot\..

Write-Host "=== 1/4 Download 10k dataset ===" -ForegroundColor Cyan
python scripts\download_data.py

Write-Host "=== 2/4 Clean + engineer features ===" -ForegroundColor Cyan
python scripts\run_cleaning.py

Write-Host "=== 3/4 Load PostgreSQL (requires Postgres on port 5432) ===" -ForegroundColor Cyan
python scripts\load_to_postgres.py

Write-Host "=== 4/5 SQL analysis summary ===" -ForegroundColor Cyan
python scripts\run_analysis.py

Write-Host "=== 5/5 Charts (from DB or CSV fallback) ===" -ForegroundColor Cyan
python scripts\generate_charts.py

Write-Host "Done. Open sql/analysis_queries.sql in pgAdmin or psql." -ForegroundColor Green
