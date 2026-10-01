# PROJECT MASTER — Personal AI (Kafka + DRWF)

**Tài liệu tổng hợp / điểm vào duy nhất.** Cập nhật: 2026-10-01.
Đọc file này trước; các mục trỏ tới tài liệu chi tiết trong cùng thư mục `docs/`.

---

## 1. Dự án là gì (một đoạn)

Một hệ thống **personal AI** ghép hai project: **Kafka** (trợ lý giọng nói có tính
cách, chạy Ollama local — STT faster-whisper, TTS Piper) làm *gương mặt/giọng nói*, và
**DRWF** (Deterministic multi-agent Workflow, pydantic contracts + gates) làm *engine ra
quyết định có kỷ luật*. Bao quanh là các lớp tái dùng: **personal context** (nhớ người
dùng), **world context** (biết bên ngoài đang xảy ra gì), **action layer** (làm việc
thật), và **provider interface/model routing**. Triết lý:
*deterministic control + deterministic evidence around probabilistic intelligence*.

Kafka không phải là nơi chứa toàn bộ dữ liệu/tool. Kafka là **AI identity + interface +
reasoning layer** đứng trên các lớp context và capability có thể thay thế/mở rộng độc lập.

## 2. Nguyên tắc nền (không đổi)

1. **Local-first, provider-agnostic.** Ollama có Direct Local Adapter độc lập; cloud và
   multi-provider là enhancement thay thế được, không phải dependency lõi.
2. "Học dữ liệu của tôi" = **RAG/memory**, KHÔNG train model. Fine-tune chỉ cho *hành
   vi* (persona), không cho *kiến thức*.
3. **Tool lại, đừng viết lại** — dùng thư viện chín muồi, chỉ tự viết phần độc nhất và
   abstraction tối thiểu cần để bảo vệ invariants.
4. **Deterministic control quanh LLM** — LLM không tự quyết kết quả; code quyết.
5. **Contract + evidence là nguồn chân lý verification** — multi-model chỉ enhancement.
6. **Làm đủ dùng, không expand quá phần cứng** — cải tiến theo *observed failure*.
7. **Sản phẩm KHÔNG phụ thuộc KiroCrew** — Kiro chỉ là công cụ phát triển; automation
   dùng scheduler tự xây.
8. **Capability không đồng nghĩa Kafka core.** Traffic/camera/law/event/stock/... là
   module hoặc external service; Kafka chỉ lấy context/gọi capability khi cần.

## 3. Kiến trúc tổng thể

### 3.1 Ba năng lực tạo cảm giác "AI riêng"

Mục tiêu dài hạn kiểu Jarvis/Friday/Neuro được chia thành ba trụ:

- **Continuity — tính liên tục:** Kafka nhớ người dùng, lịch sử, sở thích, trạng thái,
  công việc đang dở và quyết định trước đó.
- **Perception — khả năng cảm nhận:** Kafka nhận context từ thế giới ngoài như traffic,
  event, calendar, camera/sensor, web/news, market, law... thông qua module/API/service.
- **Agency — khả năng hành động:** Kafka có thể gọi tool/MCP/executor/scheduler để làm
  việc thật thay vì chỉ trả lời.

```text
                         YOU
                  voice / text / commands
                           │
                           ▼
                    ┌─────────────┐
                    │    KAFKA    │
                    │ persona     │
                    │ STT / TTS   │
                    │ reasoning   │
                    └──────┬──────┘
                           │
                           ▼
                 ┌──────────────────┐
                 │ CONTEXT ASSEMBLY │
                 └───────┬──────────┘
                         │
        ┌────────────────┼────────────────┐
        ▼                ▼                ▼
 PERSONAL CONTEXT    WORLD CONTEXT     ACTION LAYER
 (Continuity)        (Perception)      (Agency)
 - memory            - traffic        - MCP/tools
 - preferences       - events         - scheduler
 - habits            - law            - executors
 - history           - markets        - control APIs
 - goals/state       - camera/sensor  - automation
 - calendar context  - web/news       - coding actions
        │                │                │
        └────────────────┴────────────────┘
                         │
                         ▼
                    INTENT ROUTER
                   /              \
          simple capability      complex task
                 │                    │
                 ▼                    ▼
           Tool / Module             DRWF
                                      │
                               Verification
                                      │
                                Provider Interface
                               /                  \
                Direct Local Adapter          LiteLLM Adapter
                        │                         │
                        ▼                external providers
                     Ollama
```

### 3.2 Ranh giới Kafka vs capability

```text
Kafka core = identity + persona + reasoning + context assembly + routing

Traffic / Camera / Events / Law / Investment / Calendar / GitHub / ...
= capability hoặc nguồn context bên ngoài Kafka core
```

Ví dụ "Kafka biết đường đang cấm" thực tế là:

```text
Traffic/Event module -> normalize/verify data -> Context Assembly -> Kafka diễn giải
```

Kafka không tự "biết" dữ liệu đó trong model weights.

### 3.3 Model/provider layer

```text
Kafka/DRWF
   ↓
Provider Interface
   ├─ Direct Local Adapter → Ollama
   └─ LiteLLM Adapter (optional)
        ├─ Command Code Provider API
        ├─ OpenAI / Anthropic / Gemini
        └─ future providers
```

**Invariant:** LiteLLM không được trở thành đường bắt buộc tới Ollama. Tắt LiteLLM thì
Kafka vẫn phải inference local được. Chi tiết: **`architecture/MODEL_PROVIDER_STRATEGY.md`**
và **`ARCHITECTURE_PAPER.md`**.

## 4. Cấu trúc dự án (monorepo)

```text
personal-ai/                    (bản deploy-được, đã dựng)
├─ README.md · SETUP.md
├─ .env.example
├─ scripts/ (doctor.py, setup.ps1, setup.sh)
└─ packages/
   ├─ drwf/
   └─ kafka-app/

docs/
├─ architecture/
│  └─ MODEL_PROVIDER_STRATEGY.md
└─ ...
```

## 5. Yêu cầu phần cứng

- **Hiện có:** G5 GE-51VN263SH — **RTX 3050 4GB VRAM**, i5-12500H, **16GB RAM**,
  SSD 512GB. + 1 notebook phụ.
- **Baseline runtime:** model local ~3B qua Ollama direct adapter.
- **Provider ngoài:** dùng cho role nặng khi có mạng/quota, nhưng không được làm local
  path biến mất.
- **Nâng cấp rẻ đáng làm:** +1 thanh RAM → 24–32GB.
- **v2 tương lai:** PC control plane + 2 laptop compute node + WD Black; machine≠agent;
  merge authority không rời PC. Chi tiết: **`HARDWARE_PLAN.md`**.

## 6. Vòng phát triển (6 phase)

| Phase | Nội dung |
|---|---|
| 0 | Chuẩn hóa DRWF + steering + monorepo |
| 1 | Provider Interface → Direct Local Adapter/Ollama → test local-first → LiteLLM Adapter + external providers |
| 2 | Memory/state cho **Continuity** |
| 3 | MCP tools + intent router + module registry; mở **Perception** và **Agency** qua capability |
| 4 | Scheduler/event-driven automation; tăng **Agency** chủ động |
| 5 | (tùy chọn) LoRA persona mỏng |

Task thực thi có thứ tự: **`EXECUTION_TASKS.md`**.

## 7. Model/provider & budget — đã chốt

Nguồn chân lý: **`architecture/MODEL_PROVIDER_STRATEGY.md`**.

- ChatGPT Plus / Codex: **$20/tháng** — development tooling.
- Command Code GOAT: **$10/tháng** — coding executor + optional Provider API.
- LiteLLM OSS: **$0 license** — optional gateway.
- Ollama/local: **$0 API fee** — baseline runtime.
- **Fixed total: $30/tháng.**
- **PAYG:** chưa mua; chỉ thêm nếu credit/cap thực tế chứng minh cần burst capacity.
- Không dùng nhiều account Go $1 để cộng promotional credit.

Command Code có ba vai trò tách biệt: CLI development tool, specialized coding executor,
và optional runtime provider. Nó không thay Kafka/DRWF làm top-level orchestrator.

## 8. Các hệ thống con đã thiết kế (spec/design)

- **Verification Layer v0.1** — Contract is authority, evidence traces to intent, no
  silent ambiguity. → **`SPEC_verification-layer.md`**.
- **Tối ưu Local AI** — theo ROI: quantization → serving → KV cache → speculative.
  → **`LOCAL_AI_OPTIMIZATION.md`**.
- **Model Provider Strategy** — local-first + 2-adapter + budget/provider roles.
  → **`architecture/MODEL_PROVIDER_STRATEGY.md`**.

## 9. Kho ý tưởng — xem `IDEA_BACKLOG.md`

Nhóm chính:
- **Voice / interface:** PhoWhisper, VibeVoice, voice real-time.
- **Personal context / continuity:** memory, persona, preference learning.
- **World context / perception:** traffic + road-event intelligence, personalized event
  discovery, camera monitoring, law, markets, investment data.
- **Action / agency:** MCP tools, scheduler/automation, Control App, coding executor.
- **Hạ tầng/kỷ luật:** Function Factory, Verification Layer, Error Tracing,
  multi-provider/LiteLLM approved strategy.

## 10. Skill đã có — xem `SKILL_INVENTORY.md`

Built-in dev tooling + bộ `mattpocock/skills` import hữu ích cho DRWF.

## 11. Trạng thái & bước tiếp theo

- **XONG:** khung thiết kế + quyết định provider/budget + mô hình khái niệm
  Continuity/Perception/Agency.
- **Phase 1 phải làm đúng thứ tự:** Provider Interface → Direct Local Adapter → test
  LiteLLM-off → LiteLLM Adapter → external providers/routing/telemetry.
- **Sau đó:** verification v0.1 → STT → memory/state → router/module → tools/world context
  → scheduler/automation → voice refinement.

---
*Danh mục chính: `ARCHITECTURE_PAPER.md` · `DEVELOPMENT_LIFECYCLE.md` ·
`architecture/MODEL_PROVIDER_STRATEGY.md` · `SPEC_verification-layer.md` ·
`LOCAL_AI_OPTIMIZATION.md` · `HARDWARE_PLAN.md` · `EXECUTION_TASKS.md` ·
`IDEA_BACKLOG.md` · `SKILL_INVENTORY.md` · `KAFKA_LIFE_SUPPORT_IDEAS.md`.*
