# PROJECT MASTER — Kafka (Personal AI + DRWF)

**Tài liệu tổng hợp / điểm vào duy nhất.** Cập nhật: 2026-12-23.
Đọc file này trước; các mục trỏ tới tài liệu chi tiết trong cùng thư mục `docs/`.

---

## 1. Dự án là gì (một đoạn)

**Tên thống nhất của toàn bộ dự án là Kafka.** `kafka-app` là lớp giao tiếp/persona;
DRWF là engine điều phối đa-agent bên trong dự án.

Một hệ thống **personal AI** ghép hai thành phần: **kafka-app** (trợ lý giọng nói có tính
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

## 8. Kho ý tưởng (30 mục) — xem `IDEA_BACKLOG.md`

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

## 10. Trạng thái & thứ tự ưu tiên hiện tại

**Nguyên tắc:** backend-first. Không khóa frontend/UI trước khi backend contracts, storage,
security, access control, model routing và token/context budget đã ổn định.


### Ưu tiên thực thi mới — Kafka companion trước (2026-11-19)

Quyết định mới của người dùng thay thứ tự thực thi hiện tại: xây và đánh giá
**Kafka như friend companion AI trước**, sau đó mới tích hợp DRWF Core làm harness
cho năng lực hành động. Không bắt companion hội thoại chờ toàn bộ P1–P11 hoàn tất.
Danh sách P1–P11 bên dưới vẫn là roadmap kiến trúc đích, không phải điều kiện để bắt
đầu companion slice.

- **Model chính đã chọn:** Qwen3.5-9B, bản Q4; Ollama là serving baseline cần kiểm thử.
- **Companion phases:** persona/quy ước → memory → chat chữ ổn định → đánh giá →
  chủ động có kiểm soát → đánh giá → voice → đánh giá → DRWF. Mỗi phase có goal,
  nguồn tham khảo và cổng nghiệm thu trong `KAFKA_COMPANION_DESIGN.md`.
- **DRWF Core:** harness độc lập, tích hợp sau qua giao diện yêu cầu/trạng thái/kết quả;
  không nằm trên đường phản hồi hội thoại thông thường.
- **Tham chiếu Neuro-sama:** học persona và trải nghiệm voice real-time của backlog
  #16; avatar, Twitch/game automation chưa thuộc slice đầu.
- **Trạng thái:** định hướng và thiết kế; chưa xác minh Qwen9B/voice trên PC thực tế.
  Cấu hình runtime cũ trong code/setup chưa được đổi chỉ bởi quyết định tài liệu này.

Chi tiết nguồn, ranh giới và tiêu chí nghiệm thu:
[Thiết kế Kafka Companion](KAFKA_COMPANION_DESIGN.md).

Bản nháp nghiên cứu học dần và phân tích đặc trưng từ hành vi:
[Companion Ideas Draft](COMPANION_IDEAS_DRAFT.md) — backlog #30, chưa triển khai.

### Roadmap kiến trúc đích P1–P11

1. **Backend architecture core** — Core/Router/Scheduler/Worker Runtime, module/block
   boundaries, API contracts, source-of-truth.
2. **Node architecture + observability** — G5 GE Linux worker trước; Health/Spec/Work
   Check, trace_id/run_id/job_id, resource scheduler; thiết kế để scale thêm node sau.
3. **Storage architecture** — hot/warm/cold data, NVMe/HDD, artifact lifecycle, backup/
   retention và abstraction Local/S3/MinIO; quyết định S3 dựa trên growth thực tế.
4. **Security architecture** — sandbox, capability/policy, credential broker, approval
   gate, egress control, supply-chain trust, security trace, adversarial/red-team harness.
5. **Access Control & Delegation** — role + module entitlement + capability + resource
   scope + context/ReBAC; delegated app surfaces (vd. Stock App) và revoke/audit.
6. **Model optimization** — local/cloud routing, quantization, VRAM/RAM planning,
   concurrency, cache, fallback và task-to-model mapping.
7. **Token/context optimization** — pruning, memory retrieval, prompt compression,
   dedup/repeat reduction, agent-specific context và context budget.
8. **UI Contract** — chuẩn hóa node/task/auth/permission/security state backend phát ra.
9. **Frontend / UI Runtime** — node dashboard, health/spec/work, trace/error, approval,
   access-control UI.
10. **Skin Factory** — theme/components/icons/motion/sound, editable preview theo vùng,
    patch/diff, versioning và rollback.
11. **Mobile Companion** — chat/voice, monitoring, approve/reject, delegated limited
    surfaces; làm sau khi access-control + UI contract ổn định.

### Trạng thái

- **ĐÃ CÓ:** khung DRWF/verification, monorepo, tài liệu kiến trúc và backlog mở rộng.
- **ĐANG THIẾT KẾ:** Kafka backend-first architecture, hardware/node topology,
  security/access-control, UI runtime/skin factory và mobile companion.
- **BƯỚC THỰC THI TIẾP (quy trình cập nhật 2026-12-23):** bắt đầu Phase 0 về
  persona/quy ước, tiếp đến memory, chat chữ và các cổng đánh giá; voice được làm sau
  khi companion bằng chữ và khả năng chủ động đã qua đánh giá. DRWF Core tích hợp sau.
  Qwen3.5-9B Q4 vẫn là model serving dự kiến; chưa benchmark trên PC chính.


## 11. Chiến lược triển khai: Adopt → Adapt → Build

**Quy tắc chung:** với mỗi hạng mục P1–P11, trước khi tự code phải khảo sát component/
project hiện có. Ưu tiên theo thứ tự: **Adopt** (dùng gần nguyên bản) → **Adapt** (fork/
wrapper/tune cho Kafka) → **Build** (chỉ tự viết phần thật sự độc nhất).

### Mapping sơ bộ theo roadmap

- **P1 Backend Core / P2 Node Runtime:** ưu tiên pattern Celery/Redis-style task queue,
  FastAPI worker API, Prometheus/OpenTelemetry health/metrics; không tự phát minh queue,
  retry, heartbeat nếu thư viện chín đã đáp ứng. Kafka chỉ tự viết scheduler policy,
  capability registry và contract riêng.
- **P3 Storage:** dùng S3-compatible abstraction/SDK; MinIO/S3 làm object store khi cần,
  local filesystem cho hot data. Tránh tự viết object store/sync protocol.
- **P4 Security:** nghiên cứu/adapt OpenSandbox, gVisor/Kata/Firecracker patterns,
  agent-sandbox reference implementations, secret broker, deny-by-default egress,
  approval gate, audit/trace. Kafka tự viết policy glue + security contract.
- **P5 Access Control:** ưu tiên OpenFGA/Zanzibar-style ReBAC cho relationship/resource
  authorization; cân nhắc OPA/Casbin cho attribute/policy cases. Không hardcode permission
  graph nếu engine chín đáp ứng.
- **P6 Model Optimization:** giữ LiteLLM làm provider gateway/routing baseline; benchmark
  vLLM/Ollama/llama.cpp theo hardware thực tế. Chỉ tự viết task/model policy layer nếu
  cần tối ưu mục tiêu Kafka.
- **P7 Token/Context Optimization:** tận dụng LiteLLM compression/Headroom-style gateway,
  retrieval-on-demand, tool-output trimming và cache; reuse code repeat-reduction hiện có
  khi phù hợp. Chỉ build custom compressor nếu benchmark chứng minh cần.
- **P8–P10 UI / Skin Factory:** ưu tiên mature component libraries, schema-driven UI,
  animation/icon libraries và patch/diff/versioning primitives; Kafka tự viết UI
  Contract + Skin schema + selection-to-component mapping.
- **P11 Mobile:** ưu tiên Flutter hoặc React Native/Expo tùy UI stack đã chọn; không viết
  native Android/iOS riêng nếu cross-platform framework đáp ứng.

### Gate trước khi nhận dependency
Mỗi repo/lib phải được đánh giá tối thiểu: license, maintenance/activity, security model,
API stability, resource cost, offline/local fit, Windows/Linux support, extensibility,
test coverage, migration/exit cost. Nếu không đạt thì mới cân nhắc build thay thế.

---
*Danh mục file: `ARCHITECTURE_PAPER.md` · `MACHINE_BOOTSTRAP.md` · `DEVELOPMENT_LIFECYCLE.md` ·
`SPEC_verification-layer.md` · `LOCAL_AI_OPTIMIZATION.md` · `HARDWARE_PLAN.md` ·
`EXECUTION_TASKS.md` · `IDEA_BACKLOG.md` · `SKILL_INVENTORY.md` ·
`KAFKA_LIFE_SUPPORT_IDEAS.md` · `personal-ai/` (monorepo).*
