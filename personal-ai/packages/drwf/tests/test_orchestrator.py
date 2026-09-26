"""
Test truc tiep cho tung phan vi du trong review v1. Muc dich: chung minh
7 loi da neu KHONG con xay ra, khong phai test tinh nang chung chung.
"""
import pytest
from pydantic import ValidationError

from workflow_core.models import (
    AutomatedTestEvidence,
    CheckerResult,
    Conclusion,
    ConsultantReview,
    Defect,
    WorkerPreflight,
)
from workflow_core.orchestrator import (
    DebateState,
    DecisionLogger,
    ModelResponseError,
    RoundRecord,
    compute_merge_decision,
    hard_block_check,
    safe_parse,
)


def _logger(tmp_path):
    return DecisionLogger(run_id="test", log_dir=tmp_path)


# --- Fix #1: passed=true kem blocking defect KHONG duoc merge ---------------

def test_checker_with_blocking_defect_never_merges(tmp_path):
    result = CheckerResult(
        reviewer_id="checker-1",
        defects=[Defect(layer="implementation", detail="null pointer", severity="blocking")],
        test_evidence=AutomatedTestEvidence(total=10, passed=10, failed=0),
    )
    decision = compute_merge_decision(
        result, implementer_ids={"worker-1"}, logger=_logger(tmp_path)
    )
    assert decision["decision"] == "blocked"
    assert any("blocking" in r for r in decision["reasons"])


def test_checker_result_schema_has_no_passed_field():
    # Neu caller co gui 'passed': True thi CheckerResult.model_validate se
    # bo qua field la (extra field mac dinh bi ignore trong pydantic v2),
    # khong the dung no de quyet dinh merge duoc vi model khong doc no.
    raw = {
        "reviewer_id": "checker-1",
        "passed": True,  # co gui nhung se bi bo qua
        "defects": [{"layer": "implementation", "detail": "bug", "severity": "blocking"}],
        "test_evidence": {"total": 1, "passed": 1, "failed": 0},
    }
    parsed = CheckerResult.model_validate(raw)
    assert not hasattr(parsed, "passed")


def test_reviewer_cannot_approve_own_work(tmp_path):
    result = CheckerResult(
        reviewer_id="worker-1",
        defects=[],
        test_evidence=AutomatedTestEvidence(total=5, passed=5, failed=0),
    )
    decision = compute_merge_decision(
        result, implementer_ids={"worker-1"}, logger=_logger(tmp_path)
    )
    assert decision["decision"] == "blocked"
    assert any("tu duyet" in r for r in decision["reasons"])


# --- Fix #2: response thieu field -> ModelResponseError co kiem soat -------

def test_malformed_consultant_response_is_rejected_not_crash(tmp_path):
    raw = {"objections": ["thieu approved"]}  # thieu field bat buoc 'approved'
    with pytest.raises(ModelResponseError):
        safe_parse(ConsultantReview, raw, "consultant_review", _logger(tmp_path))


# --- Fix #3: Conclusion rong / module=[{}] khong parse duoc ----------------

def test_empty_conclusion_fails_validation():
    with pytest.raises(ValidationError):
        Conclusion(
            conclusion_id="c1", created_at="2026-07-30T00:00:00",
            debate_rounds_used=1, goal="qua ngan",
            requirements=[], non_goals=[], constraints=[],
            chosen_approach={"summary": "x", "rationale": "y"},
            rejected_alternatives=[], acceptance_criteria=[],
            module_boundaries=[{}], security_and_performance=[],
            open_questions=[], decision_log=[], status="approved",
        )


def test_acceptance_criteria_must_cover_every_requirement():
    with pytest.raises(ValidationError):
        Conclusion(
            conclusion_id="c1", created_at="2026-07-30T00:00:00",
            debate_rounds_used=1, goal="mot muc tieu du dai",
            requirements=[{"id": "r1", "text": "lam X", "source": "user_input"}],
            non_goals=[], constraints=[],
            chosen_approach={"summary": "x", "rationale": "y"},
            rejected_alternatives=[], acceptance_criteria=[],  # thieu AC cho r1
            module_boundaries=[{
                "module_id": "m1", "name": "M1",
                "responsibilities": ["lam X"], "interfaces": [], "depends_on": [],
            }],
            security_and_performance=[], open_questions=[], decision_log=[],
            status="approved",
        )


# --- Fix #4: ready=True voi cau hoi security chua tra loi bi chan ----------

def test_worker_ready_true_with_unanswered_security_question_rejected():
    with pytest.raises(ValidationError):
        WorkerPreflight(
            task_id="t1", module_id="m1", understanding="hieu ro yeu cau module nay",
            dependencies=[], technical_decisions=[],
            questions=[{
                "question": "co nen ma hoa du lieu nay khong?",
                "category": "security_or_destructive_risk",
                "answered": False,
            }],
            confidence=0.9, ready=True,
        )


def test_worker_ready_true_ok_when_blocking_question_answered():
    wp = WorkerPreflight(
        task_id="t1", module_id="m1", understanding="hieu ro yeu cau module nay",
        dependencies=[], technical_decisions=[],
        questions=[{
            "question": "co nen ma hoa du lieu nay khong?",
            "category": "security_or_destructive_risk",
            "answered": True,
        }],
        confidence=0.9, ready=True,
    )
    assert wp.ready


# --- Fix #5: debate revision giu FULL history, khong chi prior_objections --

def test_debate_history_accumulates_across_rounds():
    state = DebateState(spec={"goal": "test"})
    state.rounds.append(RoundRecord(1, {"approach": "A"}, {"approved": False, "objections": ["x"]}))
    state.rounds.append(RoundRecord(2, {"approach": "B"}, {"approved": False, "objections": ["y"]}))
    payload = state.history_payload()
    assert len(payload) == 2
    assert payload[0]["proposal"]["approach"] == "A"
    assert payload[1]["review"]["objections"] == ["y"]


# --- Fix #6: approved=True kem objections khong rong bi tu choi khi parse --

def test_approved_with_objections_is_rejected():
    with pytest.raises(ValidationError):
        ConsultantReview(approved=True, objections=["van con van de"], open_questions=[])


def test_approved_without_objections_ok():
    cr = ConsultantReview(approved=True, objections=[], open_questions=[])
    assert cr.approved


# --- Fix #7: hard_block_check bat rui ro security chua duoc de cap ---------

def _minimal_conclusion(module_responsibilities, security_lines):
    return Conclusion(
        conclusion_id="c1", created_at="2026-07-30T00:00:00",
        debate_rounds_used=1, goal="mot muc tieu du dai de test",
        requirements=[{"id": "r1", "text": "lam X", "source": "user_input"}],
        non_goals=[], constraints=[],
        chosen_approach={"summary": "dung approach A", "rationale": "vi ly do B"},
        rejected_alternatives=[],
        acceptance_criteria=[{
            "requirement_id": "r1",
            "criterion": "X hoat dong",
            "test_type": "automated",
        }],
        module_boundaries=[{
            "module_id": "m1", "name": "M1",
            "responsibilities": module_responsibilities,
            "interfaces": [], "depends_on": [],
        }],
        security_and_performance=security_lines,
        open_questions=[], decision_log=[], status="approved",
    )


def test_hard_block_flags_uncovered_security_keyword():
    concl = _minimal_conclusion(["xoa toan bo du lieu cu"], security_lines=[])
    reasons = hard_block_check(concl)
    assert reasons, (
        "phai bi block vi 'xoa toan bo' khong duoc de cap "
        "trong security_and_performance"
    )


def test_hard_block_passes_when_keyword_is_covered():
    concl = _minimal_conclusion(
        ["xoa toan bo du lieu cu"],
        security_lines=["viec xoa toan bo du lieu cu da duoc soft-delete + backup 30 ngay"],
    )
    reasons = hard_block_check(concl)
    assert reasons == []
