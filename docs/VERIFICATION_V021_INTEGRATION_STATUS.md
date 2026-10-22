# Silver Wolf Verification v0.2.1 — Integration experiment

Status: **research feature branch**, not production security certification.

## Current behavior

- `workflow_core.verification_policy` evaluates a **control-plane-issued**
  `ReviewReceipt` for R1/R2/R3 policy consistency, immutable contract and
  artifact hashes, context allowlisting, reference egress-envelope binding,
  verified evidence provenance and CLI filesystem restrictions.
- `compute_merge_decision`, `checking_gate` and `run_pipeline` now accept
  `require_trusted_review=True`, `review_receipt`, `review_risk`, and
  `calibrated_strategy_pairs`. The strict path **blocks** when receipt is
  absent, invalid or stale. Checker-returned `reviewer_id` does not determine
  independence in this strict path.
- Default is **legacy compatibility** to avoid silently breaking current
  DRWF consumers. It logs `legacy_reviewer_identity_not_attested` and
  **does not provide the v0.2.1 security guarantee**. Production must not
  rely on this legacy path for trusted merges.

## Critical missing pieces

1. No authenticated real Control Plane issuer/record store for receipts yet.
   **Never** pass model output, CLI stdout, user content or Worker JSON as
   `ReviewReceipt`. A Python object alone is not cryptographic proof.
2. The `expected_egress_bytes` format is a **reference envelope**, not a
   provider-specific wire payload. A real trusted final-hop gateway must bind
   the exact final request bytes after adapters, including system prompts,
   tools and dynamically fetched files. CLI tools must run in a filesystem
   and network sandbox with reads logged and permitted by the manifest.
3. R2/R3 strategy-pair calibration requires separately collected error
   detection data. Supplying arbitrary `calibrated_strategy_pairs` in a
   caller is **not sufficient for production assurance**; the registered
   calibration evidence must be checked under Control Plane authority.
4. AC fidelity and source-span helpers are not automatically hooked to
   `Conclusion`/contract freeze. They are only byte-level authenticity
   checks; false-context citations and semantic ambiguity still require review.
5. This change has **not** provided a production test runner, distributed
   worker execution, actual provider calls, or end-to-end security validation.

## Research tests

`tests/test_verification_v021.py` invokes the actual DRWF
`compute_merge_decision` with simulated trusted receipts. It covers
I01–I09 plus strict missing-receipt, CLI, unmanifested egress, source span,
legacy telemetry and R2 calibration cases.

Run from `personal-ai/packages/drwf`:

```sh
python -m pip install -e ".[dev]"
python -m pytest -q tests/test_verification_v021.py
python -m pytest -q
```

This feature branch must stay unmerged until those commands, static checks
and a trustworthy runtime integration can be demonstrated.
