# setup.ps1 — cai dat Personal AI tren Windows (chay tu thu muc goc personal-ai).
#   powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

Write-Host "== Personal AI setup (Windows) ==" -ForegroundColor Cyan

# 1) venv
if (-not (Test-Path ".venv")) {
    Write-Host "-> Tao virtualenv .venv"
    py -m venv .venv
}
& ".\.venv\Scripts\Activate.ps1"
python -m pip install --upgrade pip

# 2) Cai deps: DRWF (editable + dev) + Kafka
Write-Host "-> Cai DRWF"
python -m pip install -e ".\packages\drwf[dev]"
Write-Host "-> Cai Kafka"
python -m pip install -r ".\packages\kafka-app\requirements.txt"

# 3) .env
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "-> Da tao .env tu .env.example — MO RA va dien gia tri" -ForegroundColor Yellow
}

# 4) Doctor
Write-Host "-> Chay doctor"
python scripts\doctor.py

Write-Host "`nHoan tat. Khoi dong Kafka:  python packages\kafka-app\Main.py" -ForegroundColor Green
