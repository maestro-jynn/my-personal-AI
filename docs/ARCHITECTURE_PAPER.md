# Personal AI Operating Layer — Kiến trúc ghép Kafka + DRWF

**Paper thiết kế tổng thể** · Tác giả: nxbac · Ngày: 2026-09-23 · Trạng thái: Draft v2

> Tài liệu này tổng hợp toàn bộ phân tích và quyết định của dự án. Các tài liệu
> con: `DEVELOPMENT_LIFECYCLE.md`, `LOCAL_AI_OPTIMIZATION.md`, `SKILL_INVENTORY.md`,
> `IDEA_BACKLOG.md`, `SPEC_verification-layer.md`, `architecture/MODEL_PROVIDER_STRATEGY.md`,
> và `CORE_REVIEW.md`. Lưu ý: `CORE_REVIEW.md` KHÔNG nằm cạnh paper này — nó ở trong
> bản DRWF tại `personal-ai/packages/drwf/docs/CORE_REVIEW.md`.

---

## Abstract

Dự án ghép hai hệ thống sẵn có thành một *personal AI operating layer*:
**Kafka** — trợ lý giọng nói có tính cách, chạy Ollama/Qwen local (STT
faster-whisper, TTS Piper) — và **DRWF** (Deterministic multi-agent Workflow) —
orchestrator đa-agent với contract pydantic và các gate quyết định deterministic.
Luận điểm trung tâm: hai project không thay thế nhau mà là **hai tầng** — Kafka là
*gương mặt/giọng nói + AI identity*, DRWF là *engine ra quyết định có kỷ luật*.

Bao quanh Kafka là ba lớp năng lực làm hệ thống tiến gần kiểu Jarvis/Friday/Neuro mà
không cần tiếp tục pretrain một foundation model riêng:

- **Continuity:** nhớ người dùng, lịch sử, sở thích, trạng thái và việc đang dở.
- **Perception:** lấy context từ thế giới ngoài qua module/API/service.
- **Agency:** dùng tool/executor/scheduler để làm việc thật.

Các lớp này cho phép Kafka trở thành một AI cá nhân có tính liên tục, nhận biết môi
trường và hành động được, trong khi model phía dưới vẫn là thành phần thay thế được.
Nguyên tắc nền: *deterministic control quanh LLM* — LLM không bao giờ tự quyết định
kết quả quan trọng.

---

## 1. Bối cảnh & Vấn đề

Một trợ lý AI cá nhân cần nhiều hơn một model hội thoại. Nó phải giao tiếp tốt, nhớ
dữ liệu riêng, nhận được context ngoài model, làm việc thật và có cơ chế xử lý task khó
một cách có kỷ luật. Không project đơn lẻ nào có đủ. Kafka mạnh giao tiếp/persona;
DRWF mạnh kỷ luật; context và action được mở rộng bằng capability/module bên ngoài.

**Ba hiểu lầm đã loại bỏ:**

| Hiểu lầm | Thực tế |
|---|---|
| Train model local để nó "nhớ dữ liệu của tôi" | Nhớ = RAG/memory/state; fine-tune chỉ cho *hành vi*, không cho *kiến thức* |
| Kafka vs DRWF là hai lựa chọn thay thế | Hai TẦNG: identity/interface trên, engine kỷ luật dưới |
| Mọi capability phải nằm trong Kafka core | Traffic/camera/law/events/tools là module/service; Kafka chỉ lấy context hoặc gọi chúng |

---

## 2. Kiến trúc tổng thể

### 2.1 Conceptual architecture — Continuity / Perception / Agency

```mermaid
flowchart TD
    U[Bạn: voice/text/commands] --> K[KAFKA<br/>Identity + Persona + STT/TTS + Reasoning]
    K --> CA[Context Assembly]

    CA --> PC[Personal Context<br/>CONTINUITY]
    CA --> WC[World Context<br/>PERCEPTION]
    CA --> AL[Action Layer<br/>AGENCY]

    PC --> P1[Memory / preferences / history / goals / state]
    WC --> W1[Traffic / events / law / markets / camera / web / sensors]
    AL --> A1[MCP / tools / scheduler / executors / control APIs]

    CA --> R{Intent Router}
    R -- simple capability --> MOD[Tool / Module]
    R -- complex / high-risk task --> D[DRWF]

    MOD --> P[Provider Interface]
    D --> P

    P --> LCL[Direct Local Adapter]
    LCL --> O[Ollama local]
    P --> LIT[LiteLLM Adapter<br/>optional gateway]
    LIT --> CC[Command Code Provider API]
    LIT --> C[OpenAI / Anthropic / Gemini / future]
```

Ba trụ có ý nghĩa cụ thể:

- **Continuity = "Kafka nhớ tôi và những gì đã xảy ra".** Bao gồm memory, preference,
  history, current goals, pending work và persistent state giữa các phiên.
- **Perception = "Kafka biết hiện tại đang có gì xảy ra".** Dữ liệu đến từ module/API/
  sensor chứ không phải model weights: traffic, event, calendar context, camera, web,
  news, law, markets, system state...
- **Agency = "Kafka có thể làm gì đó".** Dùng tool/MCP/executor/scheduler để tạo action,
  automation và phản ứng theo event thay vì chỉ trả lời text.

### 2.2 Ranh giới Kafka core và capability

Kafka core **không** chứa toàn bộ logic nghiệp vụ của mọi domain.

```text
Kafka core
= identity + persona + reasoning + context assembly + routing

Capability / external context
= traffic / camera / event / law / investment / calendar / GitHub / ...
```

Ví dụ câu "Kafka biết đường X đang cấm" thực tế là:

```text
Traffic/Event source
    ↓
normalize + verify
    ↓
World Context
    ↓
Context Assembly
    ↓
Kafka diễn giải / quyết định cần gọi capability nào
```

Điều này giữ Kafka nhỏ, thay thế được module và tránh biến lõi thành monolith.

### 2.3 Bất biến local-first của model layer

**Bất biến local-first:** `Direct Local Adapter -> Ollama` độc lập hoàn toàn với
LiteLLM. LiteLLM là enhancement, không phải dependency. Nếu LiteLLM chết hoặc mất
mạng, Kafka vẫn phải inference được bằng local adapter.

### 2.4 Vai trò từng mảnh

- **Model (Qwen/…)** = bộ não thuê — thay được.
- **Kafka** = AI identity + interface + reasoning layer.
- **Personal Context** = continuity: trí nhớ/trạng thái lâu dài của người dùng.
- **World Context** = perception: dữ liệu thế giới được lấy từ capability/module ngoài.
- **Action Layer** = agency: tool/executor/scheduler/control surface.
- **MCP** = một phần của bàn tay (Calendar/Gmail/GitHub/file...).
- **DRWF** = kỷ luật tư duy cho task cần độ tin cậy cao.
- **Provider Interface** = biên ổn định giữa Kafka/DRWF và hạ tầng model.
- **Direct Local Adapter** = baseline runtime độc lập, gọi Ollama trực tiếp.
- **LiteLLM** = gateway tùy chọn cho multi-provider/routing/fallback/telemetry.
- **Command Code** = development tool / coding executor / optional runtime provider;
  ba vai trò này tách biệt và không thay Kafka orchestrator.
- **Steering/Spec** = luật sống & cách tiến hóa hệ thống.

Điểm cốt lõi: identity của Kafka không nằm riêng trong model weights. Nó hình thành từ
**persona + continuity + perception + agency + action history + deterministic rules**.
Vì vậy có thể đổi model nền mà không làm mất toàn bộ "Kafka".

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

```text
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
| 4 | Một provider cho mọi role | Thấp | Sẽ giải qua Provider Interface + LiteLLM optional |
| 5 | Debate "defend" là ngõ cụt (escalate ngay) | Vừa | Chưa |

Còn lại của #1 trên máy chính: viết `test_runner` thật (pytest sandbox) + cập nhật
3 integration test cũ (giờ đúng ra `blocked` khi không có runner).

---

## 5. Vòng phát triển (roadmap 6 phase)

Tuần tự, mỗi phase tự đứng được. Cổng chuyển: (a) chạy end-to-end, (b) có test tối
thiểu, (c) đã thử trên máy phụ.

| Phase | Nội dung |
|---|---|
| 0 | Chuẩn hóa DRWF + `.kiro/steering/` + gộp monorepo |
| 1 | Provider Interface → Direct Local Adapter/Ollama → test độc lập → LiteLLM Adapter + external providers |
| 2 | Memory/state để xây **Continuity** |
| 3 | MCP tools + intent routing + module registry để mở **Perception + Agency** |
| 4 | Scheduler/event-driven automation để tăng **Agency chủ động** |
| 5 | (Tùy chọn, muộn) LoRA persona mỏng cho hành vi/giọng Kafka — không bao giờ cho facts |

---

## 6. Nguyên tắc kỹ thuật

### 6.1 Tool lại, đừng viết lại — nhưng giữ local độc lập

| Nhu cầu | Dùng sẵn | Nguyên tắc |
|---|---|---|
| Baseline inference local | Ollama direct adapter | không đi qua LiteLLM |
| Routing đa provider + fallback | LiteLLM Adapter | optional enhancement, không single point of failure |
| Coding executor / provider phụ | Command Code | tách executor khỏi provider; không orchestration cấp cao |
| Continuity / memory | mem0 + state store | không tự train facts |
| World Context | domain module/API/service | context ngoài model, verify theo nguồn |
| Calendar/Gmail/GitHub/file | MCP servers có sẵn | không tự code OAuth nếu không cần |
| Vector store | Chroma / Qdrant | không tự quản index/embedding nếu không cần |
| STT + TTS | faster-whisper + Piper | interface layer, thay được |

Chỉ tự viết phần độc nhất: **lõi kỷ luật của DRWF**, Kafka context/routing abstraction,
và các module thật sự mang giá trị cá nhân riêng.

### 6.2 Tối ưu Local AI (thứ tự ROI)

1. **Quantization** — ưu tiên model vừa phần cứng.
2. **Serving engine** — giảm overhead, tận dụng VRAM hợp lý.
3. **Ollama tuning** — keep alive, KV cache, parallel phù hợp.
4. **KV cache / prefix caching** — persona/context tĩnh không tính lại mỗi lượt.
5. **Speculative decoding** — tối ưu muộn.
6. **Per-role routing + RAG chọn lọc + structured output** — giảm token & chi phí.

**Nguyên tắc: đo baseline trước, tối ưu sau.** DRWF `DecisionLogger` làm nền đo.

---

## 7. Budget & provider decision

Nguồn chân lý: `architecture/MODEL_PROVIDER_STRATEGY.md`.

Fixed monthly stack đã chốt:
- ChatGPT Plus / Codex: **$20** — development tooling.
- Command Code GOAT: **$10** — coding executor + optional Provider API.
- LiteLLM OSS: **$0 license** — optional gateway.
- Ollama/local: **$0 API fee** — baseline runtime.
- **Tổng cố định: $30/tháng.**

Chưa mua PAYG. Chỉ thêm khi usage thật cho thấy cần burst capacity / chạm rolling cap.
Không dùng nhiều account Go $1 để cộng promotional credit.

---

## 8. Capability model & backlog direction

Capability được chia theo ba nhóm khái niệm:

- **Continuity / Personal Context:** memory, preference, history, goals, persona state.
- **Perception / World Context:** traffic + road-event intelligence, personalized event
  discovery, camera monitoring, law, market/investment context, web/news/sensors.
- **Agency / Action Layer:** MCP tools, calendar/email/file actions, Control App,
  scheduler/automation, coding executor và các control APIs.

Các capability đi theo Function Factory/module lifecycle, không được nhồi trực tiếp vào
Kafka core. Chi tiết backlog nằm trong `IDEA_BACKLOG.md`.

---

## 9. Kết luận

Dự án không còn được định nghĩa đơn thuần là "một model phủ lên dữ liệu cá nhân".
Kiến trúc đích là một **personal AI operating layer** nơi Kafka giữ identity/interface,
DRWF giữ kỷ luật quyết định, và ba trụ **Continuity + Perception + Agency** làm hệ thống
có cảm giác liên tục, nhận biết môi trường và hành động được.

Model vẫn là bộ não thuê thay thế được. Thứ làm Kafka trở thành "Kafka" nằm ở persona,
memory/state, world context, action history, tools và các invariant deterministic của
hệ thống — không nằm duy nhất trong weights của một model.
