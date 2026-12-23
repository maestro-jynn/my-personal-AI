# Task thực thi — giai đoạn code trên máy chính (Personal AI: Kafka + DRWF)

> **Ưu tiên mới 2026-11-19:** làm Kafka friend companion trước với Qwen3.5-9B Q4 (`qwen3.5:9b-q4_K_M`);
> DRWF Core tích hợp sau như harness. Xem [KAFKA_COMPANION_DESIGN.md](KAFKA_COMPANION_DESIGN.md).
> Các task và thứ tự backend-first bên dưới là backlog/lộ trình trước quyết định này;
> không dùng để chặn companion slice. Phần cứng hiện tại theo HARDWARE_PLAN.md.

Ngày gốc: 2026-09-26; cập nhật companion: 2026-12-23. Đây là backlog legacy cho DRWF/backend, không phải thứ tự phase companion. Phần cứng 4GB trong bản gốc đã lỗi thời; dùng máy chính hiện tại theo `HARDWARE_PLAN.md`.

Trạng thái: [ ] chưa làm · [~] đang làm · [x] xong

---

## Nhóm 0 — Nền (làm trước tiên)

- [ ] **T0.1 — Local baseline + Phase 0/2 smoke.** Trên PC đích, tạo Git baseline cục bộ và branch riêng; chạy `scripts/setup.ps1` (TextOnly), đặt `MODEL_NAME=qwen3.5:9b-q4_K_M`, tải model, ghi `ollama show --modelfile`/digest, chạy `doctor.py` xanh; lưu transcript thật từ `python packages/kafka-app/Main.py`. *DoD:* model chính xác và digest đã ghi, doctor xanh, ít nhất một transcript có prompt/model/runtime version. Đây là local gate; không được đánh dấu xong bằng thay đổi GitHub đơn thuần.
- [ ] **T0.2 — Cân nhắc nâng RAM** (thêm 1 thanh, slot còn trống → 24–32GB). *DoD:*
  quyết định có nâng hay không, ghi vào HARDWARE_PLAN.

## Nhóm 1 — Đóng lỗ hổng test_evidence (P0 verification)

- [ ] **T1.1 — Viết `test_runner` thật.** Hàm `test_runner(artifact)->{'total','passed',
  'failed'}` chạy pytest THẬT trên code Worker sinh ra (subprocess/sandbox). Cắm vào
  `verify_test_evidence` (seam đã có). *DoD:* runner chạy pytest thật, trả số liệu thật.
- [ ] **T1.2 — Nối vào pipeline.** `run_pipeline(..., test_runner=my_runner)`. *DoD:*
  smoke test đã có (no-runner=blocked, verified-pass=merge, verified-fail=blocked) vẫn
  đúng với runner THẬT, không phải giả.

## Nhóm 2 — LiteLLM (backlog DRWF cũ; không phải Phase 1 companion)

Model routing này không còn được biện minh bằng giới hạn RTX 3050 4GB. Chỉ mở khi benchmark/role thực tế cho thấy cần routing.

- [ ] **T2.1 — Dựng LiteLLM proxy** một endpoint OpenAI-compatible; khai model_list:
  local Ollama (qwen 3b) + cloud (Gemini free / OpenAI). *DoD:* gọi 1 base_url ra được
  cả local lẫn cloud.
- [ ] **T2.2 — Per-role routing.** Clarifier→model rẻ, Header/Consultant→mạnh,
  Worker→coder, Checker→KHÁC Worker. *DoD:* mỗi role đọc provider riêng.
- [ ] **T2.3 — Fallback Ollama khi mất mạng/hết quota.** *DoD:* rút mạng → pipeline vẫn
  chạy bằng local (giảm chất lượng, không chết).
- [ ] **T2.4 — Trỏ `agent_adapter` của DRWF về LiteLLM**, bỏ code routing tự viết.
  *DoD:* DRWF chỉ còn 1 base_url; test cũ vẫn xanh.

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

> **Cập nhật 2026-10-05:** roadmap tổng thể ưu tiên backend-first. Các task T0–T7 bên
> trên vẫn là backlog kỹ thuật hợp lệ, nhưng không còn là thứ tự ưu tiên cấp hệ thống.

```
P1 Backend Core
→ P2 Node Runtime + Health/Spec/Work Observability
→ P3 Storage Architecture
→ P4 Security + Red-Team Harness
→ P5 Access Control & Delegation
→ P6 Model Optimization
→ P7 Token/Context Optimization
→ P8 UI Contract
→ P9 Frontend/UI Runtime
→ P10 Skin Factory
→ P11 Mobile Companion
```

**Rule:** không bắt đầu P8–P11 trước khi các contract P1–P7 đủ ổn định để tránh UI
khóa cứng backend. Reliability + security + observability trước optimization; model/token
optimization trước frontend. Node mới phải plug vào cùng Worker/Observability contract,
không tạo nhánh kiến trúc riêng.

## Backlog DRWF gốc (xen vào khi thuận tiện, không chặn đường chính)
- depends_on / topo-sort + song song (mở khi có node thứ 2 — v2).
- Checker per-module + ép provider khác Worker (khớp T2.2).
- Debate "defend" một vòng đối chất.
- Vặt: _extract_json fence, _OpenAIClient responses API, LOG_DIR cấu hình, import vòng.
