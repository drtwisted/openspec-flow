# Proposal

## Why

Once Wave 1 delivers the layered YAML policy schema and deterministic `model_policy.py` CLI, `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` must adopt the new routing flow—replacing the rigid static `Model Tier Policy` and universal Pre-Step 1 tier-override hard stop with one-time first-run onboarding, signal-grounded per-track right-sizing up to the cost ceiling, strict Step 2 verifier floor enforcement, and smart 1-fail retry step-up—while keeping token footprints and multi-harness benchmarks green.

## What Changes

- Integrate `model_policy.py` and the layered YAML policy into `skills/apply-wave/SKILL.md`:
  - One-time first-run interactive onboarding previewing the active routing table, cost ceiling, and editable file path before saving the YAML (silent on subsequent launches).
  - Signal-grounded per-track band classification (`mechanical`, `routine`, `complex`, `ceiling`) with autonomous dispatch up to the cost ceiling (`decisions.py` recorded) and Pre-Step 1 confirmation stop only on ceiling jumps, overlapping tracks, or ambiguity.
  - Explicit runtime resolution via live `invoke_subagent` `Model` enum (or `/swarm` models) with automatic abstract-tier fallback (`flash_lite`/`flash`/`pro`/`inherit`) and exclusion of `Orchestrator (*)` for leaf subagents unless requested.
  - Strict Step 2 flagship verifier floor (`Neon High` / `inherit`/`pro` min; `XHigh`/`Carbon` confirm) and 1-fail smart retry step-up on logic/spec/design gaps.
  - Step 4 Simple Footprint alignment for optional project-scoped `openspec/model-policy.yaml`.
- Synchronize `skills/plan-waves/SKILL.md` Tier 3 workflow summary labels with the new configurable model-routing behavior.
- Update durable OpenSpec specs (`wave-execution-autonomy`, `token-footprint-benchmarking`) and refresh `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and plugin packaging/validation checks.
- **Handoff Output:** Tier 2 investigation will decompose this wave into atomic proposal-only phase handoffs named `epic-2-model-routing-wave-2-phase-<P>-<phase-slug>`.

## Capabilities

### New Capabilities

<!-- None; builds on `subagent-model-routing` and `model-policy-cli`. -->

### Modified Capabilities

- `wave-execution-autonomy`: Replace rigid static tier override hard-stop with policy-driven autonomous right-sizing up to cost ceiling, first-run policy onboarding, live-enum + abstract-tier fallback, strict verifier floor, and 1-fail logic-gap retry step-up.
- `token-footprint-benchmarking`: Update `apply-wave` structural anchors and strip tests to verify the new model-routing policy, ceiling gate, and fallback invariants while keeping Surface 1 within effectiveness-first token bounds.

## Impact

- **Parent Epic:** `openspec/changes/epic-2-model-routing/`
- **Depends on:** `epic-2-model-routing-wave-1-policy-config-and-resolver`
- **Consumed by:** End users of `openspec-flow` across Antigravity, Claude Code, OpenCode, and Codex
- **Downstream code targets (executed in Tier 3 phases):** `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, `openspec/specs/{wave-execution-autonomy,token-footprint-benchmarking}/spec.md`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, `README.md`, and synced plugin manifests.
- **Open Questions to Investigate (in Tier 2 `openspec-explore`):**
  1. On first-run onboarding when neither global nor project YAML exists, what exact picker options should be offered (e.g., save user-global default vs. save project-scoped `openspec/model-policy.yaml` vs. use built-in defaults this run without saving)?
  2. Should creating or editing a project-scoped `openspec/model-policy.yaml` count as a Step 4 Simple Footprint denylist item (requiring explicit Commit Plan approval) or as allowed OpenSpec artifact footprint?
  3. How should `skills/apply-wave/SKILL.md` phrase authorization for exact `invoke_subagent` picker entries while staying strictly within Effectiveness-First Surface 1 token budgets in `tests/token_benchmark.py`?
  4. Which new structural anchors and strip tests should `tests/token_benchmark.py` and `tests/test_token_benchmark.py` enforce for configurable model routing and fallback safety?
