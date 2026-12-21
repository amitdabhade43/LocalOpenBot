$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path (Join-Path $root ".env"))) { throw "Missing .env. Run scripts/setup.ps1 first." }
Write-Host "Start backend in one terminal: cd backend; .\.venv\Scripts\Activate.ps1; uvicorn app.main:app --host 127.0.0.1 --port 8000"
Write-Host "Start frontend in another: cd frontend; npm run dev"
Write-Host "Then open http://127.0.0.1:5173"
