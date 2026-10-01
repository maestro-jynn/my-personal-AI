# PROJECT MASTER — Personal AI (Kafka + DRWF)

**Tài liệu tổng hợp / điểm vào duy nhất.** Cập nhật: 2026-10-01.
Đọc file này trước; các mục trỏ tới tài liệu chi tiết trong cùng thư mục `docs/`.

---

## 1. Dự án là gì (một đoạn)

Một hệ thống **personal AI** ghép hai project: **Kafka** (trợ lý giọng nói có tính
cách, chạy Ollama local — STT faster-whisper, TTS Piper) làm *gương mặt/giọng nói*, và
**DRWF** (Deterministic multi-agent Workflow, pydantic contracts + gates) làm *engine ra
quyết định có kỷ luật*. Bao quanh là các lớp tái dùng: **memory** (nhớ dữ liệu người
dùng), **tool/MCP** (làm việc thật), và **provider interface/model routing**. Triết lý:
*deterministic control + deterministic evidence around probabilistic intelligence*.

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

## 3. Kiến trúc tổng thể

```text
Bạn (voice/text) → KAFKA (persona+STT+TTS) → MEMORY → INTENT ROUTER
   ├─ task đơn giản → MCP tools
   └─ task khó → DRWF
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
| 2 | mem0 (memory học theo ngày) |
| 3 | MCP tools + intent router + module registry |
| 4 | Automation — scheduler TỰ XÂY (không KiroCrew) |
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
- **Voice:** PhoWhisper, VibeVoice, voice real-time.
- **Tác vụ:** Tarot, lối sống khỏe, chứng khoán theo phase, kho pháp luật VN, module
  phát hiện cơ hội đầu tư có citation/điều kiện pháp lý.
- **Hạ tầng/kỷ luật:** Function Factory, Verification Layer, Error Tracing, Control App,
  persona memory→LoRA, multi-provider/LiteLLM approved strategy.

## 10. Skill đã có — xem `SKILL_INVENTORY.md`

Built-in dev tooling + bộ `mattpocock/skills` import hữu ích cho DRWF.

## 11. Trạng thái & bước tiếp theo

- **XONG:** khung thiết kế + quyết định provider/budget.
- **Phase 1 phải làm đúng thứ tự:** Provider Interface → Direct Local Adapter → test
  LiteLLM-off → LiteLLM Adapter → external providers/routing/telemetry.
- **Sau đó:** verification v0.1 → STT → router/module → voice → memory.

---
*Danh mục chính: `ARCHITECTURE_PAPER.md` · `DEVELOPMENT_LIFECYCLE.md` ·
`architecture/MODEL_PROVIDER_STRATEGY.md` · `SPEC_verification-layer.md` ·
`LOCAL_AI_OPTIMIZATION.md` · `HARDWARE_PLAN.md` · `EXECUTION_TASKS.md` ·
`IDEA_BACKLOG.md` · `SKILL_INVENTORY.md` · `KAFKA_LIFE_SUPPORT_IDEAS.md`.*
