# Bản thiết kế vòng phát triển — Dự án Personal AI (Kafka + DRWF)

Ngày: 2026-09-21. Tài liệu này mô tả (A) vòng phát triển của HỆ THỐNG TỔNG THỂ
và (B) vòng phát triển RIÊNG của DRWF. Đây là tài liệu định hướng, cập nhật khi
kiến trúc thay đổi.

---

## Nguyên tắc nền tảng (áp cho cả hai)

1. **Máy phụ để lên ý tưởng + test nhỏ; máy chính để chạy thật.** Mọi lỗi phải
   giải quyết trên máy phụ trước khi đưa lên máy chính.
2. **Cloud API + local fallback.** Có mạng/key thì dùng model mạnh; mất mạng thì
   tụt về Ollama local. Không phụ thuộc một provider.
3. **"Học dữ liệu của tôi" = RAG/memory, KHÔNG phải train model.** Fine-tune chỉ
   dành cho hành vi (giọng Kafka), không dành cho kiến thức cá nhân.
4. **Tool lại, đừng viết lại.** Dùng thư viện chín muồi cho chân-tay (routing,
   memory, tools); chỉ tự viết phần độc nhất (lõi kỷ luật của DRWF).
5. **Deterministic control quanh LLM.** LLM không tự quyết kết quả; code quyết.

---

## A. VÒNG PHÁT TRIỂN HỆ THỐNG TỔNG THỂ

### Kiến trúc đích (layer)

```
Bạn (voice/text)
   ↓
KAFKA            — persona + STT (faster-whisper) + TTS (Piper)   [ĐÃ CÓ]
   ↓
MEMORY           — mem0: nhớ dữ liệu của bạn, cập nhật theo ngày   [THÊM]
   ↓
INTENT ROUTING   — task đơn giản → tool thẳng; task khó → DRWF     [THÊM]
   ↓
DRWF             — orchestrator có gate cho task cần độ tin cậy cao [ĐÃ CÓ, cải tiến]
   ↓
LiteLLM          — routing đa provider + per-role + fallback Ollama [THÊM, thay code tự viết]
   ↓                ↓
Ollama local     Cloud API (Gemini free / OpenAI / Anthropic)
   ↑
MCP servers      — Calendar / Gmail / GitHub / filesystem          [THÊM, cắm sẵn]
```

### Các phase (mỗi phase tạo giá trị độc lập, làm tuần tự)

**Phase 0 — Chuẩn hóa nền (đang làm)**
- Chuẩn hóa DRWF (xem mục B), thêm `.kiro/steering/` đóng băng triết lý.
- Gộp hai project thành monorepo, đổi tên `vscode/` → `kafka-app/`.
- Kết quả: nền sạch, hai project cùng repo nhưng track riêng.

**Phase 1 — Thay lớp LLM bằng LiteLLM**
- Bỏ code routing tự viết trong `agent_adapter.py`, trỏ về một LiteLLM endpoint.
- Cấu hình per-role (Clarifier rẻ, Header/Consultant mạnh, Worker coder,
  Checker khác Worker) + fallback Ollama khi mất mạng.
- Kết quả: đa provider + đối chiếu thật + offline fallback, ít code hơn.

**Phase 2 — Memory cho Kafka (mem0)**
- Gắn mem0 làm lớp nhớ; bỏ ý tự viết RAG / train model.
- Kết quả: Kafka nhớ dữ liệu của bạn, cập nhật theo ngày, đổi model không mất trí nhớ.

**Phase 3 — Kafka gọi được tool thật (MCP)**
- Cắm 1 MCP server đầu tiên (Calendar), rồi mở rộng Gmail/GitHub/file.
- Thêm lớp intent routing: câu đơn giản → tool thẳng; task khó → DRWF.
- Kết quả: Kafka từ chatbot thành personal assistant làm được việc.

**Phase 4 — Long-running / automation (SCHEDULER TỰ XÂY — KHÔNG dùng KiroCrew trong sản phẩm)**
- Cron/webhook/heartbeat: daily brief, phản ứng sự kiện (CI fail → báo). Tự xây lớp
  scheduler riêng (cron nền / APScheduler / systemd timer / event bus đơn giản).
- **QUYẾT ĐỊNH KIẾN TRÚC (2026-09-26): SẢN PHẨM Kafka KHÔNG phụ thuộc KiroCrew.**
  KiroCrew chỉ là công cụ PHÁT TRIỂN (thiết kế/research/tài liệu), không phải runtime
  của sản phẩm. Mọi automation trong sản phẩm chạy trên scheduler tự xây.
- QUAN TRỌNG: scheduler = môi trường chạy nền, DRWF = workflow chuyên biệt. KHÔNG lồng
  orchestrator trong orchestrator (nguyên tắc này vẫn giữ, chỉ đổi tên lớp môi trường).

**Phase 5 — (Tùy chọn, muộn) Fine-tune hành vi**
- Chỉ khi prompt không giữ nổi giọng Kafka nhất quán → một LoRA voice mỏng.
- Không bao giờ fine-tune để nạp facts.

### Cổng chuyển phase
Không sang phase sau khi phase trước chưa: (a) chạy được end-to-end, (b) có test
tối thiểu, (c) đã thử trên máy phụ.

---

## B. VÒNG PHÁT TRIỂN RIÊNG CỦA DRWF

DRWF là engine deterministic. Vòng phát triển của nó tách 2 level:

- **Build-time** (bạn phát triển source DRWF): dùng Kiro Spec + Steering.
- **Runtime** (DRWF chạy task người dùng): Clarifier → ... → Checker.
KHÔNG nhầm hai level: Spec quản lý việc PHÁT TRIỂN DRWF, không thay thế DRWF.

### Vòng lặp phát triển một feature DRWF

```
1. Spec       .kiro/specs/<feature>/{requirements,design,tasks}.md
2. Steering   .kiro/steering/{architecture,agent-rules,schema-rules,testing}.md
                 (đóng băng triết lý — agent coding không được phá)
3. Implement  sửa workflow_core/ theo tasks
4. Test       mỗi gate mới cần: unit + invalid-schema test + integration
5. Gen schema python -m workflow_core.gen_schemas (KHÔNG sửa schema/ tay)
6. Verify     ruff + mypy + pytest --cov
```

### Trạng thái hiện tại (đã review)
- Lõi ĐÚNG định hướng: safe_parse, merge tự tính, worker không tự duyệt,
  gate enforce khi parse, debate có giới hạn. Test suite chứng minh 7 lỗi cũ
  không tái diễn.

### Backlog cải tiến DRWF (ưu tiên giảm dần)

1. **[ĐÃ VÁ] Lỗ hổng test_evidence.** Worker/Checker từng nhận số test do LLM
   tự khai. Đã thêm `AutomatedTestEvidence.source (verified|self_reported)`,
   `compute_merge_decision` chặn merge nếu chưa `verified`, và seam
   `verify_test_evidence(artifact, logger, test_runner)`.
   CÒN LẠI trên máy chính: viết `test_runner` thật (pytest sandbox) + cập nhật
   3 integration test cũ (giờ đúng ra phải `blocked` khi không có runner).
2. **Topo-sort modules theo depends_on + chạy song song** nhánh độc lập
   (graph đã validate nhưng runtime chạy tuần tự — đang lãng phí).
3. **Checker per-module + ép provider khác Worker** (khớp LiteLLM per-role).
4. **Thay routing tự viết bằng LiteLLM** (Phase 1 tổng thể).
5. **Debate: cho "defend" một vòng đối chất** trước khi escalate.
6. Vặt: `_extract_json` fence nhiều block; `_OpenAIClient` dùng responses API;
   LOG_DIR cấu hình được; gỡ import vòng adapter↔orchestrator.

### Bất biến của DRWF (Steering — không được phá)
- `orchestrator.py` phải deterministic.
- LLM không bao giờ quyết định merge.
- Mọi output model phải validate qua pydantic trước khi dùng.
- Output model lỗi không bao giờ được crash cả pipeline.
- Clarifier không implement; Consultant không sửa code; Worker không tự duyệt;
  Checker không sửa implementation.
- Mỗi gate mới bắt buộc có unit + invalid-schema + integration test.

### Bất biến Verification Layer (v0.1 — xem `SPEC_verification-layer.md`)
- **Inv 6 — Contract is authority:** không implementation/test/reviewer/self-report nào
  ghi đè một acceptance criterion đã đóng băng.
- **Inv 7 — Evidence must trace to intent:** task chưa verified trừ khi MỌI AC bắt buộc
  có bằng chứng hiện hành, chạy độc lập ("all AC verified", không phải "all tests pass").
- **Inv 8 — No silent ambiguity resolution:** Contract Gate được từ chối/gắn cờ, KHÔNG
  tự giải quyết mơ hồ vật chất ("fast" → UNRESOLVED_CONSTRAINT, không tự thành p95<500ms).
- Triết lý bổ sung: **deterministic evidence around probabilistic intelligence.**
- Nguyên tắc: verification effort tỉ lệ SEMANTIC RISK (impact), không phải task size/LOC.
- Multi-model là enhancement, KHÔNG phải dependency: verification chạy được trên 1 model
  local nếu đạt tối thiểu fresh_context + no_worker_reasoning + frozen_contract.

Roadmap verification: NOW (test_runner thật → Contract → Contract Gate → AC↔Evidence
traceability → merge gate mới) → USE IT → observed failure dẫn đường v0.2 (hidden tests /
property / mutation / cross-model — Optional Validators, không vào core).
