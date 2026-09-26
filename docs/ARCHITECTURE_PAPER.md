# Personal AI Operating Layer — Kiến trúc ghép Kafka + DRWF

**Paper thiết kế tổng thể** · Tác giả: nxbac · Ngày: 2026-09-23 · Trạng thái: Draft v2

> Tài liệu này tổng hợp toàn bộ phân tích và quyết định của dự án. Các tài liệu
> con: `DEVELOPMENT_LIFECYCLE.md`, `LOCAL_AI_OPTIMIZATION.md`, `SKILL_INVENTORY.md`,
> `IDEA_BACKLOG.md`, `SPEC_verification-layer.md`, và `CORE_REVIEW.md`. Lưu ý:
> `CORE_REVIEW.md` KHÔNG nằm cạnh paper này — nó ở trong bản DRWF tại
> `personal-ai/packages/drwf/docs/CORE_REVIEW.md`.

---

## Abstract

Dự án ghép hai hệ thống sẵn có thành một *personal AI operating layer*:
**Kafka** — trợ lý giọng nói có tính cách, chạy Ollama/Qwen local (STT
faster-whisper, TTS Piper) — và **DRWF** (Deterministic multi-agent Workflow) —
orchestrator đa-agent với contract pydantic và các gate quyết định deterministic.
Luận điểm trung tâm: hai project không thay thế nhau mà là **hai tầng** — Kafka là
*gương mặt/giọng nói*, DRWF là *engine ra quyết định có kỷ luật*. Bao quanh là ba
lớp tái sử dụng (memory, tool, model-routing) cho phép hệ thống "học dữ liệu người
dùng theo thời gian" **mà không cần train model**. Nguyên tắc nền: *deterministic
control quanh LLM* — LLM không bao giờ tự quyết định kết quả.

---

## 1. Bối cảnh & Vấn đề

Một trợ lý AI cá nhân cần bốn năng lực: giao tiếp, nhớ dữ liệu riêng, làm việc
thật (thao tác app/data), và suy nghĩ có kỷ luật cho task khó. Không project đơn
lẻ nào có đủ. Kafka mạnh giao tiếp; DRWF mạnh kỷ luật; nhớ và thao tác là khoảng
trống chung.

**Ba hiểu lầm đã loại bỏ:**

| Hiểu lầm | Thực tế |
|---|---|
| Train model local để nó "nhớ dữ liệu của tôi" | Nhớ = RAG/memory; fine-tune chỉ cho *hành vi*, không cho *kiến thức* |
| Kafka vs DRWF là hai lựa chọn thay thế | Hai TẦNG: persona trên, engine dưới |
| Chồng Crew + DRWF là xong | Lồng orchestrator trong orchestrator → không rõ ai có quyền, khó debug |

---

## 2. Kiến trúc tổng thể

### 2.1 Layer view (mermaid)

```mermaid
flowchart TD
    U[Bạn: voice/text] --> K[KAFKA<br/>Persona + STT + TTS]
    K --> M[MEMORY / mem0<br/>nhớ theo ngày]
    M --> R{INTENT ROUTING}
    R -- task đơn giản --> T[MCP tools]
    R -- task khó --> D[DRWF orchestrator]
    D --> T
    D --> L[LiteLLM router]
    T --> L
    L --> O[Ollama local]
    L --> C[Cloud API]
    O -. fallback .-> L
```

### 2.2 Vai trò từng mảnh (một câu)

- **Model (Qwen/…)** = bộ não thuê — thay được.
- **Kafka** = giọng của bạn (persona + STT + TTS).
- **Memory** = trí nhớ của bạn — tài sản thật, độc lập model.
- **MCP** = bàn tay (Calendar/Gmail/GitHub/file).
- **DRWF** = kỷ luật tư duy cho task cần độ tin cậy cao.
- **LiteLLM** = tầng chọn não + fallback.
- **Steering/Spec** = luật sống & cách tiến hóa hệ thống.

Điểm cốt lõi: hệ thống "thuộc về bạn" nằm ở ba lớp memory + persona + tools bao
quanh model, KHÔNG ở việc sở hữu một model train riêng. Model là động cơ thay
được; ba lớp kia là chiếc xe.

---

## 3. DRWF — engine ra quyết định

### 3.1 Runtime pipeline

```mermaid
flowchart TD
    A[User request] --> CL[Clarifier]
    CL --> CG{clarify_gate}
    CG -- ask_user/block --> ESC[escalate to user]
    CG -- proceed --> DB[Header ⇄ Consultant<br/>debate ≤3 vòng]
    DB --> CON[Conclusion<br/>pydantic-validated]
    CON --> PG{plan_gate + hard_block_check}
    PG -- fail --> ESC
    PG -- pass --> MS[Module split]
    MS --> PF{Worker preflight_gate}
    PF -- pass --> WK[Worker implement]
    WK --> VF[verify_test_evidence<br/>CHẠY TEST THẬT]
    VF --> CK[Checker độc lập]
    CK --> MD{compute_merge_decision<br/>tự tính, không tin 'passed'}
    MD -- verified + no blocking + reviewer≠worker --> MG[merge]
    MD -- else --> BL[blocked + route]
```

### 3.2 Hai level tách biệt

```
BUILD-TIME  (phát triển source DRWF):  Spec → Steering → Implement → Test → gen_schemas → verify
RUNTIME     (DRWF chạy task):          Clarifier → Header⇄Consultant → Worker → Checker → merge/block
```
Kiro Spec quản lý *việc phát triển* DRWF; nó KHÔNG phải runtime của DRWF.

### 3.3 Bất biến (Steering)

1. `orchestrator.py` phải deterministic.
2. LLM không bao giờ quyết định merge.
3. Mọi output model validate qua pydantic trước khi dùng.
4. Output model lỗi không được crash cả pipeline.
5. Clarifier không implement; Consultant không sửa code; Worker không tự duyệt;
   Checker không sửa implementation.
6. Mỗi gate mới bắt buộc có unit + invalid-schema + integration test.

---

## 4. Đánh giá hiện trạng DRWF (đã review code)

**Đúng định hướng:** safe_parse mọi output; `CheckerResult` không có field `passed`;
merge tự tính; worker không tự duyệt; gate enforce ngay khi parse; debate giới hạn
3 vòng. Test suite chứng minh 7 lỗi bản trước không tái diễn.

**Backlog (ưu tiên giảm dần):**

| # | Vấn đề | Mức | Trạng thái |
|---|---|---|---|
| 1 | test_evidence do LLM tự khai, gate merge tin số bịa | Cao | ✅ Đã vá (source verified/self_reported + seam verify_test_evidence) |
| 2 | Modules chạy tuần tự, bỏ qua depends_on | Vừa | Chưa |
| 3 | Checker gộp artifact, chưa per-module / khác provider | Vừa | Chưa |
| 4 | Một provider cho mọi role | Thấp | Sẽ giải bằng LiteLLM |
| 5 | Debate "defend" là ngõ cụt (escalate ngay) | Vừa | Chưa |

Còn lại của #1 trên máy chính: viết `test_runner` thật (pytest sandbox) + cập nhật
3 integration test cũ (giờ đúng ra `blocked` khi không có runner).

---

## 5. Vòng phát triển (roadmap 6 phase)

Tuần tự, mỗi phase tự đứng được. Cổng chuyển: (a) chạy end-to-end, (b) có test tối
thiểu, (c) đã thử trên máy phụ.

| Phase | Nội dung |
|---|---|
| 0 | Chuẩn hóa DRWF + `.kiro/steering/` + gộp monorepo (đổi `vscode/`→`kafka-app/`) |
| 1 | Thay routing tự viết bằng LiteLLM (per-role + fallback Ollama) |
| 2 | mem0 làm memory "học theo ngày" |
| 3 | MCP tools + intent routing (Kafka làm được việc thật) |
| 4 | Automation (cron/webhook) — **scheduler TỰ XÂY, sản phẩm KHÔNG phụ thuộc KiroCrew** (Kiro chỉ là công cụ phát triển); KHÔNG lồng orchestrator trong orchestrator |
| 5 | (Tùy chọn, muộn) LoRA voice mỏng cho giọng Kafka — không bao giờ cho facts |

---

## 6. Nguyên tắc kỹ thuật

### 6.1 Tool lại, đừng viết lại

| Nhu cầu | Dùng sẵn | Thay việc tự viết |
|---|---|---|
| Routing đa provider + fallback | LiteLLM | client + retry + fallback trong agent_adapter |
| Memory học theo ngày | mem0 (bolt-on) | tự viết RAG / train model |
| Calendar/Gmail/GitHub/file | MCP servers có sẵn | tự code OAuth + gọi API |
| Vector store | Chroma / Qdrant | tự quản index/embedding |
| STT + TTS | faster-whisper + Piper (đã dùng) | — đã đúng |

Chỉ tự viết phần độc nhất: **lõi kỷ luật của DRWF** (contracts + gates + debate +
checker độc lập).

### 6.2 Tối ưu Local AI (thứ tự ROI)

1. **Quantization** — Q4_K_M điểm ngọt (~75% nhỏ hơn, ~3.3% mất chất lượng); GGUF
   mặc định; Unsloth Dynamic 2.0 tốt hơn quant đều tay. **Kernel > format** (AWQ sai
   kernel 68 tok/s, đúng Marlin 741 tok/s).
2. **Serving engine** — nhét toàn bộ model vào VRAM (`--n-gpu-layers` full); vLLM cho
   batching; MLX cho Apple Silicon.
3. **Ollama tuning** — `OLLAMA_KV_CACHE_TYPE=q8_0`, `OLLAMA_KEEP_ALIVE`,
   `OLLAMA_NUM_PARALLEL` (khớp Kafka).
4. **KV cache / prefix caching** — persona Kafka không tính lại mỗi lượt.
5. **Speculative decoding** — nhanh 20-50% (tối ưu muộn).
6. **Per-role routing + RAG chọn lọc + structured output** — giảm token & chi phí.

**Nguyên tắc: đo baseline trước, tối ưu sau.** DRWF `DecisionLogger` làm nền đo.
(Chi tiết + link: `LOCAL_AI_OPTIMIZATION.md`.)

---

## 7. Tài nguyên & Ý tưởng (kho tham khảo)

Các repo người dùng lưu để tham khảo/học (chi tiết: `IDEA_BACKLOG.md`):
UI/UX ([impeccable](https://github.com/pbakaus/impeccable),
[morphicons](https://github.com/guillermolg00/morphicons)), học tự xây
([build-your-own-x](https://github.com/codecrafters-io/build-your-own-x)), voice/TTS
([VibeVoice](https://github.com/microsoft/VibeVoice)), video
([video-use](https://github.com/browser-use/video-use)), cùng headroom / VLX-Seek /
strix / ponytail (chờ phân loại).

Skill đã có (chi tiết: `SKILL_INVENTORY.md`): bộ built-in Anthropic/Claude, và bộ
[mattpocock/skills](https://github.com/mattpocock/skills) import tại
`skills/imported/codex/`.

---

## 8. Kết luận

Dự án biến hai project cá nhân thành một hệ thống personal AI có kiến trúc rõ ràng:
Kafka là gương mặt, DRWF là bộ óc có kỷ luật, ba lớp memory/tool/routing là những
gì làm hệ thống "thuộc về bạn". Chiến lược thực thi: tái dùng tối đa thư viện chín
muồi, chỉ tự xây phần độc nhất (kỷ luật DRWF), làm tuần tự theo 6 phase, và giữ
Ollama local như một lựa chọn có chủ đích cho quyền riêng tư và khả năng offline.
