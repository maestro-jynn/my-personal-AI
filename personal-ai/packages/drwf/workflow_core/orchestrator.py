"""
Orchestrator quyet dinh (deterministic) cho pipeline:

Input -> Clarifier -> User xac nhan -> Header proposal
      -> Header <-> Consultant debate (toi da 3 vong, giu FULL history)
      -> Conclusion -> chia module -> Worker preflight (co gate that)
      -> Worker implement -> Checker doc lap + test tu dong
      -> merge (tu tinh, khong tin 'passed' tu Checker) hoac route loi

File nay KHONG tu goi model nao. call_header(), call_consultant(),
call_worker(), call_checker() goi qua workflow_core.agent_adapter
(load skill tu agent_skills/*/SKILL.md + LLM client) va tra ve RAW DICT.
Orchestrator se validate raw dict do qua pydantic (workflow_core.models)
TRUOC khi dung, thay vi truy cap field truc tiep.

Sua so voi ban truoc (review v1):
  1. Merge KHONG con doc field 'passed' tu checker. CheckerResult schema
     khong co field do. Merge duoc tinh boi compute_merge_decision() tu
     defects (severity) + test_evidence + reviewer_id.
  2. Moi output model deu qua safe_parse() -> ModelResponseError co kiem
     soat neu sai schema, khong con KeyError lam crash pipeline.
  3. Conclusion rong / module rong khong con qua duoc, vi Conclusion la
     pydantic model co min_length va validator tham chieu cheo.
  4. WorkerPreflight co validator: ready=True + con cau hoi blocking chua
     tra loi -> bi tu choi ngay khi parse (preflight_gate cung kiem tra lai).
  5. DebateState giu toan bo proposal + review history qua tung vong; khi
     Header revise, duoc truyen lai FULL history, khong chi prior_objections.
  6. ConsultantReview co validator chan approved=True kem objections khong
     rong (mau thuan bi tu choi ngay khi parse).
  7. Them hard_block_check() cho security/data-loss/scope-expansion (heuristic,
     xem docstring cua ham).
  8. DecisionLogger co run_id rieng, ghi ra file theo run_id (khong con
     dung chung 1 file relative-path giua nhieu project), cho phep truyen
     model/model_version/tokens/cost.

Thay doi review v2:
  9. call_*() khong con la stub - di qua agent_adapter (agent_skills/*/SKILL.md
     + LLM client). Macro phong thu: DRWF_LLM_PROVIDER (openai|anthropic|cli).
 10. run_pipeline() chay duoc end-to-end: debate -> plan_gate -> chia module
     -> preflight_gate -> worker implement -> checking_gate -> merge/blocked.
"""

from __future__ import annotations

import datetime
import json
import pathlib
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from pydantic import ValidationError

from workflow_core.models import (
    CheckerResult,
    ClarifierResult,
    Conclusion,
    ConsultantReview,
    HeaderProposal,
    HeaderResponse,
    WorkerPreflight,
)

MAX_DEBATE_ROUNDS = 3
LOG_DIR = pathlib.Path(__file__).resolve().parent.parent / "logs"


class Stage(Enum):
    CONCLUSION = "conclusion"
    ESCALATED = "escalated_to_user"
    REJECTED = "rejected"


class ModelResponseError(Exception):
    """Model tra ve du lieu khong hop le. Bi bat va xu ly co kiem soat -
    KHONG duoc de bubble len thanh crash toan pipeline (fix #2)."""

    def __init__(self, context: str, raw: dict, errors: list[Any]):
        self.context = context
        self.raw = raw
        self.errors = errors
        super().__init__(f"{context}: {len(errors)} loi validate - {errors}")


class AgentUnavailableError(RuntimeError):
    """Khong the goi LLM: thieu key, thieu CLI, hoac loi khi chay agent.
    Orchestrator bat exception nay de escalate len user, khong crash."""


# ---------------------------------------------------------------------------
# Logging - moi run co file rieng, co the ghi model/version/token/cost (fix #8)
# ---------------------------------------------------------------------------

class DecisionLogger:
    def __init__(self, run_id: str | None = None, log_dir: pathlib.Path = LOG_DIR):
        self.run_id = run_id or str(uuid.uuid4())
        log_dir.mkdir(parents=True, exist_ok=True)
        self.path = log_dir / f"{self.run_id}.jsonl"

    def log(
        self,
        event: str,
        *,
        model: str | None = None,
        model_version: str | None = None,
        tokens: int | None = None,
        cost_usd: float | None = None,
        **payload: Any,
    ) -> None:
        entry = {
            "ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "run_id": self.run_id,
            "event": event,
            "model": model,
            "model_version": model_version,
            "tokens": tokens,
            "cost_usd": cost_usd,
            **payload,
        }
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False, default=str) + "\n")


def safe_parse(model_cls, raw: dict, context: str, logger: DecisionLogger):
    """Parse raw dict tu model qua pydantic. Neu sai schema, log va nem
    ModelResponseError co kiem soat thay vi de KeyError/TypeError crash
    o cho khac (fix #2)."""
    try:
        return model_cls.model_validate(raw)
    except ValidationError as e:
        errors = e.errors()
        logger.log("validation_rejected", context=context, raw=raw, errors=errors)
        raise ModelResponseError(context, raw, errors) from e


# ---------------------------------------------------------------------------
# Model calls - di qua agent_adapter (agent_skills/*/SKILL.md + LLM client).
# Tra ve RAW DICT dung dinh dang cua model tuong ung trong workflow_core.models
# ---------------------------------------------------------------------------

def call_header(spec: dict, logger: DecisionLogger | None = None,
                client=None) -> dict:
    """Codex mo topic / revise proposal. spec co the chua 'debate_history'
    (full history, khong chi prior_objections) khi la vong revise.
    Tra ve raw dict dung HeaderProposal schema."""
    from workflow_core.agent_adapter import make_header
    return make_header(spec, logger or DecisionLogger(), client)


def call_clarifier(spec: dict, logger: DecisionLogger | None = None,
                   client=None) -> dict:
    """Clarifier lam ro y dinh tu input tho. Tra ve raw dict dung
    ClarifierResult schema (xem workflow_core.models.ClarifierResult)."""
    from workflow_core.agent_adapter import make_clarifier
    return make_clarifier(spec, logger or DecisionLogger(), client)


def call_header_response(spec: dict, logger: DecisionLogger | None = None,
                         client=None) -> dict:
    """Header chon revise hoac defend sau khi Consultant chua approve.
    Tra ve raw dict dung HeaderResponse schema (gồm proposal + action)."""
    from workflow_core.agent_adapter import make_header_response
    return make_header_response(spec, logger or DecisionLogger(), client)


def call_consultant(proposal: dict, spec: dict, logger: DecisionLogger | None = None,
                    client=None) -> dict:
    """Claude phan bien proposal. Tra ve raw dict dung ConsultantReview schema."""
    from workflow_core.agent_adapter import make_consultant
    return make_consultant(proposal, spec, logger or DecisionLogger(), client)


def call_worker(task: dict, conclusion: dict, logger: DecisionLogger | None = None,
                client=None) -> dict:
    """DeepSeek worker. Tra ve raw dict dung WorkerPreflight schema."""
    from workflow_core.agent_adapter import make_worker_preflight
    return make_worker_preflight(task, conclusion, logger or DecisionLogger(), client)


def call_worker_implement(task: dict, conclusion: dict, logger: DecisionLogger | None = None,
                          client=None) -> dict:
    """Worker thuc hien ticket sau khi preflight duoc chap thuan.
    Tra ve raw dict: {'artifacts': [...], 'test_evidence': {...}, 'notes': '...'}."""
    from workflow_core.agent_adapter import make_worker_implement
    return make_worker_implement(task, conclusion, logger or DecisionLogger(), client)


def call_checker(artifact: dict, conclusion: dict, logger: DecisionLogger | None = None,
                 client=None) -> dict:
    """Checker doc lap, KHONG duoc la agent da viet code nay.
    Tra ve raw dict dung CheckerResult schema (KHONG co field 'passed')."""
    from workflow_core.agent_adapter import make_checker
    return make_checker(artifact, conclusion, logger or DecisionLogger(), client)


# ---------------------------------------------------------------------------
# Debate loop - giu FULL history, dieu kien dung deterministic (fix #5)
# ---------------------------------------------------------------------------

@dataclass
class RoundRecord:
    round: int
    proposal: dict
    review: dict
    response: str | None = None  # phan hoi revise/defend cua Header (fix: ghi vao log)


@dataclass
class DebateState:
    spec: dict
    rounds: list[RoundRecord] = field(default_factory=list)

    def history_payload(self) -> list[dict]:
        """Toan bo lich su de truyen lai cho Header khi revise - khong chi
        prior_objections cua vong gan nhat, de tranh Header vo tinh phuc hoi
        van de da giai quyet o vong truoc (fix #5)."""
        return [
            {"round": r.round, "proposal": r.proposal, "review": r.review}
            for r in self.rounds
        ]


@dataclass
class DebateResult:
    conclusion: Conclusion | None
    status: Stage
    rounds_used: int
    reasons: list[str] = field(default_factory=list)


def run_debate(spec: dict, logger: DecisionLogger, client=None) -> DebateResult:
    state = DebateState(spec=spec)

    # Vong 1: Header de xuat proposal ban dau
    ok, raw_proposal = _run_stage("header", call_header, logger, spec, logger, client)
    if not ok:
        return DebateResult(None, Stage.ESCALATED, 1, raw_proposal)
    try:
        proposal = safe_parse(HeaderProposal, raw_proposal, "header_proposal", logger)
    except ModelResponseError:
        return DebateResult(None, Stage.ESCALATED, 1,
                             ["Header tra ve proposal khong hop le - can nguoi kiem tra"])
    logger.log("header_proposal", round=1, proposal=raw_proposal)

    for round_no in range(1, MAX_DEBATE_ROUNDS + 1):
        ok, raw_review = _run_stage("consultant", call_consultant, logger,
                                    raw_proposal, spec, logger, client)
        if not ok:
            return DebateResult(None, Stage.ESCALATED, round_no, raw_review)
        try:
            review = safe_parse(ConsultantReview, raw_review, "consultant_review", logger)
        except ModelResponseError:
            return DebateResult(None, Stage.ESCALATED, round_no,
                                 ["Consultant tra ve review khong hop le - can nguoi kiem tra"])
        logger.log("consultant_review", round=round_no, review=raw_review)

        state.rounds.append(RoundRecord(round_no, raw_proposal, raw_review))

        if review.approved:
            # ConsultantReview.approved=True da duoc dam bao objections rong
            # boi validator trong models.py (fix #6) - khong can kiem tra lai o day
            conclusion_raw = _build_conclusion_raw(spec, proposal, review, round_no, state)
            try:
                conclusion = safe_parse(Conclusion, conclusion_raw, "conclusion", logger)
            except ModelResponseError:
                # Header va Consultant dong y nhung ket qua gop lai khong hop le
                # (vd thieu acceptance criteria cho 1 requirement) -> escalate,
                # khong tu y "vá" du lieu (fix #3)
                return DebateResult(
                    None, Stage.ESCALATED, round_no,
                    ["Conclusion gop tu proposal+review khong hop le - "
                     "can nguoi kiem tra"],
                )
            logger.log("conclusion_built", round=round_no, conclusion_id=conclusion.conclusion_id)
            return DebateResult(conclusion, Stage.CONCLUSION, round_no)

        # Chua approve -> Header phai chon: revise (sua proposal) hoac defend
        # (giu nguyen + giai thich). Consultant khong duoc tu sua proposal.
        if round_no == MAX_DEBATE_ROUNDS:
            logger.log("debate_escalated", rounds_used=round_no,
                       history=state.history_payload())
            return DebateResult(
                None, Stage.ESCALATED, round_no,
                [f"Het {MAX_DEBATE_ROUNDS} vong debate ma van con objections: {review.objections}"],
            )

        header_input = {**spec, "debate_history": state.history_payload()}
        ok, raw_response = _run_stage("header_response", call_header_response, logger,
                                      header_input, logger, client)
        if not ok:
            return DebateResult(None, Stage.ESCALATED, round_no, raw_response)
        try:
            header_resp = safe_parse(HeaderResponse, raw_response,
                                     "header_response", logger)
        except ModelResponseError:
            return DebateResult(None, Stage.ESCALATED, round_no,
                                 ["Header tra ve response khong hop le - can nguoi kiem tra"])
        logger.log("header_response", round=round_no, response=raw_response)

        # Ghi phan hoi cua Header vao RoundRecord de decision_log co du context
        state.rounds[-1].response = header_resp.response

        if header_resp.action == "defend":
            # Header giu nguyen proposal + giai thich; khong tao vong moi.
            # Neu van con objections -> vong sau Header duoc quyen chon lai.
            logger.log("header_defended", round=round_no,
                       response=header_resp.response)
            # Khong revise -> dung lai de tranh lap vo han; user la nguoi quyet.
            return DebateResult(
                None, Stage.ESCALATED, round_no,
                [f"Header defend proposal o vong {round_no}: {header_resp.response}"],
            )

        # action == "revise": Header gui proposal moi cho vong sau
        proposal = header_resp.proposal
        raw_proposal = header_resp.proposal.model_dump()
        logger.log("header_revision_requested", next_round=round_no + 1)

    # Khong the toi day vi vong for luon return o nhanh cuoi, nhung giu de an toan kieu
    raise AssertionError("unreachable")


def _build_conclusion_raw(spec: dict, proposal: HeaderProposal, review: ConsultantReview,
                            round_no: int, state: DebateState) -> dict:
    decision_log = [
        {
            "round": r.round,
            "actor": "consultant",
            "objection": "; ".join(r.review.get("objections", [])) or None,
            "response": getattr(r, "response", None),
            "outcome": (
                "defended"
                if r.round == round_no and not r.review.get("objections")
                else (
                    "escalated"
                    if r.round == MAX_DEBATE_ROUNDS and r.review.get("objections")
                    else "revised"
                )
            ),
        }
        for r in state.rounds
    ]
    return {
        "conclusion_id": str(uuid.uuid4()),
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "debate_rounds_used": round_no,
        "goal": spec.get("goal", ""),
        "requirements": spec.get("requirements", []),
        "non_goals": proposal.non_goals,
        "constraints": spec.get("constraints", []),
        "chosen_approach": proposal.chosen_approach.model_dump(),
        "rejected_alternatives": [a.model_dump() for a in proposal.rejected_alternatives],
        "acceptance_criteria": [a.model_dump() for a in proposal.acceptance_criteria],
        "module_boundaries": [m.model_dump() for m in proposal.module_boundaries],
        "security_and_performance": proposal.security_and_performance,
        "open_questions": [q.model_dump() for q in review.open_questions],
        "decision_log": decision_log,
        "status": "approved",
    }


# ---------------------------------------------------------------------------
# Hard-block check - security / data loss / scope expansion (fix #6 cua review)
# ---------------------------------------------------------------------------

# HEURISTIC, khong day du. Muc dich la bat cac truong hop ro rang nhat truoc
# khi den nguoi that. Khong thay the mot buoc security review that su.
_RISK_KEYWORDS = (
    "delete", "drop table", "wipe", "disable auth", "disable_auth",
    "bypass auth", "bypass_auth", "secret", "credential", "exfiltrate",
    "xoa toan bo", "vo hieu hoa xac thuc",
)


def hard_block_check(conclusion: Conclusion) -> list[str]:
    """Tra ve danh sach ly do block cung (khong lien quan diem so). Neu mot
    module co tu khoa rui ro trong responsibilities/interfaces ma KHONG co
    dong nao trong security_and_performance nhac toi tu khoa do -> block."""
    reasons: list[str] = []
    security_text = " ".join(conclusion.security_and_performance).lower()

    for m in conclusion.module_boundaries:
        module_text = " ".join(m.responsibilities + [i.contract for i in m.interfaces]).lower()
        hits = [kw for kw in _RISK_KEYWORDS if kw in module_text]
        uncovered = [kw for kw in hits if kw not in security_text]
        if uncovered:
            reasons.append(
                f"module '{m.module_id}' co hanh vi rui ro ({uncovered}) nhung "
                f"khong duoc de cap trong security_and_performance"
            )
    return reasons


# ---------------------------------------------------------------------------
# Clarifier gate - chay SAU khi Clarifier da parse thanh cong
# ---------------------------------------------------------------------------

def clarify_gate(clarified: ClarifierResult) -> tuple[bool, list[str]]:
    """Quyet dinh tiep tuc theo strategy cua Clarifier:
    - proceed -> cho phep vao debate
    - ask_user -> can hoi them nguoi dung (chua ro)
    - block -> chan (khong du an toan / khong du thong tin)
    Tra ve (passed, reasons). Neu khong passed, pipeline phai escalate/block."""
    if clarified.strategy == "ask_user":
        return False, ["Clarifier can hoi them nguoi dung: " + "; ".join(clarified.unknowns)]
    if clarified.strategy == "block":
        return False, ["Clarifier block: " + "; ".join(clarified.unknowns)]
    return True, []


# ---------------------------------------------------------------------------
# Plan gate - chay SAU khi Conclusion da qua pydantic validation
# ---------------------------------------------------------------------------

def plan_gate(conclusion: Conclusion) -> tuple[bool, list[str]]:
    """Cau truc co ban (requirement<->acceptance criteria, module non-empty...)
    da duoc pydantic dam bao khi parse Conclusion. Ham nay chi con kiem tra
    phan business-logic khong the/khong nen nhet vao model: open_questions
    con unresolved, va hard-block security/data-loss."""
    reasons: list[str] = []

    unresolved = [q for q in conclusion.open_questions if not q.resolved]
    if unresolved:
        reasons.append(f"Con {len(unresolved)} open_question chua resolved")

    reasons.extend(hard_block_check(conclusion))

    return (len(reasons) == 0), reasons


# ---------------------------------------------------------------------------
# Worker preflight gate (fix #4 - gate THAT, khong chi mo ta bang text)
# ---------------------------------------------------------------------------

QUESTION_ROUTING = {
    "local_implementation": "worker_self_decide",
    "cross_module_interface": "header",
    "requirement_ambiguity": "consultant_or_user",
    "security_or_destructive_risk": "auto_block",
}


def route_worker_question(category: str) -> str:
    return QUESTION_ROUTING.get(category, "user")


def preflight_gate(preflight: WorkerPreflight) -> tuple[bool, list[str]]:
    """preflight.ready=True + con cau hoi blocking chua tra loi la khong the
    xay ra vi da bi chan boi validator khi parse. Gate nay xu ly phan con lai:
    dinh tuyen cau hoi chua tra loi, va nguong confidence toi thieu."""
    reasons: list[str] = []

    unanswered = [q for q in preflight.questions if not q.answered]
    for q in unanswered:
        route = route_worker_question(q.category)
        if route == "auto_block":
            reasons.append(f"Cau hoi security chua tra loi, tu dong block: {q.question}")

    if not preflight.ready:
        reasons.append("Worker tu bao ready=False")

    if preflight.confidence < 0.5:
        reasons.append(f"Confidence qua thap ({preflight.confidence}) - can nguoi xem lai")

    return (len(reasons) == 0), reasons


# ---------------------------------------------------------------------------
# Checking gate - KHONG doc 'passed' tu Checker (fix #1). Merge duoc tu tinh.
# ---------------------------------------------------------------------------

DEFECT_ROUTING = {
    "implementation": "responsible_worker",
    "module_interface": "header_and_affected_workers",
    "requirement_mismatch": "reopen_header_consultant_debate",
    "intent_unclear": "user",
}


def compute_merge_decision(
    checker_result: CheckerResult,
    implementer_ids: set[str],
    logger: DecisionLogger,
    *,
    review_receipt=None,
    require_trusted_review: bool = False,
    review_risk: str = "LOW",
    calibrated_strategy_pairs=frozenset(),
) -> dict:
    """CheckerResult schema KHONG co field 'passed' - khong the 'tin nham'
    duoc vi field do khong ton tai. Merge duoc tinh tu 3 dieu kien:
      - khong co defect severity=blocking
      - test_evidence.all_passed
      - reviewer_id khong trung voi bat ky implementer nao (worker khong
        duoc duyet chinh san pham cua minh)
    """
    reasons: list[str] = []

    # In enforced mode, model-returned reviewer_id is never an authority.
    if require_trusted_review or review_receipt is not None:
        from workflow_core.verification_policy import Risk, evaluate_receipt

        try:
            risk = Risk(review_risk.upper())
            independent, failures = evaluate_receipt(
                review_receipt, risk=risk,
                calibrated_strategy_pairs=frozenset(calibrated_strategy_pairs),
            )
        except (ValueError, AttributeError, TypeError) as exc:
            independent, failures = False, ("INVALID_REVIEW_POLICY: " + str(exc),)
        if not independent:
            reasons.extend("REVIEW_INDEPENDENCE: " + f for f in failures)
        logger.log("trusted_review_evaluated", risk=review_risk,
                   approved=independent, failures=failures)
    else:
        # Transitional compatibility ONLY: this is not reviewer attestation.
        logger.log("legacy_reviewer_identity_not_attested",
                   model_claimed_reviewer_id=checker_result.reviewer_id)
        if checker_result.reviewer_id in implementer_ids:
            reasons.append(
                f"reviewer_id '{checker_result.reviewer_id}' trung voi implementer - "
                f"vi pham quy tac worker khong duoc tu duyet"
            )

    # fix lo hong test_evidence: khong tin so lieu LLM tu khai. Chi so lieu co
    # provenance 'verified' (orchestrator tu chay test) moi duoc dung de merge.
    if not checker_result.test_evidence.is_verified:
        reasons.append(
            "test_evidence chua duoc kiem chung (source="
            f"'{checker_result.test_evidence.source}') - phai co ket qua test "
            "do orchestrator tu chay ('verified'), khong nhan so lieu LLM tu khai"
        )

    if not checker_result.test_evidence.all_passed:
        reasons.append(
            f"automated tests chua pass het: {checker_result.test_evidence.passed}/"
            f"{checker_result.test_evidence.total}"
        )

    blocking_defects = [d for d in checker_result.defects if d.severity == "blocking"]
    if blocking_defects:
        reasons.append(f"con {len(blocking_defects)} defect severity=blocking")

    logger.log(
        "merge_decision_computed",
        reviewer_id=checker_result.reviewer_id,
        blocking_defect_count=len(blocking_defects),
        tests=checker_result.test_evidence.model_dump(),
        reasons=reasons,
    )

    if reasons:
        routes = [
            {"defect": d.model_dump(), "route_to": DEFECT_ROUTING[d.layer]}
            for d in blocking_defects
        ]
        return {"decision": "blocked", "reasons": reasons, "routes": routes}

    return {"decision": "merge"}


def verify_test_evidence(artifact: dict, logger: DecisionLogger, test_runner=None):
    """XAC MINH test THAT thay vi tin so lieu LLM tu khai (fix lo hong
    test_evidence). test_runner la callable(artifact)->{'total','passed','failed'}
    chay test that (vd pytest trong sandbox). Khong co runner -> tra None ->
    checking_gate giu evidence self_reported -> compute_merge_decision chan merge
    (khong verifier = khong merge). Day la SEAM: cam pytest sandbox vao day tren
    may chinh, khong sua logic gate."""
    from workflow_core.models import AutomatedTestEvidence
    if test_runner is None:
        logger.log("test_verify_skipped", reason="khong co test_runner")
        return None
    try:
        c = test_runner(artifact)
        ev = AutomatedTestEvidence(total=c["total"], passed=c["passed"],
                                   failed=c["failed"], source="verified")
        logger.log("test_verified", tests=ev.model_dump())
        return ev
    except Exception as e:  # noqa: BLE001
        logger.log("test_verify_failed", error=str(e))
        return None


def checking_gate(
    artifact: dict,
    conclusion: Conclusion,
    implementer_ids: set[str],
    logger: DecisionLogger,
    client=None,
    test_runner=None,
    *,
    review_receipt=None,
    require_trusted_review: bool = False,
    review_risk: str = "LOW",
    calibrated_strategy_pairs=frozenset(),
) -> dict:
    ok, raw_result = _run_stage("checker", call_checker, logger,
                                artifact, conclusion.model_dump(), logger, client)
    if not ok:
        return {"decision": "blocked", "reasons": raw_result}
    try:
        result = safe_parse(CheckerResult, raw_result, "checker_result", logger)
    except ModelResponseError:
        return {"decision": "blocked", "reasons": ["Checker tra ve ket qua khong hop le"]}

    # fix lo hong test_evidence: chay test THAT, thay the so lieu LLM tu khai.
    verified = verify_test_evidence(artifact, logger, test_runner)
    if verified is not None:
        result = result.model_copy(update={"test_evidence": verified})

    return compute_merge_decision(
        result, implementer_ids, logger,
        review_receipt=review_receipt,
        require_trusted_review=require_trusted_review,
        review_risk=review_risk,
        calibrated_strategy_pairs=calibrated_strategy_pairs,
    )


# ---------------------------------------------------------------------------
# Pipeline top-level
# ---------------------------------------------------------------------------

def run_pipeline(spec: dict, logger: DecisionLogger | None = None,
                 client=None, test_runner=None, *,
                 review_receipt=None, require_trusted_review: bool = False,
                 review_risk: str = "LOW",
                 calibrated_strategy_pairs=frozenset()) -> dict:
    """Chay toan bo pipeline end-to-end:
    debate -> plan_gate -> chia module -> preflight_gate -> worker implement
    -> checking_gate -> merge / blocked.

    Neu con bat ky agent nao khong the goi (thieu API key / CLI), ket qua se
    la {'status': 'escalated_to_user', ...} - khong crash pipeline.
    """
    logger = logger or DecisionLogger()

    # 0) Clarifier lam ro y dinh truoc khi Header lap ke hoach
    ok, raw_clarified = _run_stage("clarifier", call_clarifier, logger, spec, logger, client)
    if not ok:
        return {"status": Stage.ESCALATED.value, "reasons": raw_clarified,
                "run_id": logger.run_id}
    try:
        clarified = safe_parse(ClarifierResult, raw_clarified, "clarifier", logger)
    except ModelResponseError:
        return {"status": Stage.ESCALATED.value,
                "reasons": ["Clarifier tra ve ket qua khong hop le"],
                "run_id": logger.run_id}
    logger.log("clarified", intent=clarified.intent, strategy=clarified.strategy)

    c_ok, c_reasons = clarify_gate(clarified)
    if not c_ok:
        return {"status": Stage.ESCALATED.value, "reasons": c_reasons,
                "run_id": logger.run_id}

    debate = run_debate(spec, logger, client)
    if debate.status != Stage.CONCLUSION:
        return {"status": debate.status.value, "reasons": debate.reasons, "run_id": logger.run_id}
    assert debate.conclusion is not None, "Stage.CONCLUSION phai co conclusion"

    passed, reasons = plan_gate(debate.conclusion)
    if not passed:
        return {"status": Stage.REJECTED.value, "reasons": reasons, "run_id": logger.run_id}

    conclusion = debate.conclusion
    conclusion_dict = conclusion.model_dump()

    # 1) Chia task cho tung module. Worker chi duoc chia nho ben trong module
    #    cua chinh minh; giao toan bo module_boundaries cho worker.
    tasks = [
        {
            "task_id": m.module_id,
            "module_id": m.module_id,
            "conclusion_id": conclusion.conclusion_id,
        }
        for m in conclusion.module_boundaries
    ]
    if not tasks:
        return {"status": Stage.REJECTED.value, "reasons": ["Khong co module nao de giao task"],
                "run_id": logger.run_id}

    # 2) Worker preflight cho tung module - gate THAT truoc khi duoc viet code
    for task in tasks:
        ok, raw = _run_stage("worker_preflight", call_worker, logger,
                             task, conclusion_dict, logger, client)
        if not ok:
            return {"status": Stage.ESCALATED.value,
                    "reasons": [f"Worker '{task['module_id']}' khong goi duoc: {raw[0]}"],
                    "run_id": logger.run_id}
        preflight_ok, preflight = _preflight_ok(raw, logger)
        if not preflight_ok:
            if preflight is None:
                return {"status": Stage.ESCALATED.value,
                        "reasons": [f"Worker '{task['module_id']}' tra ve preflight khong hop le"],
                        "run_id": logger.run_id}
            _, p_reasons = preflight_gate(preflight)
            return {"status": Stage.REJECTED.value,
                    "reasons": [f"Preflight cua module '{task['module_id']}' bi chan: {p_reasons}"],
                    "run_id": logger.run_id}

    # 3) Worker implement tung module sau khi preflight da duoc chap thuan
    implementer_ids = set()
    artifacts: dict[str, dict] = {}
    for task in tasks:
        ok, raw_impl = _run_stage("worker_implement", call_worker_implement, logger,
                                  task, conclusion_dict, logger, client)
        if not ok:
            return {"status": Stage.ESCALATED.value,
                    "reasons": [f"Worker '{task['module_id']}' khong goi duoc: {raw_impl[0]}"],
                    "run_id": logger.run_id}
        try:
            impl = _parse_implementation(raw_impl, logger)
        except ModelResponseError:
            return {"status": Stage.ESCALATED.value,
                    "reasons": [f"Worker '{task['module_id']}' tra ve artifact khong hop le"],
                    "run_id": logger.run_id}
        implementer_ids.add(impl["worker_id"])
        artifacts[task["module_id"]] = impl["artifact"]

    # 4) Checker doc lap duyet toan bo artifact, merge duoc tu tinh
    merged_artifact = {"modules": artifacts}
    check = checking_gate(
        merged_artifact, conclusion, implementer_ids, logger,
        client, test_runner,
        review_receipt=review_receipt,
        require_trusted_review=require_trusted_review,
        review_risk=review_risk,
        calibrated_strategy_pairs=calibrated_strategy_pairs,
    )
    result = {"status": check["decision"], "run_id": logger.run_id, "conclusion": conclusion_dict}
    if "reasons" in check:
        result["reasons"] = check["reasons"]
    if "routes" in check:
        result["routes"] = check["routes"]
    return result


def _run_stage(stage_name: str, fn, logger: DecisionLogger, *args) -> tuple[bool, Any]:
    """Chay mot giai doan goi agent. Bat loi AgentUnavailableError va
    ModelResponseError de tra ve (False, reasons) thay vi crash pipeline."""
    try:
        return True, fn(*args)
    except (AgentUnavailableError, ModelResponseError) as e:
        logger.log("stage_failed", stage=stage_name, error=str(e))
        return False, [f"{stage_name} khong chay duoc: {e}"]


def _parse_implementation(raw: dict, logger: DecisionLogger) -> dict:
    """Validate artifact worker tra ve sau khi implement. Bat buoc co:
    worker_id, artifact (noi dung thay doi), va test_evidence de Checker dung."""
    from workflow_core.agent_adapter import validate_implementation
    try:
        validate_implementation(raw)
    except ValueError as e:
        raise ModelResponseError("worker_implement", raw, [{"msg": str(e)}]) from e
    logger.log("worker_implemented", worker_id=raw["worker_id"], module=raw.get("module_id"))
    return raw


def _preflight_ok(raw: dict, logger: DecisionLogger) -> tuple[bool, WorkerPreflight | None]:
    try:
        preflight = safe_parse(WorkerPreflight, raw, "worker_preflight", logger)
    except ModelResponseError:
        return False, None
    ok, reasons = preflight_gate(preflight)
    if not ok:
        logger.log("preflight_blocked", reasons=reasons)
    return ok, preflight
