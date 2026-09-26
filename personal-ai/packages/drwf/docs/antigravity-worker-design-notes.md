# Antigravity Team Worker — Design Notes

Status: Deferred for later discussion and implementation.

## Role in DRWF

Antigravity CLI is a specialized `team_worker` for large, decomposable tasks.
It is not the default Worker and does not replace the deterministic DRWF
orchestrator.

Current routing direction:

- DeepSeek CLI: default Worker for clear, routine implementation tasks.
- Codex CLI: Worker for logic-heavy, cross-module, concurrency, security, or
  algorithmically complex tasks.
- Antigravity CLI: team Worker for large tasks with stable module boundaries
  that benefit from internal parallelism.
- Claude Code: not used as a Worker due to cost considerations.

## Outer and Inner Orchestration

DRWF owns product-level module allocation, gates, budgets, and release routing.
Antigravity may subdivide only the single approved ticket/module assigned to it.

Antigravity and all of its subagents count as one logical DRWF Worker, but the
scheduler must reserve resources for the entire active subagent tree.

Only the Antigravity parent returns artifacts to DRWF. Inner agents may not
communicate directly with Header, Consultant, Checker, or the user.

## Required Workspace Isolation

Antigravity supports `inherit`, `branch`, and `share` workspace modes.

- When more than one subagent runs, require `workspace: branch`.
- Do not use `inherit` or `share` for parallel writers.
- Prefer a single write-enabled subagent.
- Keep research, analysis, and review subagents read-only.
- If multiple writers are unavoidable, use separate worktrees and require the
  parent to integrate their changes.

Worktree isolation protects Git state, but it does not protect secrets outside
the repository when the parent still has permission to read them.

## Context Envelope

Subagents start without the parent conversation history. Every subagent must
receive an explicit Context Envelope:

```json
{
  "conclusion_id": "...",
  "task_id": "...",
  "module_id": "...",
  "requirements": [],
  "acceptance_criteria": [],
  "interfaces": [],
  "non_goals": [],
  "allowed_paths": [],
  "forbidden_actions": []
}
```

Missing Context Envelope fields must block invocation rather than allow the
subagent to infer scope.

## Recursive Delegation

Antigravity permits nested subagent delegation. DRWF must prevent unbounded
agent trees.

Proposed internal contract:

```json
{
  "max_direct_subagents": 3,
  "max_tree_depth": 1,
  "subagents_may_spawn_subagents": false
}
```

`subagents_may_spawn_subagents` is a DRWF contract field, not necessarily a
native Antigravity setting. The adapter must enforce it by:

- omitting `invoke_subagent`;
- omitting `define_subagent`;
- setting `enable_subagent_tools` to false;
- rejecting observed descendants deeper than the approved depth.

## Permission Layers

Use three layers together:

1. Project-level file and command scopes define the maximum permission boundary.
2. A branch worktree isolates concurrent Git changes.
3. Per-subagent tool lists decide whether an agent may read, write, run
   commands, use MCP, or delegate.

Explicitly deny access to secrets and uncontrolled external actions, including:

- `.env` and credential files;
- SSH configuration and keys;
- `.git` internals;
- `git push`, merge, release, and deployment;
- destructive commands;
- infrastructure or database mutation without a separately approved gate.

## Team Worker Preflight

Proposed shape:

```json
{
  "worker_type": "antigravity_team",
  "workspace_policy": "branch",
  "max_direct_subagents": 3,
  "max_tree_depth": 1,
  "subagents_may_spawn_subagents": false,
  "context_envelope_required": true,
  "subagents": [
    {
      "role": "research",
      "model_tier": "flash",
      "write_enabled": false
    },
    {
      "role": "implementation",
      "model_tier": "pro",
      "write_enabled": true
    }
  ]
}
```

The deterministic orchestrator must approve this preflight before Antigravity
may start any subagent.

## Resource Accounting

Do not calculate capacity only by counting agents. Model tiers have different
cost and throughput.

Initially reserve capacity using configurable tier weights. Later calibrate
those weights from measured telemetry:

- model and tier;
- input, output, and cached tokens;
- active and completed subagents;
- background tasks;
- elapsed time;
- test and artifact output.

Logical slots and resource capacity are separate:

```text
logical_worker_slots = 1
reserved_capacity = parent + sum(active subagent tier weights)
```

## Checker Independence

The Checker must run outside the Antigravity Worker tree and must be read-only.
Prefer a provider different from the implementation Worker:

- DeepSeek Worker → OpenAI or Gemini Checker.
- Codex Worker → Gemini Checker.
- Antigravity/Gemini Worker → OpenAI or DeepSeek Checker.

No Antigravity parent or subagent may approve its own implementation.

## Open Questions for Later

- Exact non-interactive Antigravity CLI invocation and machine-readable output.
- How the adapter will observe and terminate nested agents.
- Tier-weight defaults and budget units.
- Whether one or multiple inner writers will be permitted.
- How branch worktree outputs are integrated and cleaned up.
- How status telemetry maps into `DecisionLogger`.
- Whether Antigravity is enabled only for explicitly approved tasks or selected
  automatically by the Worker router.
