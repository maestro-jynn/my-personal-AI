# Task thực thi — giai đoạn code trên máy chính (Personal AI: Kafka + DRWF)

Ngày: 2026-09-26. Khung thiết kế đã xong (xem các file trong `docs/`). File này là
danh sách task CÓ THỨ TỰ để thực thi khi lên máy chính. Làm tuần tự; mỗi task có
tiêu chí "xong" (Definition of Done). Ràng buộc phần cứng: RTX 3050 4GB VRAM → dùng
local làm baseline và cloud/provider ngoài như enhancement (xem `HARDWARE_PLAN.md` và
`architecture/MODEL_PROVIDER_STRATEGY.md`).

Trạng thái: [ ] chưa làm · [~] đang làm · [x] xong

---

## Nhóm 0 — Nền (làm trước tiên)

- [ ] **T0.1 — Dựng môi trường trên máy chính.** Copy `personal-ai/` sang máy chính,
  chạy `scripts/setup.ps1`, điền `.env`, `ollama pull qwen2.5:3b`, chạy `doctor.py`
  đến khi xanh. *DoD:* `python packages/kafka-app/Main.py` chạy được; `pytest` trong
  `packages/drwf` pass.
- [ ] **T0.2 — Cân nhắc nâng RAM** (thêm 1 thanh, slot còn trống → 24–32GB). *DoD:*
  quyết định có nâng hay không, ghi vào HARDWARE_PLAN.

## Nhóm 1 — Đóng lỗ hổng test_evidence (P0 verification)

- [ ] **T1.1 — Viết `test_runner` thật.** Hàm `test_runner(artifact)->{'total','passed',
  'failed'}` chạy pytest THẬT trên code Worker sinh ra (subprocess/sandbox). Cắm vào
  `verify_test_evidence` (seam đã có). *DoD:* runner chạy pytest thật, trả số liệu thật.
- [ ] **T1.2 — Nối vào pipeline.** `run_pipeline(..., test_runner=my_runner)`. *DoD:*
  smoke test đã có (no-runner=blocked, verified-pass=merge, verified-fail=blocked) vẫn
  đúng với runner THẬT, không phải giả.

## Nhóm 2 — Provider Interface + Direct Local Adapter + LiteLLM (Phase 1)

Nguồn chân lý: `architecture/MODEL_PROVIDER_STRATEGY.md`.

**Bất biến:** Ollama local phải chạy độc lập với LiteLLM. KHÔNG triển khai kiến trúc
`Kafka → LiteLLM → Ollama` như đường duy nhất.

- [ ] **T2.1 — Định nghĩa Provider Interface nội bộ.** Chuẩn hóa request/response,
  availability/error và capability tối thiểu để Kafka/DRWF không phụ thuộc SDK của
  từng provider. *DoD:* Kafka Core gọi qua interface, chưa cần biết Ollama/LiteLLM.
- [ ] **T2.2 — Direct Local Adapter → Ollama.** Implement adapter gọi Ollama trực tiếp
  (qwen local) mà không qua LiteLLM. *DoD:* inference local chạy end-to-end khi máy
  không có LiteLLM process và không có mạng.
- [ ] **T2.3 — Test bất biến local-first.** Tắt/không chạy LiteLLM rồi chạy smoke/integration
  test qua Direct Local Adapter. *DoD:* `Given LiteLLM unavailable → Kafka vẫn inference
  được qua Ollama direct`; test này phải nằm trong suite để chống regression.
- [ ] **T2.4 — Dựng LiteLLM Adapter/proxy** như gateway TÙY CHỌN cho external providers
  (Command Code Provider API / OpenAI / Anthropic / Gemini / provider tương lai).
  *DoD:* Kafka/DRWF có thể chọn LiteLLM Adapter qua cùng Provider Interface; bỏ LiteLLM
  không làm mất đường local.
- [ ] **T2.5 — Per-role routing qua LiteLLM Adapter.** Clarifier→model rẻ,
  Header/Consultant→mạnh, Worker→coder, Checker→khác Worker khi có provider phù hợp.
  *DoD:* role policy chọn provider/model ngoài Kafka Core; multi-model là enhancement,
  không phải dependency của verification.
- [ ] **T2.6 — Failure/fallback policy.** LiteLLM/provider ngoài lỗi hoặc hết quota thì
  policy có thể chuyển sang Direct Local Adapter nếu task cho phép. *DoD:* mất mạng / tắt
  LiteLLM → pipeline không chết chỉ vì gateway; lỗi được log rõ, không silent reroute làm
  thay đổi contract/merge decision.
- [ ] **T2.7 — Command Code integration tách vai trò.** Ghi rõ và implement riêng khi cần:
  (A) CLI = development tool, (B) coding executor = thực thi job repo, (C) Provider API =
  optional inference provider sau LiteLLM Adapter. *DoD:* không có code nào coi Command
  Code là top-level orchestrator của Kafka.
- [ ] **T2.8 — Usage/budget telemetry.** Theo dõi usage của provider ngoài, đặc biệt
  Command Code GOAT; fixed budget hiện tại = ChatGPT Plus/Codex $20 + GOAT $10 +
  LiteLLM OSS $0 = $30/tháng. *DoD:* có số liệu credit/cap thực tế trước khi cân nhắc PAYG.

## Nhóm 3 — Verification Layer v0.1 (Vertical Slice)

Theo `SPEC_verification-layer.md`. CHỈ làm phần v0.1, KHÔNG hidden/mutation/property.

- [ ] **T3.1 — Data contracts pydantic:** RequirementProvenance, AcceptanceCriterion
  (có `verifies`), VerificationContract (có `unresolved_constraints`, `risk`),
  VerificationEvidence (có `code_fingerprint`). *DoD:* parse + validator + test schema.
- [ ] **T3.2 — Contract Gate (risk-scaled).** Kiểm completeness/ambiguity/testability;
  Inv 8: mơ hồ → `UNRESOLVED_CONSTRAINT`, KHÔNG tự giải. LOW auto-freeze, HIGH/CRITICAL
  cần human confirm. *DoD:* "fast" → NOT_TESTABLE; task LOW không bị bắt viết AC formal.
- [ ] **T3.3 — code_fingerprint + stale check.** *DoD:* evidence của code cũ không dùng
  merge được code mới (STALE_EVIDENCE → verify lại).
- [ ] **T3.4 — Merge gate mới + Traceability Matrix.** "all required AC verified" thay
  "all tests pass". *DoD:* thiếu evidence 1 required AC → BLOCKED_UNVERIFIED_REQUIREMENT
  dù pytest 100% pass.

## Nhóm 4 — Kafka: phần NGHE (STT) trước phần NÓI

- [ ] **T4.1 — Đổi STT sang PhoWhisper** (bản tiếng Việt), giữ engine faster-whisper.
  *DoD:* nhận diện tiếng Việt tốt hơn rõ rệt so với whisper `small` gốc.
- [ ] **T4.2 — initial_prompt = hội thoại gần + hotwords** (thuật ngữ hay dùng).
  *DoD:* giảm nghe nhầm danh từ riêng.
- [ ] **T4.3 — VAD + tắt condition_on_previous_text** (chống ảo giác/lặp). *DoD:* hết
  hiện tượng tự sinh câu rác.

## Nhóm 5 — Intent Router + module hóa (chống loãng context)

- [ ] **T5.1 — Router tường minh trước.** Khớp từ khóa / phân loại rõ + fallback HỎI LẠI
  khi confidence thấp (kiểu Alexa; xem #17). *DoD:* câu mơ hồ → Kafka hỏi lại, không
  đoán bừa.
- [ ] **T5.2 — Module registry.** Mỗi module (tarot, chứng khoán...) khai "tôi xử lý câu
  loại nào" + nạp theo yêu cầu (lazy). *DoD:* chỉ module liên quan vào context.

## Nhóm 6 — Voice real-time (nâng trải nghiệm, sau khi nghe/nói ổn)

- [ ] **T6.1 — Chuyển pipeline voice từ tuần tự sang streaming** (nghe/nghĩ/nói chồng
  lấn, cho phép ngắt lời). Tham khảo kimjammer/Neuro, proj-airi (xem #16). *DoD:* độ trễ
  cảm nhận giảm rõ; ngắt lời được.
- [ ] **T6.2 — (sau) Nâng TTS** Piper → VibeVoice/Orpheus nếu cần giọng tốt hơn (#4).

## Nhóm 7 — Memory (Phase 2) — nền cho các ý tưởng tác vụ

- [ ] **T7.1 — Gắn mem0** làm lớp nhớ "học theo ngày". *DoD:* Kafka nhớ được dữ liệu
  người dùng qua các phiên, đổi model không mất trí nhớ.

---

## Thứ tự khuyến nghị & lý do
```
T0 (nền) → T1 (đóng lỗ hổng verified)
→ T2.1 Provider Interface → T2.2 Direct Local Adapter → T2.3 test local-first
→ T2.4 LiteLLM Adapter → T2.5–T2.8 provider/routing/telemetry
→ T3 (verification v0.1) → T4 (nghe) → T5 (router/module) → T6 (voice real-time)
→ T7 (memory) → USE IT → observed failure dẫn đường v0.2
```
Reliability trước optimization. **Direct local trước gateway ngoài** để local-first là
behavior có test, không chỉ là documentation. Các tầng nâng cao
(hidden tests/mutation/property, node phân tán v2, parallel module) chỉ mở khi có failure
thật hoặc có phần cứng — KHÔNG xây trước.

## Backlog DRWF gốc (xen vào khi thuận tiện, không chặn đường chính)
- depends_on / topo-sort + song song (mở khi có node thứ 2 — v2).
- Checker per-module + ép provider khác Worker khi provider diversity sẵn có; không biến
  cross-model thành dependency verification.
- Debate "defend" một vòng đối chất.
- Vặt: _extract_json fence, _OpenAIClient responses API, LOG_DIR cấu hình, import vòng.
