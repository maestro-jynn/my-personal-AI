---
name: implement-ticket
description: Execute one bounded implementation ticket using a preflight check and test-first vertical slices. Use for Worker agents after a Conclusion is approved.
---

# Implement Ticket

Accept one assigned task plus its approved Conclusion context. Do not expand scope.

Before editing, return a preflight JSON containing `task_id`, `understanding`, `dependencies`, `technical_decisions`, `questions`, `confidence`, and `ready`.

- Local implementation choices: decide and record them.
- Cross-module interface questions: route to Header.
- Requirement ambiguity: route to Consultant or user.
- Security, destructive, or data-loss risk: set `ready: false` and block.

When `ready` is true, work in vertical TDD slices: select an agreed public seam, write one failing behavior test, implement only enough to pass it, and repeat. Do not test internals, batch-write speculative tests, self-approve, or change another worker's module without a routed decision.

Return changed artifacts, executed tests, remaining risks, and evidence for each acceptance criterion.