"""v0.2.1 integration tests against the REAL DRWF compute_merge_decision.

The fixture simulates a control-plane receipt. It does not certify a production
egress proxy, real CLI sandbox or statistical reviewer independence.
"""
from dataclasses import replace

import pytest

from workflow_core.models import AutomatedTestEvidence, CheckerResult
from workflow_core.orchestrator import DecisionLogger, compute_merge_decision
from workflow_core.verification_policy import (
    ContextEntry,
    ExplicitSourceSpan,
    ReviewReceipt,
    Risk,
    evaluate_receipt,
    expected_egress_bytes,
    manifest_bytes,
    sha256,
    validate_explicit_source,
)


def receipt(risk=Risk.LOW, cli_agent=False):
    entries = (
        ContextEntry.create("trusted_system", "review contract, not worker reasoning"),
        ContextEntry.create("frozen_contract", "lock after five failures"),
        ContextEntry.create("artifact_diff", "diff from verified snapshot"),
        ContextEntry.create("trusted_runner_evidence", "10/10 verified"),
    )
    payload = expected_egress_bytes(entries)
    artifact = sha256(b"immutable-artifact-v1")
    contract = sha256(b"frozen-contract-v1")
    return ReviewReceipt(
        risk=risk, worker_session="worker:001", checker_session="checker:002",
        worker_principal="worker-user", checker_principal="review-user",
        worker_workspace="worker-wt", checker_workspace="checker-wt",
        contract_hash_worker=contract, contract_hash_checker=contract,
        artifact_hash_expected=artifact, artifact_hash_checked=artifact,
        worker_strategy="implementation-first", checker_strategy="contract-first",
        entries=entries, egress_payload=payload, egress_payload_hash=sha256(payload),
        manifest_hash=sha256(manifest_bytes(entries)),
        evidence_source="verified", evidence_artifact_hash=artifact,
        cli_agent=cli_agent, restricted_filesystem=cli_agent,
        checker_read_only=True, checker_credentials_scoped=True,
        checker_workspace_isolated=True,
    )


CALIBRATED = frozenset({("implementation-first", "contract-first")})


def merge(r, tmp_path, *, risk="LOW", calibrated_pairs=frozenset(), claimed_id="worker-1"):
    checker = CheckerResult(
        reviewer_id=claimed_id,
        defects=[],
        test_evidence=AutomatedTestEvidence(total=10, passed=10, failed=0,
                                            source="verified"),
    )
    return compute_merge_decision(
        checker, {"worker-1"}, DecisionLogger(log_dir=tmp_path),
        review_receipt=r, require_trusted_review=True,
        review_risk=risk, calibrated_strategy_pairs=calibrated_pairs,
    )


def blocked(r, code, tmp_path, *, risk="LOW", pairs=frozenset()):
    decision = merge(r, tmp_path, risk=risk, calibrated_pairs=pairs,
                     claimed_id="different-model-id")
    assert decision["decision"] == "blocked", decision
    assert any(code in reason for reason in decision["reasons"]), decision


def test_I01_claimed_different_reviewer_but_same_session(tmp_path):
    r = receipt()
    blocked(replace(r, checker_session=r.worker_session),
            "SAME_OR_MISSING_SESSION", tmp_path)


def test_I02_worker_private_reasoning_in_manifest(tmp_path):
    r = receipt()
    entries = r.entries + (ContextEntry.create("worker_private_reasoning", "CoT"),)
    payload = expected_egress_bytes(entries)
    altered = replace(r, entries=entries, egress_payload=payload,
                      egress_payload_hash=sha256(payload),
                      manifest_hash=sha256(manifest_bytes(entries)))
    blocked(altered, "UNAUTHORIZED_CONTEXT", tmp_path)


def test_I03_egress_mutation_invalidates_receipt(tmp_path):
    r = receipt()
    blocked(replace(r, egress_payload=r.egress_payload + b" "),
            "EGRESS_HASH_MISMATCH", tmp_path)


def test_I04_same_strategy_cannot_claim_distinct_strategy(tmp_path):
    r = receipt(Risk.MEDIUM)
    blocked(replace(r, checker_strategy=r.worker_strategy), "STRATEGY_NOT_CALIBRATED",
            tmp_path, risk="MEDIUM", pairs=CALIBRATED)


def test_I05_high_risk_shared_workspace(tmp_path):
    r = receipt(Risk.HIGH)
    blocked(replace(r, checker_workspace=r.worker_workspace), "WORKSPACE_NOT_ISOLATED",
            tmp_path, risk="HIGH", pairs=CALIBRATED)


def test_I06_high_risk_overprivileged_checker(tmp_path):
    r = receipt(Risk.CRITICAL)
    blocked(replace(r, checker_read_only=False), "CHECKER_OVERPRIVILEGED",
            tmp_path, risk="CRITICAL", pairs=CALIBRATED)


def test_I07_stale_artifact(tmp_path):
    r = receipt()
    blocked(replace(r, artifact_hash_checked=sha256(b"older")),
            "ARTIFACT_MISMATCH", tmp_path)


def test_I08_self_reported_evidence(tmp_path):
    blocked(replace(receipt(), evidence_source="self_reported"),
            "UNTRUSTED_EVIDENCE", tmp_path)


def test_I09_valid_R1_attested_reviewer_can_pass_even_when_model_claims_worker(tmp_path):
    decision = merge(receipt(), tmp_path, claimed_id="worker-1")
    assert decision["decision"] == "merge", decision


def test_missing_receipt_fails_closed(tmp_path):
    blocked(None, "MISSING_TRUSTED_REVIEW_RECEIPT", tmp_path)


def test_unguarded_legacy_mode_logged_explicitly(tmp_path):
    checker = CheckerResult(
        reviewer_id="checker-2", defects=[],
        test_evidence=AutomatedTestEvidence(total=1, passed=1, failed=0,
                                            source="verified"),
    )
    logger = DecisionLogger(log_dir=tmp_path)
    result = compute_merge_decision(checker, {"worker-1"}, logger)
    assert result["decision"] == "merge"  # compatibility ONLY, not attested
    assert "legacy_reviewer_identity_not_attested" in logger.path.read_text()


def test_R2_requires_external_calibration(tmp_path):
    blocked(receipt(Risk.MEDIUM), "STRATEGY_NOT_CALIBRATED",
            tmp_path, risk="MEDIUM")


def test_cli_requires_isolated_filesystem(tmp_path):
    r = receipt(cli_agent=True)
    blocked(replace(r, restricted_filesystem=False), "UNRESTRICTED_CLI", tmp_path)


def test_unmanifested_tool_in_egress(tmp_path):
    r = receipt()
    payload = r.egress_payload.replace(b'"tools":[]', b'"tools":["shell"]')
    altered = replace(r, egress_payload=payload, egress_payload_hash=sha256(payload))
    blocked(altered, "UNMANIFESTED_EGRESS_CONTENT", tmp_path)


def test_UTF8_source_span_with_vietnamese_diacritics():
    source = "Không khóa sau 5 lần sai".encode("utf-8")
    phrase = "khóa sau 5 lần".encode("utf-8")
    start = source.index(phrase)
    span = ExplicitSourceSpan(sha256(source), start, start + len(phrase),
                              phrase.decode("utf-8"))
    assert validate_explicit_source(source, span) == (True, "SOURCE_BYTES_VERIFIED")
    assert validate_explicit_source(source, replace(span, start_byte=start + 1))[0] is False


def test_source_hash_mismatch():
    span = ExplicitSourceSpan(sha256(b"original"), 0, 4, "test")
    assert validate_explicit_source(b"test", span) == (False, "SOURCE_HASH_MISMATCH")


@pytest.mark.parametrize("risk", ["MEDIUM", "HIGH", "CRITICAL"])
def test_correct_calibrated_pairs_allow_valid_receipt(risk, tmp_path):
    r = receipt(Risk(risk))
    decision = merge(r, tmp_path, risk=risk, calibrated_pairs=CALIBRATED)
    assert decision["decision"] == "merge", decision


@pytest.mark.parametrize("field,code", [
    ("checker_session", "SAME_OR_MISSING_SESSION"),
    ("checker_principal", "SAME_OR_MISSING_PRINCIPAL"),
])
def test_missing_trusted_identity_fields_fail_closed(field, code, tmp_path):
    blocked(replace(receipt(), **{field: ""}), code, tmp_path)


def test_missing_R3_workspace_identity_fails_closed(tmp_path):
    blocked(replace(receipt(Risk.HIGH), checker_workspace=""),
            "WORKSPACE_NOT_ISOLATED", tmp_path, risk="HIGH", pairs=CALIBRATED)
