#!/usr/bin/env python3
"""
doctor.py — Preflight cho Personal AI (Kafka + DRWF).

Chay TRUOC khi khoi dong tren may chinh de kiem tra du dieu kien:
  - Python version
  - Cac package bat buoc (import thu)
  - Ollama co chay khong + model da pull chua
  - File .env co ton tai chua
  - GPU (tuy chon)

Khong sua gi ca — chi bao cao. Exit code 0 = san sang, 1 = thieu dieu kien.

    python scripts/doctor.py
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from dotenv import load_dotenv

load_dotenv()

OK = "[OK] "
WARN = "[!] "
FAIL = "[X] "

errors = 0
warnings = 0


def check(cond: bool, ok_msg: str, fail_msg: str, *, fatal: bool = True) -> None:
    global errors, warnings
    if cond:
        print(OK + ok_msg)
    elif fatal:
        print(FAIL + fail_msg)
        errors += 1
    else:
        print(WARN + fail_msg)
        warnings += 1


def main() -> int:
    print("=== Personal AI doctor ===\n")

    # 1) Python >= 3.10
    v = sys.version_info
    check(v >= (3, 10), f"Python {v.major}.{v.minor}",
          f"Can Python >= 3.10 (dang co {v.major}.{v.minor})")

    # 2) Packages bat buoc (Kafka + DRWF)
    required = [
        "pydantic", "langchain_core", "langchain_ollama", "dotenv",
        "piper", "sounddevice", "numpy", "scipy", "rich", "faster_whisper",
    ]
    for mod in required:
        found = importlib.util.find_spec(mod) is not None
        check(found, f"package: {mod}", f"thieu package: {mod} (chay setup)",
              fatal=(mod in ("pydantic", "langchain_ollama", "dotenv")))

    # 3) Ollama chay chua
    ollama_bin = shutil.which("ollama") is not None
    check(ollama_bin, "ollama co trong PATH", "khong tim thay 'ollama' (cai tu ollama.com)",
          fatal=False)

    host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
    served = False
    tags = {}
    try:
        with urllib.request.urlopen(f"{host}/api/tags", timeout=3) as r:
            tags = json.loads(r.read().decode("utf-8", "replace"))
            served = True
    except Exception:
        served = False
    check(served, f"Ollama dang serve tai {host}",
          f"Ollama chua chay tai {host} (chay 'ollama serve')", fatal=False)

    # 4) So khop exact model tag va ghi digest de tao baseline co the doi chieu.
    model = os.getenv("MODEL_NAME", "")
    if served and model:
        entries = tags.get("models", [])
        found = next((item for item in entries if item.get("name") == model), None)
        check(found is not None, f"model tag '{model}' da co",
              f"model tag '{model}' chua pull (chay 'ollama pull {model}')", fatal=False)
        if found is not None:
            print(OK + f"model_digest={found.get('digest', 'unknown')}")
    elif served:
        print(WARN + "chua doc duoc MODEL_NAME tu .env de kiem tra")
        warnings += 1

    # 5) .env
    check(os.path.exists(".env"), "co file .env",
          "thieu .env (copy tu .env.example)", fatal=False)

    # 6) GPU (tuy chon)
    if shutil.which("nvidia-smi"):
        try:
            out = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total",
                                  "--format=csv,noheader"], capture_output=True,
                                 text=True, timeout=5)
            print(OK + f"GPU: {out.stdout.strip() or 'khong doc duoc'}")
        except Exception:
            print(WARN + "co nvidia-smi nhung khong chay duoc")
    else:
        print(WARN + "khong thay GPU NVIDIA — se chay CPU (cham hon)")

    print()
    if errors:
        print(FAIL + f"{errors} loi nghiem trong — CAN sua truoc khi chay.")
        return 1
    if warnings:
        print(WARN + f"{warnings} canh bao — chay duoc nhung nen xem lai.")
    print(OK + "San sang khoi dong." if not errors else "")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
