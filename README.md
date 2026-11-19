# Kafka — Personal AI + DRWF

**Kafka** là tên thống nhất của toàn bộ dự án personal AI. Trong mã nguồn,
`kafka-app` là lớp trợ lý hội thoại/giọng nói; **DRWF** là bộ điều phối đa-agent.

Hệ thống gồm: **kafka-app** (trợ lý giọng nói, Ollama local) làm gương mặt/giọng
nói + **DRWF** (orchestrator đa-agent deterministic) làm engine ra quyết định có kỷ luật.

## Bắt đầu từ đâu

- **Tổng quan toàn dự án:** `docs/PROJECT_MASTER.md` ← đọc file này trước.
- **Chạy thử:** `personal-ai/README.md` (setup 1-lệnh) + `personal-ai/SETUP.md`.

## Cấu trúc repo

```
.
├─ docs/                  Tài liệu thiết kế
│  ├─ PROJECT_MASTER.md   (điểm vào — đọc trước)
│  ├─ ARCHITECTURE_PAPER.md
│  ├─ DEVELOPMENT_LIFECYCLE.md
│  ├─ SPEC_verification-layer.md
│  ├─ LOCAL_AI_OPTIMIZATION.md
│  ├─ HARDWARE_PLAN.md
│  ├─ EXECUTION_TASKS.md
│  ├─ IDEA_BACKLOG.md
│  ├─ SKILL_INVENTORY.md
│  └─ KAFKA_LIFE_SUPPORT_IDEAS.md
└─ personal-ai/           Mã nguồn (monorepo)
   ├─ packages/drwf/       orchestrator
   ├─ packages/kafka-app/  trợ lý giọng nói
   └─ scripts/             doctor.py, setup.*
```

## Trạng thái
Khung thiết kế đã xong. Giai đoạn thực thi trên máy chính: xem `docs/EXECUTION_TASKS.md`.
