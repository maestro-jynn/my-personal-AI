# Spec: Verification Layer v0.1 (DRWF)

**Loại:** spec thiết kế (requirements + design), KHÔNG code. · Ngày: 2026-09-23 ·
Trạng thái: Draft để review trước khi implement trên máy chính.

> Mục tiêu: đóng lỗ hổng "hệ thống chạy đúng thiết kế nhưng sản phẩm sai requirement".
> Bổ sung một lớp verification quanh runtime DRWF hiện có, KHÔNG phá invariant nào đang có.

---

## 1. Vấn đề

Bản vá `test_evidence` hiện tại đảm bảo test *chạy thật* (verified), nhưng KHÔNG
đảm bảo test *kiểm đúng yêu cầu*. Failure case gốc:

```
Requirement: khóa account sau 5 lần login sai.
Worker: code sai → khóa sau 6 lần.  Worker test: test 6 lần → locked. pytest: PASS.
verify_test_evidence: verified=true. Checker: không phát hiện. → MERGE (sai requirement).
```

Toàn bộ hệ thống "xanh" mà sản phẩm sai. Verification Layer đóng lỗ hổng này.

## 2. Triết lý (mở rộng của DRWF)

Triết lý gốc: *deterministic control around LLM*.
Triết lý bổ sung: **deterministic evidence around probabilistic intelligence.**

Trust hierarchy (cao → thấp):
```
Human-confirmed intent > Frozen Contract > Deterministic evidence
  > Reviewer judgement > LLM judgement > Worker self-report
```

**Điểm gốc KHÔNG phải Oracle/AI, mà là một CONTRACT đóng băng đủ rõ để con người,
Worker và Verifier cùng một định nghĩa "đúng".** AI chỉ dựng cơ chế thu bằng chứng
cho contract đó.

## 3. Invariant mới (thêm vào 6 invariant hiện có của DRWF)

- **Inv 6 — Contract is authority:** Không implementation, test, kết luận reviewer
  hay self-report nào được ghi đè một acceptance criterion đã đóng băng.
- **Inv 7 — Evidence must trace to intent:** Một task chưa được coi là verified trừ
  khi MỌI acceptance criterion bắt buộc có bằng chứng hiện hành, được chạy độc lập.
- **Inv 8 — No silent ambiguity resolution:** Contract Gate được phép TỪ CHỐI hoặc
  GẮN CỜ một contract, nhưng KHÔNG được tự ý giải quyết mơ hồ vật chất (material
  ambiguity). "fast" → `UNRESOLVED_CONSTRAINT`, KHÔNG tự biến thành `p95<500ms`.

## 4. Nguyên tắc thiết kế (ràng buộc, không phải lưu ý)

### 4.1 Verification effort tỉ lệ với SEMANTIC RISK, không phải task size
Risk nhìn *impact*, không nhìn LOC/số file/thời lượng:
- Đổi 1 dòng authorization → HIGH.
- Refactor 200 dòng comment/docs → LOW.

| Risk | Contract | Merge gate | Human |
|---|---|---|---|
| LOW | Lightweight (intent + expected_change + constraints) | diff scope đúng + compile/typecheck + test cũ pass + checker "no behavior change" | auto-freeze nếu gate thấy không mơ hồ đáng kể |
| MEDIUM | VerificationContract đầy đủ | + AC→Evidence traceability | auto-freeze cho phép, PHẢI lưu provenance + assumptions |
| HIGH | VerificationContract + verifier độc lập mạnh hơn | + evidence bổ sung | human confirmation BẮT BUỘC trước khi implement |
| CRITICAL | như HIGH + verification profile mạnh | như HIGH | như HIGH |

### 4.2 Tối đa hóa verification KHÔNG cần AI
Ưu tiên oracle: `deterministic > executable > structural > LLM`. Chỉ giao cho LLM
những gì không biểu diễn được bằng cơ chế xác định. "Verification Oracle" là TẬP HỢP
nhiều loại check theo từng AC, không phải một role "truth machine".

### 4.3 Multi-model là ENHANCEMENT, không phải DEPENDENCY
Independence có 6 lớp: context · role · input · prompt/procedure · model-family ·
provider. Verification Layer chạy được với MỘT model (Qwen local) nếu đạt tối thiểu:
```
minimum:  fresh_context + no_worker_reasoning + frozen_contract
preferred: + different_prompt_strategy + different_model
high_risk: + different_provider
```
LiteLLM (Phase sau) chỉ NÂNG cường độ độc lập, KHÔNG unlock Verification Layer.

## 5. Data contracts (pydantic — v0.1)

```python
class RequirementProvenance(BaseModel):
    source_type: Literal["user_request", "header_inference", "consultant_addition"]
    excerpt: str        # nguyên văn user nói, để audit "AI hiểu user thế nào"

class Requirement(BaseModel):
    id: str
    statement: str
    provenance: RequirementProvenance

class AcceptanceCriterion(BaseModel):
    id: str
    requirement_id: str          # phải trace về requirement có thật
    description: str             # Given/When/Then cho MEDIUM+
    verification_type: Literal["unit_test","integration_test","property_test",
                               "static_check","schema_validation","manual_review"]
    required: bool = True

class VerificationContract(BaseModel):
    risk: Literal["low","medium","high","critical"]
    requirements: list[Requirement]
    acceptance_criteria: list[AcceptanceCriterion]
    unresolved_constraints: list[str] = []   # Inv 8: mơ hồ được GHI, không tự giải
    frozen: bool = False
    human_confirmed: bool = False

class VerificationEvidence(BaseModel):
    evidence_id: str
    acceptance_criteria: list[str]   # AC mà bằng chứng này phục vụ (trace)
    command: str
    exit_code: int
    source: Literal["verified","self_reported"]
    code_fingerprint: str            # bind evidence với đúng phiên bản code
```

`code_fingerprint = SHA256(relevant_files + config + dependency_lock)` (hoặc git tree
hash). Merge gate kiểm `evidence.code_fingerprint == current` → không khớp = `STALE_EVIDENCE` → chạy verify lại.

## 6. Contract Gate

Contract Gate là **quality filter**, KHÔNG phải truth authority. Kiểm:
completeness · ambiguity · contradiction · testability · traceability-to-source.
- "System should be fast" → `NOT_TESTABLE`.
- Mơ hồ vật chất → tạo `UNRESOLVED_CONSTRAINT`, KHÔNG tự invent ngưỡng (Inv 8).
- Freeze contract theo bảng risk ở 4.1 (LOW auto-freeze; HIGH/CRITICAL cần người xác nhận).

```
User Intent → Draft Contract → Contract Gate
  → material ambiguity? ─ yes → Human resolution ─┐
                        └ no → candidate contract ─┴→ (Human approval nếu risk cao) → FROZEN CONTRACT
```

## 7. Merge gate mới

```python
can_merge = (
    plan_gate_passed
    and all_required_ac_verified        # KHÔNG phải "all tests pass"
    and all_evidence_verified           # source == "verified"
    and evidence_not_stale              # code_fingerprint khớp
    and deterministic_checks_passed
    and no_blocking_checker_findings
    and reviewer_is_independent
)
```
"ALL TESTS PASS" KHÔNG đủ. Phải là "ALL REQUIRED AC HAVE VALID CURRENT EVIDENCE".
Thiếu evidence cho một required AC → `BLOCKED_UNVERIFIED_REQUIREMENT` dù pytest 100% pass.

## 8. Traceability Matrix (artifact cốt lõi)

| Requirement | AC | Verification | Evidence | Result |
|---|---|---|---|---|
| REQ-01 | AC-01 | unit_test | EV-01 | ✅ |
| REQ-03 | AC-04 | — | — | ❌ → BLOCKED |

## 9. Phạm vi v0.1 (Vertical Slice) — KHÔNG làm quá

**LÀM:** Frozen Contract · Contract Gate (risk-scaled) · AcceptanceCriterion ·
AC↔Evidence traceability · merge gate mới · RequirementProvenance · code_fingerprint.

**CHƯA làm (để v0.2, khi quan sát failure thật):** hidden tests · property testing ·
mutation testing · multi-provider review · security validators. Các thứ này là
**Optional Validators** cắm vào Harness qua `verification_profile` (standard / high_assurance),
không nằm trong core, không trả cost cho mọi task.

## 10. Roadmap: observed failure → safeguard (KHÔNG build mọi safeguard tưởng tượng)

```
NOW: test_runner thật → VerificationContract → AcceptanceCriterion → Contract Gate
     → AC→Evidence traceability → merge gate mới
   ↓
USE IT (dùng thật một thời gian, nhìn failure thật)
   ↓
weak tests        → hidden verification
edge cases lọt    → property testing
same-model bias   → LiteLLM / cross-model
suite yếu vô dụng → mutation testing
security fail     → security validators
```
Lý do: parallelism/routing làm hệ thống NHANH hơn; Verification Contract làm hệ thống
ĐÁNG TIN hơn. Reliability đi trước optimization.

## 11. Pipeline vNext (không phá invariant hiện có)

```
User → Clarifier → Header⇄Consultant → Conclusion → plan_gate
  → Verification Contract → Contract Gate (freeze)
  → Module split
        ├─ Worker (thấy contract + interface, KHÔNG thấy test của Verifier)
        └─ Verification Designer (fresh context; thấy frozen contract + interface;
             KHÔNG thấy code/reasoning/test của Worker) → dựng checks cho từng AC
  → Verification Runner (deterministic → executable → structural → LLM)
  → Evidence Collector (+ code_fingerprint)
  → [Optional: Mutation/Property gate — risk-dependent]
  → Independent Checker (semantic/architecture, KHÁC behavior test)
  → Traceability Matrix
  → compute_merge_decision → merge / blocked
```
"Verification Designer" (không gọi "Oracle Builder" để tránh cảm giác nó là authority)
chỉ CHUYỂN contract thành executable checks; **contract mới là oracle**.

## 12. Phân vai rõ (tránh chồng chéo)
- **Contract** = định nghĩa "đúng" là gì (source of truth).
- **Verification Designer** = biến contract thành checks.
- **Verification Runner** = chạy checks, thu evidence.
- **Independent Checker** = bắt vấn đề semantic/architecture/security mà test không bắt.
- **Merge gate** = evidence có đủ để ship không.
