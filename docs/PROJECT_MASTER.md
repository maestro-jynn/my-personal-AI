# PROJECT MASTER — Personal AI (Kafka + DRWF)

**Tài liệu tổng hợp / điểm vào duy nhất.** Cập nhật: 2026-09-26.
Đọc file này trước; các mục trỏ tới tài liệu chi tiết trong cùng thư mục `docs/`.

---

## 1. Dự án là gì (một đoạn)

Một hệ thống **personal AI** ghép hai project: **Kafka** (trợ lý giọng nói có tính
cách, chạy Ollama local — STT faster-whisper, TTS Piper) làm *gương mặt/giọng nói*, và
**DRWF** (Deterministic multi-agent Workflow, pydantic contracts + gates) làm *engine ra
quyết định có kỷ luật*. Bao quanh là ba lớp tái dùng: **memory** (nhớ dữ liệu người
dùng), **tool/MCP** (làm việc thật), **model routing** (LiteLLM). Triết lý:
*deterministic control + deterministic evidence around probabilistic intelligence*.

## 2. Nguyên tắc nền (không đổi)

1. Cloud API + **local fallback** (Ollama) — không phụ thuộc một provider.
2. "Học dữ liệu của tôi" = **RAG/memory**, KHÔNG train model. Fine-tune chỉ cho *hành
   vi* (persona), không cho *kiến thức*.
3. **Tool lại, đừng viết lại** — dùng thư viện chín muồi, chỉ tự viết phần độc nhất.
4. **Deterministic control quanh LLM** — LLM không tự quyết kết quả; code quyết.
5. **Làm đủ dùng, không expand quá phần cứng** — cải tiến theo *observed failure*, không
   xây mọi thứ tưởng tượng trước.
6. **Sản phẩm KHÔNG phụ thuộc KiroCrew** — Kiro chỉ là công cụ phát triển; automation
   dùng scheduler tự xây.

## 3. Kiến trúc tổng thể

```
Bạn (voice/text) → KAFKA (persona+STT+TTS) → MEMORY (mem0) → INTENT ROUTER
   ├─ task đơn giản → MCP tools
   └─ task khó → DRWF (Clarifier→Header⇄Consultant→Worker→Verification→Checker→merge)
        ↓
   LiteLLM router → Ollama local / Cloud API (fallback)
```
Chi tiết + sơ đồ mermaid: **`ARCHITECTURE_PAPER.md`**.

## 4. Cấu trúc dự án (monorepo)

```
personal-ai/                    (bản deploy-được, đã dựng)
├─ README.md · SETUP.md         (setup 1-lệnh + hướng dẫn chi tiết)
├─ .env.example
├─ scripts/ (doctor.py, setup.ps1, setup.sh)
└─ packages/
   ├─ drwf/                     (orchestrator — đã vá test_evidence)
   └─ kafka-app/                (trợ lý giọng nói)
```
Tài liệu thiết kế nằm ở `docs/` (workspace). **Cần gom `docs/` + `personal-ai/` ra một
git repo riêng** để độc lập khỏi KiroCrew.

## 5. Yêu cầu phần cứng

- **Hiện có:** G5 GE-51VN263SH — **RTX 3050 4GB VRAM** (ràng buộc lớn nhất), i5-12500H,
  **16GB RAM** (còn 1 slot), SSD 512GB. + 1 notebook phụ.
- **Đủ dùng NGAY:** 1 máy, model local ~3B (Qwen), STT/TTS ưu tiên CPU nhường VRAM cho
  LLM, nạp model lần lượt, **cloud (Gemini free) cho role nặng** vì 4GB không gánh nổi.
- **Nâng cấp rẻ đáng làm:** +1 thanh RAM → 24–32GB. VRAM hàn chết, không nâng được.
- **v2 tương lai (khi có phần cứng):** PC control plane + 2 laptop compute node + WD
  Black; machine≠agent; merge authority không rời PC. Chi tiết: **`HARDWARE_PLAN.md`**.

## 6. Vòng phát triển (6 phase)

| Phase | Nội dung |
|---|---|
| 0 | Chuẩn hóa DRWF + steering + monorepo |
| 1 | LiteLLM (per-role + fallback Ollama) — ưu tiên cao vì VRAM 4GB |
| 2 | mem0 (memory học theo ngày) |
| 3 | MCP tools + intent router + module registry |
| 4 | Automation — scheduler TỰ XÂY (không KiroCrew) |
| 5 | (tùy chọn) LoRA persona mỏng |
Reliability trước optimization. Chi tiết + bất biến: **`DEVELOPMENT_LIFECYCLE.md`**.
Task thực thi có thứ tự: **`EXECUTION_TASKS.md`**.

## 7. Các hệ thống con đã thiết kế (spec/design)

- **Verification Layer v0.1** — Contract is authority, evidence traces to intent, no
  silent ambiguity. Đóng lỗ hổng "chạy đúng thiết kế nhưng sai requirement".
  → **`SPEC_verification-layer.md`**.
- **Tối ưu Local AI** — theo ROI: quantization → serving → KV cache → speculative.
  → **`LOCAL_AI_OPTIMIZATION.md`**.

## 8. Kho ý tưởng (21 mục) — xem `IDEA_BACKLOG.md`

Nhóm chính:
- **Voice:** PhoWhisper (nghe #15), VibeVoice (nói #4), luồng real-time kiểu Neuro (#16),
  tham chiếu Alexa/Home Assistant (#17).
- **Tác vụ:** Tarot (#13), lối sống khỏe (#14), MCP chứng khoán theo phase (#12), game
  daily automation — có cảnh báo ToS (#10).
- **Hạ tầng/kỷ luật:** Function Factory — vòng đời module (#18), Verification Layer,
  Error Tracing chỉ-lỗi-kỹ-thuật (#20), Control App cá nhân (#21), persona memory→LoRA (#19).
- **Reference repo:** build-your-own-x, morphicons, video-use, VLX-Seek, strix, ponytail,
  XXMI-Launcher, impeccable.

## 9. Skill đã có — xem `SKILL_INVENTORY.md`
Built-in KiroCrew (dev only) + bộ `mattpocock/skills` import (to-spec, to-tickets... hữu
ích cho DRWF).

## 10. Trạng thái & bước tiếp theo

- **XONG:** toàn bộ khung thiết kế (kiến trúc, spec, lifecycle, hardware, tasks, ý tưởng,
  monorepo deploy-được, vá test_evidence).
- **CHỜ máy chính:** T0 môi trường → T1 test_runner thật → T2 LiteLLM → T3 verification
  v0.1 → T4 nghe (PhoWhisper) → T5 router/module → T6 voice real-time → T7 memory.
- **Nên làm sớm bất kể:** gom `docs/` + `personal-ai/` ra git repo riêng.

---
*Danh mục file: `ARCHITECTURE_PAPER.md` · `DEVELOPMENT_LIFECYCLE.md` ·
`SPEC_verification-layer.md` · `LOCAL_AI_OPTIMIZATION.md` · `HARDWARE_PLAN.md` ·
`EXECUTION_TASKS.md` · `IDEA_BACKLOG.md` · `SKILL_INVENTORY.md` ·
`KAFKA_LIFE_SUPPORT_IDEAS.md` · `personal-ai/` (monorepo).*
