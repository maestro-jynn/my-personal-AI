#!/usr/bin/env bash
# setup.sh — cai dat Personal AI tren Linux/macOS (chay tu goc personal-ai).
#   bash scripts/setup.sh
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "== Personal AI setup (Linux/macOS) =="

# 1) venv
if [ ! -d ".venv" ]; then
  echo "-> Tao virtualenv .venv"
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip

# 2) Deps
echo "-> Cai DRWF"
python -m pip install -e "./packages/drwf[dev]"
echo "-> Cai Kafka"
python -m pip install -r "./packages/kafka-app/requirements.txt"

# 3) .env
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "-> Da tao .env tu .env.example — MO RA va dien gia tri"
fi

# 4) Doctor
echo "-> Chay doctor"
python scripts/doctor.py

echo ""
echo "Hoan tat. Khoi dong Kafka:  python packages/kafka-app/Main.py"
