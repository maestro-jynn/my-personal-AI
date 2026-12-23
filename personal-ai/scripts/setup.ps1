param(
    [ValidateSet("TextOnly", "Full")]
    [string]$InstallProfile = "TextOnly"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python 3 was not found on PATH. Install Python 3, reopen PowerShell, and rerun setup."
}

Write-Host "== Personal AI setup ($InstallProfile) ==" -ForegroundColor Cyan

if (-not (Test-Path ".venv")) {
    Write-Host "-> Tao virtualenv .venv"
    python -m venv .venv
}
& ".\.venv\Scripts\Activate.ps1"
python -m pip install --upgrade pip

if ($InstallProfile -eq "TextOnly") {
    Write-Host "-> Cai Kafka text-only (Phase 0-3)"
    python -m pip install -r ".\packages\kafka-app\requirements-text.txt"
} else {
    Write-Host "-> Cai DRWF"
    python -m pip install -e ".\packages\drwf[dev]"
    Write-Host "-> Cai Kafka text + voice"
    python -m pip install -r ".\packages\kafka-app\requirements.txt"
}

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "-> Da tao .env tu .env.example — MO RA va dien gia tri" -ForegroundColor Yellow
}

Write-Host "-> Chay doctor"
python scripts\doctor.py

Write-Host "`nHoan tat. Khoi dong Kafka chat chu: python packages\kafka-app\Main.py" -ForegroundColor Green
if ($InstallProfile -eq "Full") {
    Write-Host "Khoi dong Kafka voice: python packages\kafka-app\Main.py --voice" -ForegroundColor Green
}
