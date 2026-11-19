# Kafka — Personal AI + DRWF

Monorepo của dự án **Kafka**. `packages/kafka-app` là lớp giao tiếp/persona;
`packages/drwf` là bộ điều phối đa-agent.

Hệ thống personal AI gồm: **kafka-app** (trợ lý giọng nói, Ollama local) +
**DRWF** (orchestrator đa-agent deterministic). Xem kiến trúc tổng thể trong
`../docs/ARCHITECTURE_PAPER.md`.

## Cấu trúc

```
personal-ai/
├─ README.md              ← file này (setup nhanh)
├─ SETUP.md               ← hướng dẫn chi tiết từng bước
├─ .env.example           ← mẫu biến môi trường (copy thành .env)
├─ scripts/
│  ├─ doctor.py           ← preflight: kiểm tra máy đủ điều kiện chưa
│  ├─ setup.ps1           ← cài tự động (Windows)
│  └─ setup.sh            ← cài tự động (Linux/macOS)
└─ packages/
   ├─ drwf/               ← orchestrator (workflow_core, agent_skills, tests)
   └─ kafka-app/          ← trợ lý giọng nói (Main.py, core/, character/)
```

## Chạy nhanh (deploy được ngay sau clone)

**Yêu cầu trước:** Python ≥ 3.10, và [Ollama](https://ollama.com) đã cài + đang chạy.

**Windows:**
```powershell
cd personal-ai
powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
# mở .env điền giá trị, rồi:
ollama pull qwen2.5:7b
python packages\kafka-app\Main.py
```

**Linux/macOS:**
```bash
cd personal-ai
bash scripts/setup.sh
# mở .env điền giá trị, rồi:
ollama pull qwen2.5:7b
python packages/kafka-app/Main.py
```

Script `setup` sẽ: tạo `.venv`, cài deps của cả DRWF và Kafka, tạo `.env` từ mẫu,
rồi chạy `doctor.py` để báo máy đã đủ điều kiện chưa.

## Kiểm tra máy trước khi chạy

```
python scripts/doctor.py
```
Báo: Python version · packages thiếu · Ollama có chạy không · model đã pull chưa ·
`.env` có chưa · GPU. Exit 0 = sẵn sàng.

## Chi tiết

Xem `SETUP.md` cho hướng dẫn từng bước, xử lý lỗi thường gặp, và cấu hình nâng cao.
