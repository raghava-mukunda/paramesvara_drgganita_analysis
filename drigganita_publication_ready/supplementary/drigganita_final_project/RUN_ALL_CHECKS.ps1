$ErrorActionPreference = "Stop"

Write-Host "Running unit tests..."
py -m pytest -q

Write-Host "Auditing equation tables (approximate radial distance)..."
py -m drigganita.historical.validate_tables --planet both --radial-method approx --output outputs/table_audit_approx.json

Write-Host "Auditing equation tables (square-root radial distance)..."
py -m drigganita.historical.validate_tables --planet both --radial-method sqrt --output outputs/table_audit_sqrt.json

Write-Host "All offline checks completed."
