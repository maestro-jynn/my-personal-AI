# Kafka Model Provider Strategy

**Status:** APPROVED  
**Decision date:** 2026-10-01  
**Scope:** runtime model access, provider abstraction, Command Code roles, and monthly AI budget.

## 1. Decision

Kafka is **local-first and provider-agnostic**. External model services are replaceable enhancements, not core dependencies.

The runtime must expose a `Provider Interface` with at least two independent adapters:

```text
Kafka Core
   |
Provider Interface
   |-----------------------------|
   |                             |
Direct Local Adapter        LiteLLM Adapter
   |                             |
Ollama local            external/optional providers
                         |- Command Code Provider API
                         |- OpenAI API
                         |- Anthropic API
                         |- Gemini API
                         `- future providers
```

**Invariant:** Ollama must remain callable without LiteLLM. The architecture MUST NOT collapse into the single path `Kafka -> LiteLLM -> Ollama`.

If LiteLLM is unavailable, Kafka must still be able to execute an inference request through the Direct Local Adapter.

## 2. Why two adapters

LiteLLM is useful for provider normalization, routing, fallback, budgets and observability, but making all inference pass through LiteLLM would turn it into a single point of failure.

Therefore:

- `Direct Local Adapter -> Ollama` is the baseline runtime path.
- `LiteLLM Adapter` is an optional gateway for multi-provider capability.
- Multi-provider operation is an **enhancement, not a dependency**.
- Offline/local operation remains possible when cloud providers, Command Code, or LiteLLM are unavailable.

## 3. Provider responsibilities

### Direct Local Adapter

Purpose: guaranteed local baseline and offline path.

Responsibilities:
- call Ollama directly;
- expose the same internal provider contract used by other adapters;
- surface deterministic availability/errors to Kafka;
- work independently of LiteLLM and any cloud account.

### LiteLLM Adapter

Purpose: optional provider gateway/switchboard.

Responsibilities:
- normalize external provider calls;
- support per-role model selection;
- support fallback/retry where appropriate;
- expose spend/usage telemetry;
- keep provider-specific code out of Kafka Core.

LiteLLM does **not** own product-level orchestration. Kafka/DRWF decides what work should happen; LiteLLM only handles model infrastructure/routing beneath the Provider Interface.

## 4. Command Code — separate roles

Command Code has distinct roles and they MUST NOT be conflated.

### A. Development tool / CLI

Used by the developer to build, inspect and modify Kafka/DRWF repositories.

This is development tooling and is not required for Kafka runtime.

### B. Specialized coding executor

Kafka/DRWF may delegate a repository-oriented coding job to Command Code as an external executor/harness.

This role is about **how coding work is executed**, including file edits, shell/test loops and coding-agent behavior.

### C. Optional runtime model provider

With a plan that exposes the Provider API, Command Code may also be reachable through the LiteLLM Adapter as one replaceable inference provider.

This role is only model inference and is different from the coding-executor role.

**Invariant:** Command Code never becomes Kafka's top-level orchestrator.

## 5. ChatGPT Plus / Codex

ChatGPT Plus/Codex is primarily **development tooling** for architecture, reasoning, coding, review and repository work.

The ChatGPT Plus subscription is not treated as Kafka's runtime API contract. If OpenAI is used at runtime, it must be represented as an explicit replaceable provider through the provider layer, with API billing/configuration handled separately.

## 6. Verification relationship

Provider diversity does not define correctness.

Verification priority remains:

```text
1. Deterministic verification
2. Executable verification
3. Structural verification
4. LLM verification / cross-model review
```

The frozen contract is the authority, not an AI judge. Multi-model verification can increase independence, but it is optional and must not become a prerequisite for the verification core.

## 7. Fixed monthly budget decision

Approved fixed subscription stack:

| Component | Monthly cost | Role |
|---|---:|---|
| ChatGPT Plus / Codex | $20 | development, reasoning, complex coding/review |
| Command Code GOAT | $10 | coding executor + optional Provider API |
| LiteLLM OSS self-hosted | $0 license | optional model gateway |
| Ollama/local models | $0 API fee | baseline local runtime |
| **Fixed total** | **$30/month** | |

### Command Code plan decision

Upgrade from Command Code Go ($1) to **GOAT ($10)**.

Reason: the important architectural gain is not only the larger monthly credit pool; GOAT enables Provider API access so Kafka/LiteLLM can treat Command Code as a replaceable provider instead of a manual CLI-only tool.

Do **not** use multiple $1 Go accounts to aggregate promotional credits.

## 8. PAYG decision

Do **not** pre-purchase PAYG solely to reach a target monthly spend.

First operate with the fixed $30 stack and measure actual:
- monthly credit consumption;
- 5-hour rolling-cap pressure;
- weekly-cap pressure;
- burst workload from parallel agents.

Add PAYG only when observed runtime usage shows that burst capacity is needed. PAYG is treated as variable capacity, not part of the fixed baseline budget.

## 9. Phase 1 implementation order

Implementation order is mandatory:

1. Define the internal `Provider Interface`.
2. Implement **Direct Local Adapter -> Ollama**.
3. Add tests proving local inference works with LiteLLM unavailable.
4. Implement **LiteLLM Adapter**.
5. Add external providers / Command Code Provider API behind LiteLLM.
6. Add per-role routing and optional fallback policies.
7. Add usage/budget observability.

Minimum acceptance criterion:

> Given LiteLLM is unavailable, Kafka can still execute an inference request through the Direct Local Adapter using Ollama.

## 10. Failure behavior

- LiteLLM unavailable -> local adapter remains usable.
- Command Code unavailable/quota exhausted -> other providers or local adapter remain usable.
- Cloud/network unavailable -> local adapter remains usable.
- Ollama unavailable -> Kafka surfaces local-provider failure explicitly; optional external providers may still be used if policy allows.

No adapter failure is allowed to silently redefine verification contracts or merge decisions.

## 11. Source of truth

This file is the source of truth for model/provider architecture and the approved fixed budget. Other architecture, lifecycle and execution documents should reference this file rather than redefining provider topology independently.
