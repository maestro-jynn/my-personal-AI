"""
Pydantic models cho tung ranh gioi giua cac agent (Header, Consultant,
Worker, Checker). Muc dich: bien cac rang buoc TRUOC DAY chi mo ta bang
text trong JSON schema thanh rang buoc THAT SU duoc enforce khi parse.

Fix cho review truoc do:
  #2 - moi output cua model deu phai parse qua class o day. Neu thieu field
       hoac sai kieu, se nem ValidationError co kiem soat, khong crash bang
       KeyError o tang orchestrator.
  #3 - Conclusion rong / module_boundaries=[{}] se khong parse duoc vi co
       min_length / min_items va validator kiem tra tham chieu cheo.
  #4 - Worker khong the khai ready=true neu con cau hoi thuoc nhom rui ro
       (security_or_destructive_risk, requirement_ambiguity,
       cross_module_interface) ma chua duoc tra loi.
  #6 - Consultant khong the tra ve approved=true kem objections khong rong;
       day la mau thuan logic, bi tu choi ngay khi parse.
  #7 - Them minLength, min_items, cam id trung, cam tham chieu "ma" (dangling
       reference), cam module dependency cycle.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator, model_validator

# ---------------------------------------------------------------------------
# Cac khoi dung chung
# ---------------------------------------------------------------------------

class Requirement(BaseModel):
    id: str = Field(min_length=1)
    text: str = Field(min_length=3)
    source: Literal["user_input", "header_inference", "consultant_addition"]


class AcceptanceCriterion(BaseModel):
    requirement_id: str = Field(min_length=1)
    criterion: str = Field(min_length=3)
    test_type: Literal["automated", "manual", "review"]


class RejectedAlternative(BaseModel):
    summary: str = Field(min_length=3)
    reason_rejected: str = Field(min_length=3)


class Interface(BaseModel):
    name: str = Field(min_length=1)
    contract: str = Field(min_length=3)


class Module(BaseModel):
    module_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    owner_worker: str | None = None
    responsibilities: list[str] = Field(min_length=1)
    interfaces: list[Interface] = Field(default_factory=list)
    depends_on: list[str] = Field(default_factory=list)


class OpenQuestion(BaseModel):
    question: str = Field(min_length=3)
    routed_to: Literal["user", "header", "consultant"]
    resolved: bool
    answer: str | None = None

    @model_validator(mode="after")
    def _resolved_requires_answer(self):
        # fix #7: resolved=true khong duoc bo trong, phai co nguoi tra loi that
        if self.resolved and not (self.answer and self.answer.strip()):
            raise ValueError(
                f"open_question '{self.question}' ghi resolved=True nhung khong co answer"
            )
        return self


class DecisionLogEntry(BaseModel):
    round: int = Field(ge=1)
    actor: Literal["header", "consultant"]
    objection: str | None = None
    response: str | None = None
    outcome: Literal["revised", "defended", "escalated"]


# ---------------------------------------------------------------------------
# Clarifier - chuyen input tho thanh Clarification Contract (skill clarify-intent)
# ---------------------------------------------------------------------------

class ClarifierResult(BaseModel):
    """Dau ra cua Clarifier: hop dong lam ro y dinh truoc khi Header lap ke
    hoach. Khong duoc phep tu suy dien - moi inference phai khai bao."""
    intent: str = Field(min_length=3)
    requirements: list[Requirement] = Field(min_length=1)
    constraints: list[str] = Field(default_factory=list)
    non_goals: list[str] = Field(default_factory=list)
    unknowns: list[str] = Field(default_factory=list)
    strategy: Literal["proceed", "ask_user", "block"] = "proceed"

    @model_validator(mode="after")
    def _strategy_requires_resolved_unknowns(self):
        # fix: neu con unknowns ma strategy la proceed -> mau thuan
        if self.strategy == "proceed" and self.unknowns:
            raise ValueError(
                f"Clarifier strategy=proceed nhung con {len(self.unknowns)} unknowns"
            )
        return self


# ---------------------------------------------------------------------------
# Header Proposal
# ---------------------------------------------------------------------------

class ChosenApproach(BaseModel):
    summary: str = Field(min_length=3)
    rationale: str = Field(min_length=3)


class HeaderProposal(BaseModel):
    chosen_approach: ChosenApproach
    non_goals: list[str] = Field(default_factory=list)
    rejected_alternatives: list[RejectedAlternative] = Field(default_factory=list)
    acceptance_criteria: list[AcceptanceCriterion] = Field(min_length=1)
    module_boundaries: list[Module] = Field(min_length=1)
    security_and_performance: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _no_duplicate_module_ids(self):
        ids = [m.module_id for m in self.module_boundaries]
        dupes = {i for i in ids if ids.count(i) > 1}
        if dupes:
            raise ValueError(f"module_id trung lap: {dupes}")
        return self

    @model_validator(mode="after")
    def _no_dangling_module_deps(self):
        ids = {m.module_id for m in self.module_boundaries}
        for m in self.module_boundaries:
            missing = [d for d in m.depends_on if d not in ids]
            if missing:
                raise ValueError(
                    f"module {m.module_id} depends_on module khong ton tai: {missing}"
                )
        return self

    @model_validator(mode="after")
    def _no_dependency_cycle(self):
        graph = {m.module_id: m.depends_on for m in self.module_boundaries}
        visiting: set[str] = set()
        visited: set[str] = set()

        def dfs(node: str, path: list[str]) -> None:
            if node in visiting:
                raise ValueError(f"module dependency cycle: {' -> '.join(path + [node])}")
            if node in visited:
                return
            visiting.add(node)
            for dep in graph.get(node, []):
                dfs(dep, path + [node])
            visiting.discard(node)
            visited.add(node)

        for start in graph:
            dfs(start, [])
        return self


# ---------------------------------------------------------------------------
# Consultant Review
# ---------------------------------------------------------------------------

class ConsultantReview(BaseModel):
    approved: bool
    objections: list[str] = Field(default_factory=list)
    open_questions: list[OpenQuestion] = Field(default_factory=list)

    @model_validator(mode="after")
    def _approved_and_objections_not_contradictory(self):
        # fix #6: khong the vua approved=True vua con objections
        if self.approved and self.objections:
            raise ValueError(
                "ConsultantReview mau thuan: approved=True nhung objections khong rong"
            )
        return self


# ---------------------------------------------------------------------------
# Header Response - cach Header phan hoi khi Consultant chua approve
# ---------------------------------------------------------------------------

class HeaderResponse(BaseModel):
    """Header chon: revise (sua proposal) hoac defend (giu nguyen va giai thich).
    Bat buoc phai co response text de ghi vao decision_log (fix: response
    khong duoc rong)."""
    action: Literal["revise", "defend"]
    proposal: HeaderProposal
    response: str = Field(min_length=3)


# ---------------------------------------------------------------------------
# Conclusion - hop dong cuoi cung sau debate
# ---------------------------------------------------------------------------

class Conclusion(BaseModel):
    conclusion_id: str
    created_at: str
    debate_rounds_used: int = Field(ge=0, le=3)
    goal: str = Field(min_length=10)
    requirements: list[Requirement] = Field(min_length=1)
    non_goals: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    chosen_approach: ChosenApproach
    rejected_alternatives: list[RejectedAlternative] = Field(default_factory=list)
    acceptance_criteria: list[AcceptanceCriterion] = Field(min_length=1)
    module_boundaries: list[Module] = Field(min_length=1)
    security_and_performance: list[str] = Field(default_factory=list)
    open_questions: list[OpenQuestion] = Field(default_factory=list)
    decision_log: list[DecisionLogEntry] = Field(default_factory=list)
    status: Literal["approved", "escalated_to_user", "rejected"]

    @field_validator("requirements")
    @classmethod
    def _unique_requirement_ids(cls, v: list[Requirement]) -> list[Requirement]:
        ids = [r.id for r in v]
        dupes = {i for i in ids if ids.count(i) > 1}
        if dupes:
            raise ValueError(f"requirement id trung lap: {dupes}")
        return v

    @model_validator(mode="after")
    def _acceptance_criteria_reference_real_requirements(self):
        # fix #3 + #7: khong duoc tham chieu den requirement khong ton tai
        req_ids = {r.id for r in self.requirements}
        dangling = [
            ac.requirement_id for ac in self.acceptance_criteria
            if ac.requirement_id not in req_ids
        ]
        if dangling:
            raise ValueError(
                f"acceptance_criteria tham chieu requirement khong ton tai: {dangling}"
            )
        return self

    @model_validator(mode="after")
    def _every_requirement_has_acceptance_criterion(self):
        req_ids = {r.id for r in self.requirements}
        covered = {ac.requirement_id for ac in self.acceptance_criteria}
        missing = req_ids - covered
        if missing:
            raise ValueError(
                f"requirement chua co acceptance_criteria: {missing}"
            )
        return self


# ---------------------------------------------------------------------------
# Worker Preflight
# ---------------------------------------------------------------------------

# Cac loai cau hoi ma neu con ton tai va CHUA duoc tra loi, worker khong
# duoc phep tu khai ready=True.
BLOCKING_QUESTION_CATEGORIES = {
    "cross_module_interface",
    "requirement_ambiguity",
    "security_or_destructive_risk",
}


class PreflightQuestion(BaseModel):
    question: str = Field(min_length=3)
    category: Literal[
        "local_implementation",
        "cross_module_interface",
        "requirement_ambiguity",
        "security_or_destructive_risk",
    ]
    answered: bool = False


class TechnicalDecision(BaseModel):
    decision: str = Field(min_length=1)
    rationale: str = Field(min_length=1)


class WorkerPreflight(BaseModel):
    task_id: str = Field(min_length=1)
    module_id: str = Field(min_length=1)
    understanding: str = Field(min_length=10)
    dependencies: list[str] = Field(default_factory=list)
    technical_decisions: list[TechnicalDecision] = Field(default_factory=list)
    questions: list[PreflightQuestion] = Field(default_factory=list)
    confidence: float = Field(ge=0, le=1)
    ready: bool

    @model_validator(mode="after")
    def _ready_requires_no_unanswered_blocking_question(self):
        # fix #4: day la gate THAT, khong phai chi mo ta trong docstring
        unanswered_blocking = [
            q for q in self.questions
            if q.category in BLOCKING_QUESTION_CATEGORIES and not q.answered
        ]
        if self.ready and unanswered_blocking:
            raise ValueError(
                "ready=True nhung con cau hoi blocking chua tra loi: "
                + ", ".join(q.question for q in unanswered_blocking)
            )
        return self


# ---------------------------------------------------------------------------
# Checker Result - KHONG co field 'passed' duoc tin truc tiep (fix #1)
# ---------------------------------------------------------------------------

class Defect(BaseModel):
    layer: Literal[
        "implementation", "module_interface", "requirement_mismatch", "intent_unclear"
    ]
    detail: str = Field(min_length=3)
    severity: Literal["blocking", "minor"]


class AutomatedTestEvidence(BaseModel):
    total: int = Field(ge=0)
    passed: int = Field(ge=0)
    failed: int = Field(ge=0)
    # PROVENANCE (fix lo hong test_evidence): phan biet so lieu do orchestrator
    # TU CHAY duoc ("verified") voi so lieu do LLM/Worker TU KHAI ("self_reported").
    # Merge chi duoc tin so lieu "verified" - xem compute_merge_decision().
    source: Literal["verified", "self_reported"] = "self_reported"

    @model_validator(mode="after")
    def _counts_consistent(self):
        if self.passed + self.failed != self.total:
            raise ValueError("AutomatedTestEvidence: passed + failed phai bang total")
        return self

    @property
    def all_passed(self) -> bool:
        return self.total > 0 and self.failed == 0

    @property
    def is_verified(self) -> bool:
        """True chi khi so lieu do orchestrator tu chay test that ma co."""
        return self.source == "verified"


class CheckerResult(BaseModel):
    """Checker KHONG duoc tu khai 'passed'. Merge decision duoc orchestrator
    tu tinh tu defects + test_evidence + reviewer_id (xem compute_merge_decision).
    Neu checker gui field 'passed', no bi bo qua co chu y."""
    reviewer_id: str = Field(min_length=1)
    defects: list[Defect] = Field(default_factory=list)
    test_evidence: AutomatedTestEvidence
    note: str | None = None
