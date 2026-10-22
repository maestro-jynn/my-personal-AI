"""Silver Wolf DRWF v0.2.1: trusted-review policy research integration.

A ReviewReceipt must be constructed by a trusted control-plane/egress process.
This module validates the receipt's *consistency*, not the trustworthiness of
its issuer. A model response, CLI stdout or worker-generated JSON is NEVER a
trusted receipt. No production egress attestation or sandbox is provided here.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from enum import Enum
from typing import FrozenSet, Tuple


class Risk(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


RISK_TIERS = {
    Risk.LOW: "R1", Risk.MEDIUM: "R2",
    Risk.HIGH: "R3", Risk.CRITICAL: "R3",
}

ALLOWED_CONTEXT = frozenset({
    "trusted_system", "frozen_contract", "artifact_diff", "trusted_runner_evidence",
})


def sha256(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def canonical_json(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


@dataclass(frozen=True)
class ContextEntry:
    kind: str
    content: str
    content_hash: str

    @classmethod
    def create(cls, kind: str, content: str) -> "ContextEntry":
        return cls(kind, content, sha256(content.encode("utf-8")))


def manifest_bytes(entries: Tuple[ContextEntry, ...]) -> bytes:
    return canonical_json([
        {"kind": e.kind, "content_hash": e.content_hash} for e in entries
    ])


def expected_egress_bytes(entries: Tuple[ContextEntry, ...]) -> bytes:
    """Reference envelope. A real gateway must bind actual final-hop bytes.

    In production, provider/CLI-specific serializers must supply a trusted
    complete-payload representation including every tool, prompt and file read.
    """
    return canonical_json({
        "messages": [
            {"source_kind": e.kind, "content": e.content} for e in entries
        ],
        "tools": [],
    })


@dataclass(frozen=True)
class ReviewReceipt:
    # All fields MUST originate from authenticated control-plane records.
    risk: Risk
    worker_session: str
    checker_session: str
    worker_principal: str
    checker_principal: str
    worker_workspace: str
    checker_workspace: str
    contract_hash_worker: str
    contract_hash_checker: str
    artifact_hash_expected: str
    artifact_hash_checked: str
    worker_strategy: str
    checker_strategy: str
    entries: Tuple[ContextEntry, ...]
    egress_payload: bytes
    egress_payload_hash: str
    manifest_hash: str
    evidence_source: str
    evidence_artifact_hash: str
    cli_agent: bool = False
    restricted_filesystem: bool = False
    checker_read_only: bool = False
    checker_credentials_scoped: bool = False
    checker_workspace_isolated: bool = False


def evaluate_receipt(
    receipt: ReviewReceipt | None,
    *,
    risk: Risk,
    calibrated_strategy_pairs: FrozenSet[tuple[str, str]] = frozenset(),
) -> tuple[bool, tuple[str, ...]]:
    """Fail closed on missing or inconsistent CONTROL-PLANE receipt."""
    if receipt is None or not isinstance(receipt, ReviewReceipt):
        return False, ("MISSING_TRUSTED_REVIEW_RECEIPT",)
    errors: list[str] = []
    tier = RISK_TIERS[risk]
    if receipt.risk != risk:
        errors.append("RISK_MISMATCH")
    if (
        not receipt.worker_session
        or not receipt.checker_session
        or receipt.worker_session == receipt.checker_session
    ):
        errors.append("SAME_OR_MISSING_SESSION")
    if (
        not receipt.worker_principal
        or not receipt.checker_principal
        or receipt.worker_principal == receipt.checker_principal
    ):
        errors.append("SAME_OR_MISSING_PRINCIPAL")
    if not receipt.contract_hash_worker or receipt.contract_hash_worker != receipt.contract_hash_checker:
        errors.append("CONTRACT_MISMATCH")
    if not receipt.artifact_hash_expected or receipt.artifact_hash_expected != receipt.artifact_hash_checked:
        errors.append("ARTIFACT_MISMATCH")
    if (
        receipt.evidence_source != "verified"
        or receipt.evidence_artifact_hash != receipt.artifact_hash_checked
    ):
        errors.append("UNTRUSTED_EVIDENCE")
    if sha256(receipt.egress_payload) != receipt.egress_payload_hash:
        errors.append("EGRESS_HASH_MISMATCH")
    if sha256(manifest_bytes(receipt.entries)) != receipt.manifest_hash:
        errors.append("MANIFEST_HASH_MISMATCH")
    for entry in receipt.entries:
        if entry.kind not in ALLOWED_CONTEXT:
            errors.append("UNAUTHORIZED_CONTEXT")
        if sha256(entry.content.encode("utf-8")) != entry.content_hash:
            errors.append("ENTRY_HASH_MISMATCH")
    if receipt.egress_payload != expected_egress_bytes(receipt.entries):
        errors.append("UNMANIFESTED_EGRESS_CONTENT")
    if receipt.cli_agent and not receipt.restricted_filesystem:
        errors.append("UNRESTRICTED_CLI")
    if tier in ("R2", "R3"):
        pair = (receipt.worker_strategy, receipt.checker_strategy)
        if (
            not receipt.worker_strategy
            or receipt.worker_strategy == receipt.checker_strategy
            or pair not in calibrated_strategy_pairs
        ):
            errors.append("STRATEGY_NOT_CALIBRATED")
    if tier == "R3":
        if (
            not receipt.worker_workspace
            or not receipt.checker_workspace
            or receipt.worker_workspace == receipt.checker_workspace
            or not receipt.checker_workspace_isolated
        ):
            errors.append("WORKSPACE_NOT_ISOLATED")
        if not receipt.checker_read_only or not receipt.checker_credentials_scoped:
            errors.append("CHECKER_OVERPRIVILEGED")
    unique = tuple(sorted(set(errors)))
    return not unique, unique


@dataclass(frozen=True)
class ExplicitSourceSpan:
    source_hash: str
    start_byte: int
    end_byte: int
    excerpt: str
    origin: str = "user_explicit"


def validate_explicit_source(source_bytes: bytes, span: ExplicitSourceSpan) -> tuple[bool, str]:
    """Byte-accurate authenticity only; not semantic fidelity."""
    if span.origin != "user_explicit":
        return False, "NOT_USER_EXPLICIT"
    if sha256(source_bytes) != span.source_hash:
        return False, "SOURCE_HASH_MISMATCH"
    if not 0 <= span.start_byte < span.end_byte <= len(source_bytes):
        return False, "SOURCE_OFFSET_INVALID"
    try:
        quoted = span.excerpt.encode("utf-8")
    except UnicodeEncodeError:
        return False, "SOURCE_ENCODING_INVALID"
    if source_bytes[span.start_byte:span.end_byte] != quoted:
        return False, "SOURCE_SPAN_MISMATCH"
    return True, "SOURCE_BYTES_VERIFIED"
