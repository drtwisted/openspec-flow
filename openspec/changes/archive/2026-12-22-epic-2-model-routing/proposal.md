# Proposal

## Why

`apply-wave` currently hardcodes a static 4-row `Model Tier Policy` (`Neon High`, `Hydrogen High` -> `flash`, `Hydrogen Mid` -> `flash_lite`) and treats any non-default Step 1 model upgrade as a Pre-Step 1 HARD STOP, escalating only after two failed verification/fix loops. Now that `invoke_subagent` can expose exact enabled Gemini `Model (Effort)` entries alongside the built-in abstract tiers (`inherit`, `flash_lite`, `flash`, `pro`), locking complex implementation tracks onto a lower-tier model wastes quota and wall-clock time on avoidable verify -> fix -> re-verify loops. Introducing a user-editable, layered YAML model-routing policy with signal-grounded complexity bands, live-enum resolution, and automatic abstract-tier fallback optimizes for **first-pass completion** while preserving strict verification rigor and multi-harness portability.

## What Changes

Organize the configurable subagent model-routing initiative as a 3-tier, just-in-time OpenSpec cascade (`epic-2-model-routing` -> 2 Waves -> atomic Phases):

- **In-Scope:**
  - **Wave 1 (`epic-2-model-routing-wave-1-policy-config-and-resolver`):** Define the layered YAML policy schema (`~/.config/openspec-flow/model-policy.yaml` global default + optional `openspec/model-policy.yaml` project override), seed the balanced Approach 1 band-to-model preference chain, ship a zero-dependency Python 3 stdlib CLI (`skills/apply-wave/scripts/model_policy.py` supporting `init`, `show`, `resolve`, and `validate --strict`) with deterministic live-enum matching and automatic abstract-tier fallback, and add a full `unittest` suite.
  - **Wave 2 (`epic-2-model-routing-wave-2-skill-integration-and-onboarding`):** Integrate the layered YAML policy and `model_policy.py` into `skills/apply-wave/SKILL.md` (one-time first-run interactive onboarding gate previewing the flow and editable file path, signal-grounded per-track band classification, autonomous right-sizing up to the cost ceiling, ceiling confirmation stop, strict Step 2 verifier floor, 1-fail smart retry step-up on logic/spec/design gaps, and Step 4 footprint alignment), synchronize `skills/plan-waves/SKILL.md`, update `openspec/specs/wave-execution-autonomy/spec.md`, and refresh `tests/token_benchmark.py` anchors and baseline metrics.
- **Deferred (with Explicit Extension Seams):**
  - Dynamic cost/quota telemetry feedback loops or automatic model re-ranking based on historical pass rates (the `model_policy.py` YAML schema and `resolve` JSON output preserve clean extension points).
  - Non-Gemini vendor-specific model catalog seeding (the preference chain + fallback tier model supports any harness's model strings when a user edits their YAML).
- **Dropped:**
  - Weakening the Step 2 independent verification floor below flagship tier (`Neon High` / `inherit` / `pro` minimum) to save tokens on trivial phases.
  - Auto-selecting `Orchestrator (Neon)` or `Orchestrator (Carbon)` for leaf subagents unless explicitly requested by the user.
  - Adding third-party Python dependencies (e.g., PyYAML) or non-standard keys inside `openspec/config.yaml`.
- **Deferred Technical Decisions (delegated to specific waves):**
  - Exact YAML file syntax subset, merge semantics between global and project YAML files, CLI flag/output shapes, and `resolve` fallback edge cases -> **Wave 1**.
  - Exact first-run onboarding picker copy, `SKILL.md` compaction budget against `tests/token_benchmark.py`, Step 4 handling of optional project `openspec/model-policy.yaml`, and `plan-waves` diagram label updates -> **Wave 2**.

### 3-Tier Wave-to-Phase Cascade Summary

1. **Tier 1 (this epic):** `epic-2-model-routing` defines cross-cutting model-routing invariants, scope partitions, and scaffolds 2 proposal-only Wave handoffs.
2. **Tier 2 (`plan-waves`):** Each Wave (`epic-2-model-routing-wave-<W>-<wave-slug>`) is investigated just-in-time against the live codebase and decomposed into atomic `epic-2-model-routing-wave-<W>-phase-<P>-<phase-slug>` proposal-only handoffs.
3. **Tier 3 (`apply-wave`):** Each Phase is planned just-in-time (`isPlanningComplete: false`), implemented, independently verified, archived, and committed.

## Capabilities

### New Capabilities

- `subagent-model-routing`: Cross-cutting contract for layered custom YAML subagent model/effort policy, signal-grounded complexity bands with cost-ceiling autonomy, strict verifier floor and smart retry escalation, deterministic live-enum resolution with abstract-tier fallback, zero-dependency stdlib CLI boundary, and the `epic-2-model-routing` 3-tier wave-to-phase cascade convention.

### Modified Capabilities

<!-- Downstream Wave 2 will introduce deltas on `wave-execution-autonomy` and `token-footprint-benchmarking` once Wave 1 establishes the policy schema and `model_policy.py` CLI contract. -->

## Impact

- **Planning artifacts (Tier 1):** `openspec/changes/epic-2-model-routing/` and 2 proposal-only wave handoffs (`openspec/changes/epic-2-model-routing-wave-1-policy-config-and-resolver/` and `openspec/changes/epic-2-model-routing-wave-2-skill-integration-and-onboarding/`).
- **Downstream implementation targets (Waves 1–2):** `skills/apply-wave/scripts/model_policy.py`, `skills/apply-wave/scripts/test_model_policy.py`, `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, `openspec/specs/{wave-execution-autonomy,token-footprint-benchmarking}/spec.md`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and plugin packaging/validation manifests.
- **Untouched pre-existing workspace file:** `HANDOFF.md` remains excluded from Tier 1 commits.
