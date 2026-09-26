---
name: clarify-intent
description: Convert ambiguous free-form requests into a confirmed clarification contract. Use for the Clarifier role before planning, when requirements, scope, risks, constraints, or success criteria are unclear.
---

# Clarify Intent

Produce a shared artifact; do not propose an implementation.

1. Split the input into semantic units. Preserve each source statement.
2. Extract the goal, explicit requirements, constraints, non-goals, resources, risks, and acceptance criteria.
3. Mark every claim as `explicit` or `inferred`. Attach evidence and confidence to inferences.
4. List unknowns. Ask only questions whose answer can alter scope, safety, cost, acceptance, or the next decision.
5. Return `ask`, `confirm`, `research`, `proceed`, or `block`. Never silently turn an inference into a requirement.

Return JSON with `problem`, `intent`, `requirements`, `constraints`, `non_goals`, `resource_envelope`, `risks`, `unknowns`, `strategy`, and `status`.

Advance only when the user has confirmed material inferences, critical unknowns are resolved, and destructive or security risk is explicitly acknowledged. Use `intent_clarify` for deterministic section ordering when the input is a project presentation.