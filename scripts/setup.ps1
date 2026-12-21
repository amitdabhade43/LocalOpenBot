$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path (Join-Path $root ".env"))) { Copy-Item (Join-Path $root ".env.example") (Join-Path $root ".env") }
Push-Location (Join-Path $root "backend")
try { py -3 -m venv .venv; & .\.venv\Scripts\python.exe -m pip install -r requirements.txt } finally { Pop-Location }
Push-Location (Join-Path $root "frontend")
try { npm install } finally { Pop-Location }
Write-Host "Setup complete. Configure .env before starting the backend."
