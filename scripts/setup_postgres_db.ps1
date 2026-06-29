# Creates churn_db + churn_user for local PostgreSQL (run once after PostgreSQL install)
# Default superuser: postgres — set $env:PGPASSWORD if you chose a password during install

$pgBin = "C:\Program Files\PostgreSQL\17\bin"
if (-not (Test-Path $pgBin)) { $pgBin = "C:\Program Files\PostgreSQL\16\bin" }
$psql = Join-Path $pgBin "psql.exe"
if (-not (Test-Path $psql)) {
    Write-Host "psql not found. Finish PostgreSQL install or use Docker: docker compose up -d"
    exit 1
}

if (-not $env:PGPASSWORD) { $env:PGPASSWORD = "postgres" }
$sql = @"
DO `$`$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'churn_user') THEN
    CREATE USER churn_user WITH PASSWORD 'churn_pass';
  END IF;
END
`$`$;
SELECT 'CREATE DATABASE churn_db OWNER churn_user'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'churn_db')\gexec
GRANT ALL PRIVILEGES ON DATABASE churn_db TO churn_user;
"@

& $psql -U postgres -h localhost -p 5432 -d postgres -c "CREATE USER churn_user WITH PASSWORD 'churn_pass';" 2>$null
& $psql -U postgres -h localhost -p 5432 -d postgres -c "CREATE DATABASE churn_db OWNER churn_user;" 2>$null
Write-Host "Database churn_db ready. Copy .env.example to .env if needed."
