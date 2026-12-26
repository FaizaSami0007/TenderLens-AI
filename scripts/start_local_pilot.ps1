<#
.SYNOPSIS
    Phase 14C.1C.2 Local Pilot Startup Helper (Manual Owner Execution Only).
    Validates PostgreSQL 17, Python venv, and required .env settings (without printing secrets),
    then starts FastAPI strictly on 127.0.0.1:8000. Does NOT launch any public tunnel.
#>
param(
    [switch]$Production
)

$ErrorActionPreference = "Stop"

$pgService = Get-Service -Name "postgresql-x64-17" -ErrorAction SilentlyContinue
if (-not $pgService -or $pgService.Status -ne "Running") {
    throw "PostgreSQL 17 service (postgresql-x64-17) is not running."
}

$backendDir = Join-Path $PSScriptRoot "..\backend"
$venvPython = Join-Path $backendDir ".venv\Scripts\python.exe"
$venvUvicorn = Join-Path $backendDir ".venv\Scripts\uvicorn.exe"
$envFile = Join-Path $backendDir ".env"

if (-not (Test-Path $venvPython) -or -not (Test-Path $venvUvicorn)) {
    throw "Backend virtual environment not found under $backendDir\.venv"
}
if (-not (Test-Path $envFile)) {
    throw "Missing backend/.env file. Copy backend/.env.example and configure local settings first."
}

Set-Location $backendDir

if ($Production) {
    $env:APP_ENV = "production"
    $env:DEBUG = "false"
}

# Validate Pydantic Settings safely without printing any secret values
& $venvPython -c "from app.core.config import get_settings; s = get_settings(); print('CONFIG_OK env=' + s.APP_ENV + ' pool=' + s.effective_db_pool_mode)"
if ($LASTEXITCODE -ne 0) {
    throw "Configuration validation failed. Check APP_ENV, DEBUG, JWT_SECRET_KEY, DATABASE_URL, DIRECT_DATABASE_URL, and FRONTEND_ORIGIN."
}

Write-Host "Starting TenderLens AI FastAPI on http://127.0.0.1:8000 (localhost only)..."
& $venvUvicorn app.main:app --host 127.0.0.1 --port 8000
