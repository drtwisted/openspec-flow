# Proposal

## Why

Fixing the duplicate Step 4 Commit Plan and unattended decisions digest output in `apply-wave` (`eliminate-duplicate-step4-commit-output`) eliminated one concrete token-burn bug, but the broader `openspec-flow` skill suite (`skills/apply-wave/SKILL.md` at 304 lines / 31.6 KB and `skills/plan-waves/SKILL.md` at 333 lines / 31.2 KB), bundled `decisions.py` CLI, and multi-subagent handoff contracts have never been systematically audited or optimized for token efficiency. Across multi-wave, multi-subagent runs, baseline skill prompt duplication (~62.8 KB combined), repeated CLI/validation invocations (up to 5x `decisions.py validate --strict` per phase), verbose passing verifier payloads, and unaudited interactive gates compound input and output token costs.

> **Non-Negotiable Principle (Effectiveness-First Guardrail):**
> **Never sacrifice workflow effectiveness, accuracy, gate safety, autonomy, or end-to-end execution efficiency for the mere sake of lower token usage.** Every token-reduction optimization in this epic MUST preserve or improve agent comprehension, first-pass accuracy, strict independent verification, and end-to-end turnaround time. Saving tokens by inducing extra retries, lost context, skipped checks, or weaker verification is explicitly out of bounds.

This epic supersedes the pre-existing untracked proposal-only draft `openspec/changes/investigate-workflow-token-burn/` (kept untouched and excluded from Tier 1 commits to maintain dirty-tree isolation).

## What Changes

Organize the `openspec-flow` token-efficiency initiative as a 3-tier, just-in-time OpenSpec cascade (`epic-1-token-efficiency` -> 4 Waves -> atomic Phases):

- **In-Scope:**
  - **Wave 1 (`epic-1-token-efficiency-wave-1-baseline-and-benchmarks`):** Conduct a quantitative audit across all four token-burn surfaces (skill prompts, CLI/validation churn, subagent handoff/verifier payloads, remaining interactive gates) and ship a reproducible, stdlib-only token-footprint measurement & regression benchmark harness (with optional external transcript ingestion).
  - **Wave 2 (`epic-1-token-efficiency-wave-2-skill-prompt-compaction`):** Deduplicate and compress `skills/apply-wave/SKILL.md` and `skills/plan-waves/SKILL.md` (evaluating progressive disclosure via `references/*.md` vs. single-file compaction) and eliminate any remaining cross-turn output duplication at interactive gates while preserving every safety invariant and multi-harness portability.
  - **Wave 3 (`epic-1-token-efficiency-wave-3-cli-and-validation-trim`):** Trim redundant `openspec` and `decisions.py` validation/read loops where state has not mutated, and add compact/budgeted output modes to `decisions.py` (`summary`, `list`, and related diagnostics) without compromising strict validation or auditability.
  - **Wave 4 (`epic-1-token-efficiency-wave-4-handoff-and-verifier-slim`):** Compact Step 1 dispatch prompts, Step 2 verifier PASS-vs-FAIL response contracts, and retry-loop context hygiene while keeping fresh, independent higher-tier verification strictly intact.
- **Deferred (with Explicit Extension Seams):**
  - Automated multi-provider live LLM API token billing telemetry or remote analytics dashboards (Wave 1's local benchmark script exposes structured JSON metrics so external telemetry can consume it later).
  - Harness-specific prompt caching headers or vendor-specific API flags outside standard Agent Skills files (each harness plugin manifest remains clean and portable).
- **Dropped:**
  - Relaxing or skipping Step 2 independent higher-tier verification, Explore-First Gates, `decisions.py` strict validation, or Step 4 non-simple Commit Plan hard stops to save tokens.
  - Compressing skill prose into terse/cryptic shorthand that degrades agent compliance, increases retries, or sacrifices execution efficiency.
- **Deferred Technical Decisions (delegated to specific waves):**
  - Exact token/byte estimation method and regression threshold ceilings -> **Wave 1**.
  - Whether cold-path templates/tables move into `skills/<name>/references/*.md` vs. remaining single-file `SKILL.md` -> **Wave 2**.
  - Exact validation-skip preconditions and `decisions.py` compact CLI flags/threshold defaults -> **Wave 3**.
  - Exact Step 2 passing-vs-failing verifier output schema and Step 1 context-passing contract -> **Wave 4**.

### 3-Tier Wave-to-Phase Cascade Summary

1. **Tier 1 (this epic):** `epic-1-token-efficiency` defines cross-cutting guardrails, scope boundaries, and scaffolds 4 proposal-only Wave handoffs.
2. **Tier 2 (`plan-waves`):** Each Wave (`epic-1-token-efficiency-wave-<W>-<wave-slug>`) is investigated just-in-time against the live codebase and decomposed into atomic `epic-1-token-efficiency-wave-<W>-phase-<P>-<phase-slug>` proposal-only handoffs.
3. **Tier 3 (`apply-wave`):** Each Phase is planned just-in-time (when `isPlanningComplete: false`), implemented, independently verified, archived, and committed.

## Capabilities

### New Capabilities

- `workflow-token-efficiency`: Cross-cutting effectiveness-first token-efficiency invariants, multi-harness portability and zero-dependency boundaries, baseline-before-optimization discipline, and the `epic-1-token-efficiency` 3-tier wave-to-phase cascade contract.

### Modified Capabilities

<!-- Downstream Waves 2-4 will introduce evidence-backed deltas on `wave-execution-autonomy` and `openspec-decision-tracking` once Wave 1 establishes baseline metrics. -->

## Impact

- **Planning artifacts (Tier 1):** `openspec/changes/epic-1-token-efficiency/` and 4 proposal-only wave handoffs (`openspec/changes/epic-1-token-efficiency-wave-1-baseline-and-benchmarks/` through `epic-1-token-efficiency-wave-4-handoff-and-verifier-slim/`).
- **Downstream implementation targets (Waves 1–4):** `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, optional `skills/*/references/`, `skills/apply-wave/scripts/decisions.py`, `skills/apply-wave/scripts/test_decisions.py`, repository measurement/benchmark scripts, and `openspec/specs/{wave-execution-autonomy,openspec-decision-tracking}/spec.md`.
- **Superseded draft:** `openspec/changes/investigate-workflow-token-burn/` (left untouched and excluded from Tier 1 commits).
