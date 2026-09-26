---
name: plan-conclusion
description: Turn a confirmed clarification contract into a bounded, reviewable implementation proposal. Use for the Header or lead-planner role before implementation begins.
---

# Plan Conclusion

Use only a confirmed clarification contract as the source of product intent.

1. Offer viable approaches and state their tradeoffs.
2. Choose a recommendation that satisfies every requirement and constraint.
3. Define module boundaries, interfaces, dependencies, acceptance criteria, risks, and testing seams.
4. Record rejected alternatives and open questions.
5. Create tasks that are independently implementable and non-overlapping.

Return a proposal, not code. Each decision must cite the requirement or constraint it serves. Do not invent product requirements, approve the proposal, or assign a worker permission beyond its task.

The output must contain `goal`, `requirements`, `non_goals`, `chosen_approach`, `rejected_alternatives`, `module_boundaries`, `dependencies`, `acceptance_criteria`, `risks`, and `open_questions`.