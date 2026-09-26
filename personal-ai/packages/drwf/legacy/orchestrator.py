"""
Orchestrator quyet dinh (deterministic) cho pipeline:

Input -> Clarifier -> User xac nhan -> Header proposal
      -> Header <-> Consultant debate (toi da 3 vong)
      -> Conclusion -> chia module -> Worker preflight -> Worker implement
      -> Checker doc lap + test tu dong -> merge hoac route loi ve dung tang

QUAN TRONG: file nay KHONG tu goi model nao ca. Cac ham call_header(),
call_consultant(), call_worker(), call_checker() la stub - ban tu cam
API cua Codex / Claude / DeepSeek vao do. Logic dem vong, gate, va
dinh tuyen loi thi giu nguyen o day, vi day la phan PHAI deterministic,
khong duoc de model tu quyet dinh khi nao dung/sai.
"""

from __future__ import annotations

import datetime
import json
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

MAX_DEBATE_ROUNDS = 3
LOG_PATH = "decision_log.jsonl"


class Stage(Enum):
    CLARIFY = "clarify"
    USER_CONFIRM = "user_confirm"
    HEADER_PROPOSAL = "header_proposal"
    DEBATE = "debate"
    CONCLUSION = "conclusion"
    MODULE_SPLIT = "module_split"
    WORKER_PREFLIGHT = "worker_preflight"
    WORKER_IMPLEMENT = "worker_implement"
    CHECKING = "checking"
    MERGE = "merge"
    ESCALATED = "escalated_to_user"
    REJECTED = "rejected"


def _log(event: str, **payload: Any) -> None:
    """Ghi lai moi buoc quyet dinh: prompt, model, vote/objection, ket qua, chi phi.
    Bat buoc theo guardrail 'Record prompts, model versions, votes, reasoning, costs'."""
    entry = {
        "ts": datetime.datetime.utcnow().isoformat(),
        "event": event,
        **payload,
    }
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------------------
# Model call stubs - thay bang API call that o day
# ---------------------------------------------------------------------------

def call_header(spec: dict) -> dict:
    """Codex mo topic, de xuat approach. Tra ve proposal dict."""
    raise NotImplementedError("Cam API Codex vao day")


def call_consultant(proposal: dict, spec: dict) -> dict:
    """Claude phan bien proposal. Tra ve {'objections': [...], 'approved': bool}."""
    raise NotImplementedError("Cam API Claude vao day")


def call_worker(task: dict, conclusion: dict) -> dict:
    """DeepSeek worker. Tra ve Worker Preflight object (xem worker_preflight.schema.json)."""
    raise NotImplementedError("Cam API DeepSeek vao day")


def call_checker(artifact: dict, conclusion: dict) -> dict:
    """Checker doc lap, KHONG duoc la agent da viet code nay.
    Tra ve {'passed': bool, 'defects': [{'layer': ..., 'detail': ...}]}."""
    raise NotImplementedError("Cam API checker doc lap vao day")


# ---------------------------------------------------------------------------
# Debate loop - dieu kien dung PHAI la deterministic, khong de model tu quyet
# ---------------------------------------------------------------------------

@dataclass
class DebateResult:
    conclusion: dict | None
    status: Stage
    rounds_used: int
    decision_log: list = field(default_factory=list)


def run_debate(spec: dict) -> DebateResult:
    proposal = call_header(spec)
    _log("header_proposal", proposal=proposal)

    log: list[dict] = []
    for round_no in range(1, MAX_DEBATE_ROUNDS + 1):
        consult = call_consultant(proposal, spec)
        _log("consultant_review", round=round_no, result=consult)

        if consult.get("approved"):
            log.append({
                "round": round_no, "actor": "consultant",
                "outcome": "defended" if not consult.get("objections") else "revised",
            })
            conclusion = _build_conclusion(spec, proposal, consult, round_no, log)
            return DebateResult(conclusion, Stage.CONCLUSION, round_no, log)

        # Chua approve -> Header phai revise hoac defend, khong duoc Consultant
        # tu y sua proposal (giu accountability ro rang)
        log.append({
            "round": round_no, "actor": "consultant",
            "objection": "; ".join(consult.get("objections", [])),
            "outcome": "escalated" if round_no == MAX_DEBATE_ROUNDS else "revised",
        })
        if round_no == MAX_DEBATE_ROUNDS:
            break
        proposal = call_header({**spec, "prior_objections": consult["objections"]})
        _log("header_revision", round=round_no + 1, proposal=proposal)

    # Het vong ma van khong approve -> BAT BUOC escalate len user, khong
    # duoc de agent tu "thoa hiep" ngam
    _log("debate_escalated", rounds_used=MAX_DEBATE_ROUNDS, log=log)
    return DebateResult(None, Stage.ESCALATED, MAX_DEBATE_ROUNDS, log)


def _build_conclusion(spec, proposal, consult, round_no, log) -> dict:
    return {
        "conclusion_id": str(uuid.uuid4()),
        "created_at": datetime.datetime.utcnow().isoformat(),
        "debate_rounds_used": round_no,
        "goal": spec.get("goal", ""),
        "requirements": spec.get("requirements", []),
        "non_goals": proposal.get("non_goals", []),
        "constraints": spec.get("constraints", []),
        "chosen_approach": proposal.get("chosen_approach", {}),
        "rejected_alternatives": proposal.get("rejected_alternatives", []),
        "acceptance_criteria": proposal.get("acceptance_criteria", []),
        "module_boundaries": proposal.get("module_boundaries", []),
        "security_and_performance": proposal.get("security_and_performance", []),
        "open_questions": consult.get("open_questions", []),
        "decision_log": log,
        "status": "approved",
    }


# ---------------------------------------------------------------------------
# Plan gate - kiem tra Conclusion truoc khi cho worker bat dau
# ---------------------------------------------------------------------------

def plan_gate(conclusion: dict) -> tuple[bool, list[str]]:
    """Tra ve (passed, blocking_reasons). Day la hard-block, khong lien quan
    weighted score - security/data loss/missing requirement luon chan cung."""
    reasons = []

    req_ids = {r["id"] for r in conclusion.get("requirements", [])}
    ac_req_ids = {ac["requirement_id"] for ac in conclusion.get("acceptance_criteria", [])}
    missing_ac = req_ids - ac_req_ids
    if missing_ac:
        reasons.append(f"Requirement chua co acceptance criteria: {missing_ac}")

    unresolved = [q for q in conclusion.get("open_questions", []) if not q.get("resolved")]
    if unresolved:
        reasons.append(f"Con {len(unresolved)} open question chua giai quyet")

    if not conclusion.get("module_boundaries"):
        reasons.append("Chua co module_boundaries - khong the giao task cho worker")

    return (len(reasons) == 0), reasons


# ---------------------------------------------------------------------------
# Dinh tuyen cau hoi tu Worker Preflight
# ---------------------------------------------------------------------------

QUESTION_ROUTING = {
    "local_implementation": "worker_self_decide",
    "cross_module_interface": "header",
    "requirement_ambiguity": "consultant_or_user",
    "security_or_destructive_risk": "auto_block",
}


def route_worker_question(category: str) -> str:
    return QUESTION_ROUTING.get(category, "user")  # mac dinh an toan: hoi user


# ---------------------------------------------------------------------------
# Checking gate - route loi ve dung tang, khong phai luon day nguoc ve worker
# ---------------------------------------------------------------------------

DEFECT_ROUTING = {
    "implementation": "responsible_worker",
    "module_interface": "header_and_affected_workers",
    "requirement_mismatch": "reopen_header_consultant_debate",
    "intent_unclear": "user",
}


def checking_gate(artifact: dict, conclusion: dict) -> dict:
    result = call_checker(artifact, conclusion)
    _log("checking_result", result=result)

    if result["passed"]:
        return {"decision": "merge"}

    routed = [
        {"defect": d, "route_to": DEFECT_ROUTING.get(d["layer"], "user")}
        for d in result.get("defects", [])
    ]
    _log("checking_routed_defects", routed=routed)
    return {"decision": "blocked", "routes": routed}


# ---------------------------------------------------------------------------
# Vi du pipeline top-level (chua chay duoc cho den khi cam API that vao)
# ---------------------------------------------------------------------------

def run_pipeline(spec: dict) -> dict:
    debate = run_debate(spec)
    if debate.status == Stage.ESCALATED:
        return {"status": "escalated_to_user", "log": debate.decision_log}

    passed, reasons = plan_gate(debate.conclusion)
    if not passed:
        return {"status": "rejected", "reasons": reasons}

    # TODO: chia module (Header + Consultant), goi call_worker() cho tung
    # module, thu thap Worker Preflight, dinh tuyen cau hoi qua
    # route_worker_question(), roi moi cho worker implement.
    # TODO: sau khi worker implement xong, goi checking_gate() va xu ly
    # ket qua theo DEFECT_ROUTING.

    return {"status": "conclusion_ready", "conclusion": debate.conclusion}
