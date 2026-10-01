# Bản thiết kế vòng phát triển — Dự án Personal AI (Kafka + DRWF)

Ngày: 2026-09-21. Cập nhật kiến trúc provider: 2026-10-01.
Tài liệu này mô tả (A) vòng phát triển của HỆ THỐNG TỔNG THỂ và (B) vòng phát triển
RIÊNG của DRWF. Đây là tài liệu định hướng, cập nhật khi kiến trúc thay đổi.

---

## Nguyên tắc nền tảng (áp cho cả hai)

1. **Máy phụ để lên ý tưởng + test nhỏ; máy chính để chạy thật.** Mọi lỗi phải
   giải quyết trên máy phụ trước khi đưa lên máy chính.
2. **Local-first + provider-agnostic.** Direct Local Adapter gọi Ollama độc lập.
   LiteLLM/cloud/multi-provider là enhancement, không phải dependency lõi.
3. **"Học dữ liệu của tôi" = RAG/memory, KHÔNG phải train model.** Fine-tune chỉ
   dành cho hành vi (giọng Kafka), không dành cho kiến thức cá nhân.
4. **Tool lại, đừng viết lại.** Dùng thư viện chín muồi cho chân-tay; chỉ tự viết
   phần độc nhất và abstraction tối thiểu cần để giữ invariants.
5. **Deterministic control quanh LLM.** LLM không tự quyết kết quả; code quyết.
6. **Verification:** deterministic/executable/structural trước; LLM/cross-model cuối.
   Contract đóng băng là authority.

Nguồn chân lý provider/budget: `architecture/MODEL_PROVIDER_STRATEGY.md`.

---

## A. VÒNG PHÁT TRIỂN HỆ THỐNG TỔNG THỂ

### Kiến trúc đích (layer)

```text
Bạn (voice/text)
   ↓
KAFKA            — persona + STT + TTS
   ↓
MEMORY           — mem0
   ↓
INTENT ROUTING   — task đơn giản → tool; task khó → DRWF
   ↓
DRWF / TOOL CALLS
   ↓
Provider Interface
   ├─ Direct Local Adapter → Ollama local
   └─ LiteLLM Adapter (optional)
        ├─ Command Code Provider API
        ├─ OpenAI / Anthropic / Gemini
        └─ future providers

MCP servers — Calendar / Gmail / GitHub / filesystem
```

**Không được triển khai:** `Kafka → LiteLLM → Ollama` như đường duy nhất.

### Các phase (mỗi phase tạo giá trị độc lập, làm tuần tự)

**Phase 0 — Chuẩn hóa nền**
- Chuẩn hóa DRWF, steering và monorepo.
- Kết quả: nền sạch, hai project cùng repo nhưng track riêng.

**Phase 1 — Provider abstraction + local-first + optional LiteLLM**

Thứ tự bắt buộc:
1. Định nghĩa `Provider Interface` nội bộ.
2. Implement `Direct Local Adapter -> Ollama`.
3. Test end-to-end khi LiteLLM KHÔNG chạy và không có cloud network.
4. Implement `LiteLLM Adapter` cho external providers.
5. Thêm per-role routing / optional fallback / telemetry.
6. Thêm Command Code Provider API như optional provider khi cần.

Acceptance criterion tối thiểu:

> Given LiteLLM is unavailable, Kafka can still execute an inference request through
> the Direct Local Adapter using Ollama.

Kết quả: local baseline không phụ thuộc gateway; provider ngoài tăng capability nhưng
không biến thành single point of failure.

**Phase 2 — Memory cho Kafka (mem0)**
- Gắn mem0 làm lớp nhớ; không train model để nạp facts.
- Kết quả: Kafka nhớ dữ liệu người dùng, đổi model không mất trí nhớ.

**Phase 3 — Kafka gọi được tool thật (MCP)**
- Cắm MCP server, thêm intent routing: câu đơn giản → tool; task khó → DRWF.
- Kết quả: Kafka từ chatbot thành personal assistant làm được việc.

**Phase 4 — Long-running / automation (scheduler tự xây)**
- Cron/webhook/heartbeat cho daily brief và event reactions.
- **Sản phẩm Kafka KHÔNG phụ thuộc KiroCrew.** Kiro/Codex/Command Code CLI là công cụ
  phát triển; runtime automation dùng scheduler của sản phẩm.
- Scheduler là môi trường chạy nền; DRWF là workflow chuyên biệt. Không lồng
  orchestrator trong orchestrator.

**Phase 5 — (Tùy chọn, muộn) Fine-tune hành vi**
- Chỉ khi prompt không giữ nổi persona → LoRA voice mỏng.
- Không fine-tune facts.

### Cổng chuyển phase

Không sang phase sau khi phase trước chưa: (a) chạy end-to-end, (b) có test tối thiểu,
(c) đã thử trên máy phụ. Riêng Phase 1, test LiteLLM-off là cổng bắt buộc.

---

## B. VÒNG PHÁT TRIỂN RIÊNG CỦA DRWF

DRWF là engine deterministic. Vòng phát triển của nó tách 2 level:
- **Build-time:** phát triển source DRWF bằng Spec + Steering + coding tools.
- **Runtime:** DRWF chạy task người dùng.

Kiro/Codex/Command Code CLI có thể hỗ trợ build-time nhưng không trở thành runtime
orchestrator của DRWF/Kafka.

### Vòng lặp phát triển một feature DRWF

```text
1. Spec       .kiro/specs/<feature>/{requirements,design,tasks}.md
2. Steering   .kiro/steering/{architecture,agent-rules,schema-rules,testing}.md
3. Implement  sửa workflow_core/ theo tasks
4. Test       mỗi gate mới: unit + invalid-schema + integration
5. Gen schema python -m workflow_core.gen_schemas
6. Verify     ruff + mypy + pytest --cov
```

### Trạng thái hiện tại

- Lõi đúng định hướng: safe_parse, merge tự tính, worker không tự duyệt,
  gate enforce khi parse, debate có giới hạn.

### Backlog cải tiến DRWF (ưu tiên giảm dần)

1. **[ĐÃ VÁ] Lỗ hổng test_evidence.** Còn lại: test_runner thật + integration tests.
2. **Topo-sort modules theo depends_on + song song** khi có nhu cầu/nodes.
3. **Checker per-module + provider khác Worker khi có thể**, nhưng multi-model là
   enhancement; verification core vẫn chạy được với 1 local model.
4. **Provider Interface + Direct Local Adapter + LiteLLM Adapter** theo Phase 1.
5. **Debate:** cho `defend` một vòng đối chất trước khi escalate.
6. Vặt: `_extract_json`, responses API, LOG_DIR, import vòng.

### Bất biến của DRWF (Steering — không được phá)

- `orchestrator.py` phải deterministic.
- LLM không bao giờ quyết định merge.
- Mọi output model phải validate qua pydantic trước khi dùng.
- Output model lỗi không được crash cả pipeline.
- Clarifier không implement; Consultant không sửa code; Worker không tự duyệt;
  Checker không sửa implementation.
- Mỗi gate mới bắt buộc có unit + invalid-schema + integration test.

### Bất biến Verification Layer (v0.1)

- **Inv 6 — Contract is authority:** implementation/test/reviewer/self-report không
  ghi đè acceptance criterion đã đóng băng.
- **Inv 7 — Evidence must trace to intent:** mọi AC bắt buộc phải có evidence hiện hành.
- **Inv 8 — No silent ambiguity resolution:** Contract Gate không tự giải mơ hồ vật chất.
- **Verification order:** deterministic → executable → structural → LLM/cross-model.
- Multi-model là enhancement, KHÔNG phải dependency.

Roadmap verification: test_runner thật → Contract → Contract Gate → AC↔Evidence
traceability → merge gate mới → USE IT → observed failure dẫn đường v0.2.

---

## C. Command Code / Codex / budget boundary

- **ChatGPT Plus/Codex ($20/tháng):** development tooling, không phải runtime API contract.
- **Command Code GOAT ($10/tháng):** có thể là development CLI, specialized coding
  executor, hoặc optional runtime provider; ba vai trò tách biệt.
- **LiteLLM OSS ($0 license):** optional gateway.
- **Ollama/local:** baseline runtime.
- **Fixed total:** $30/tháng.
- **PAYG:** chưa mua; chỉ thêm theo usage/cap thực tế.

Chi tiết và source of truth: `architecture/MODEL_PROVIDER_STRATEGY.md`.
