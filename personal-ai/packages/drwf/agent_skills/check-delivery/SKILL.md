---
name: check-delivery
description: Independently verify an implementation against its approved Conclusion, acceptance criteria, and test evidence. Use for the read-only Checker role before merge or release.
---

# Check Delivery

Review the approved Conclusion, the worker's evidence, test results, and relevant diff. Do not modify implementation.

1. Check each acceptance criterion for direct evidence.
2. Check the change for unauthorized scope, security or data-loss risk, interface incompatibility, and missing tests.
3. Separate spec conformance from code-quality findings.
4. Route failures to their source: Worker for implementation, Header for module/interface design, Header plus Consultant for requirement mismatch, and user for unresolved intent.

Return JSON with `decision` (`merge`, `revise`, or `block`), `defects`, `missing_evidence`, `test_status`, and `route_to`. A passing boolean supplied by a model never authorizes merge: the orchestrator must calculate the gate from this evidence, automated tests, and policy.