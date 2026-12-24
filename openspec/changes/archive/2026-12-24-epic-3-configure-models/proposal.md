# Proposal

## Why

While `openspec-flow` already ships layered YAML model-routing configuration (`~/.config/openspec-flow/model-policy.yaml` + optional `openspec/model-policy.yaml`) and the `model_policy.py` CLI (`init`, `show`, `resolve`, `validate`), users today only see a one-shot first-run `init` prompt during `apply-wave` and must hand-edit raw YAML to fine-tune bands, pick cost/quality profiles, manage sparse project overrides, or inspect which layer owns each setting. Introducing a dedicated `configure-models` skill backed by structured mutation, preset, sparse-override, and layer-attribution commands in `model_policy.py` gives users a safe, interactive, multi-harness way to set up and fine-tune global and project-specific model routing anytime without fighting YAML syntax or accidentally breaking verifier-floor invariants.

## What Changes

Organize the interactive model-routing configuration initiative as a 3-tier, just-in-time OpenSpec cascade (`epic-3-configure-models` -> 2 Waves -> atomic Phases):

- **In-Scope:**
  - **Wave 1 (`epic-3-configure-models-wave-1-policy-cli-mutations`):** Extend `skills/apply-wave/scripts/model_policy.py` in place (zero-dependency Python 3 stdlib, 100% backward-compatible with existing `init`, `show`, `resolve`, and `validate` commands) with named presets (`economy`, `balanced`, `quality`), structured per-field mutation and sparse-override commands (`set`, `unset`, `reset` targeting `--global` or `--project`), pre-write strict schema + verifier-floor validation with `--dry-run` preview, and layer-attribution / diff inspection (`default` vs. `global` vs. `project` plus live-enum vs. abstract-tier fallback simulation), backed by comprehensive unit tests in `skills/apply-wave/scripts/test_model_policy.py`.
  - **Wave 2 (`epic-3-configure-models-wave-2-configure-models-skill`):** Add the new `skills/configure-models/` skill (`SKILL.md` + `agents/openai.yaml`) providing an interactive, token-efficient wizard for guided first-time setup and preset selection, band-by-band fine-tuning (`prefer`, `fallback`, `requires_confirmation`, `retry_escalation`, `exclude_patterns`), sparse project override management and clean reset, layer attribution and dry-run simulation, and multi-harness guidance (Antigravity live Gemini `Model (Effort)` enums vs. Claude Code / OpenCode / Codex abstract tiers). Cross-link `configure-models` from `skills/apply-wave/SKILL.md` onboarding and `README.md` while keeping project `openspec/model-policy.yaml` uncommitted by default, and update `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and synced multi-harness plugin manifests.
- **Deferred (with Explicit Extension Seams):**
  - Custom user-defined named preset libraries stored outside `model-policy.yaml` (the built-in preset registry in `model_policy.py` preserves a clean extension seam for future custom profiles).
  - Automatic telemetry-driven model re-ranking or quota cost calculators (the structured `show`/`resolve` JSON contracts preserve clean extension seams).
- **Dropped:**
  - Moving `model_policy.py` out of `skills/apply-wave/scripts/` (breaks existing paths/installs; sibling skill discovery matches `plan-waves` -> `apply-wave/scripts/decisions.py`).
  - Prompt-only hand editing of YAML without structured CLI write/validation support.
  - Weakening the Step 2 `verifier` flagship floor or bypassing `apply-wave` Step 4's project `openspec/model-policy.yaml` auto-commit denylist.
  - Adding third-party Python dependencies (e.g., PyYAML) or non-standard keys inside `openspec/config.yaml`.
- **Deferred Technical Decisions (delegated to specific waves):**
  - Exact preset definitions (`economy` / `balanced` / `quality`), CLI subcommand flags (`set`, `unset`, `reset`, `preset`/`init --preset`, `show --layers` / `diff`, `--dry-run`), canonical sparse-override YAML serializer formatting, and exit/JSON contracts -> **Wave 1**.
  - Exact `skills/configure-models/SKILL.md` wizard flow, interactive picker phrasing, multi-harness guidance tables, `apply-wave` onboarding cross-link wording, and `tests/token_benchmark.py` structural anchors & baseline refresh -> **Wave 2**.

### 3-Tier Wave-to-Phase Cascade Summary

1. **Tier 1 (this epic):** `epic-3-configure-models` defines cross-cutting interactive model-configuration invariants, scope partitions, and scaffolds 2 proposal-only Wave handoffs.
2. **Tier 2 (`plan-waves`):** Each Wave (`epic-3-configure-models-wave-<W>-<wave-slug>`) is investigated just-in-time against the live codebase and decomposed into atomic `epic-3-configure-models-wave-<W>-phase-<P>-<phase-slug>` proposal-only handoffs.
3. **Tier 3 (`apply-wave`):** Each Phase is planned just-in-time (`isPlanningComplete: false`), implemented, independently verified, archived, and committed.

## Capabilities

### New Capabilities

- `model-routing-configuration`: Cross-cutting contract for interactive global and per-project model-routing setup and fine-tuning via the `configure-models` skill, structured stdlib CLI mutations/presets/sparse overrides/layer attribution in `skills/apply-wave/scripts/model_policy.py`, multi-harness guidance, non-intrusive `apply-wave` integration, git discipline for `openspec/model-policy.yaml`, and the `epic-3-configure-models` 3-tier wave-to-phase cascade convention.

### Modified Capabilities

<!-- Downstream Wave 1 will introduce deltas on `model-policy-cli`; Wave 2 will introduce deltas on `wave-execution-autonomy` and `token-footprint-benchmarking` once Wave 1 settles the CLI contract. -->

## Impact

- **Planning artifacts (Tier 1):** `openspec/changes/epic-3-configure-models/` and 2 proposal-only wave handoffs (`openspec/changes/epic-3-configure-models-wave-1-policy-cli-mutations/` and `openspec/changes/epic-3-configure-models-wave-2-configure-models-skill/`).
- **Downstream implementation targets (Waves 1–2):** `skills/apply-wave/scripts/model_policy.py`, `skills/apply-wave/scripts/test_model_policy.py`, `skills/configure-models/SKILL.md`, `skills/configure-models/agents/openai.yaml`, `skills/apply-wave/SKILL.md`, `README.md`, `openspec/specs/{model-policy-cli,wave-execution-autonomy,token-footprint-benchmarking}/spec.md`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and synced multi-harness plugin manifests.
