# Proposal

## Why

`openspec-flow` currently models work starting at Tier 1 (`plan-waves` Epics) and couples execution to wave-specific naming (`apply-wave`), even though `apply-wave` is already used successfully to execute standalone OpenSpec changes. Users lack a deterministic Tier 0 roadmap layer for organizing product milestones, backlog epics, and Parking Lot reprioritization above `plan-waves`, and they lack a built-in workflow mechanism to keep human-facing User's Manual documentation synchronized alongside normative developer specs (`openspec/specs/`). Restructuring the skill suite around a generalized `apply-flow`, adding `plan-roadmap` backed by a strict verification CLI, and introducing layered `flow-config.yaml` User's Manual capture completes the end-to-end product delivery loop across all supported harnesses.

## What Changes

Organize this multi-component restructure as a 3-tier, just-in-time OpenSpec cascade (`epic-4-flow-restructure` -> 3 Waves -> atomic Phases):

- **In-Scope:**
  - **Wave 1 (`epic-4-flow-restructure-wave-1-apply-flow`):** **BREAKING** cleanly rename `skills/apply-wave/` to `skills/apply-flow/` (no deprecated `apply-wave` alias) and generalize the skill to supersede `openspec-apply-change` for both wave phases (`<wave-prefix>-phase-<P>-*`) and standalone OpenSpec changes (making parent-wave resolution, prerequisite checks, ticking, archiving, and next-phase chaining conditional). Relocate bundled CLIs (`decisions.py`, `model_policy.py`) under `skills/apply-flow/scripts/`, update `plan-waves`, `configure-models`, `README.md`, synced multi-harness plugin manifests, `tests/token_benchmark.py` / `tests/test_token_benchmark.py` / `docs/benchmarks/token-baseline.json`, and existing OpenSpec specs.
  - **Wave 2 (`epic-4-flow-restructure-wave-2-plan-roadmap`):** Introduce the Tier 0 `skills/plan-roadmap/` skill (`SKILL.md` + `agents/openai.yaml`) and zero-dependency Python 3 CLI (`skills/plan-roadmap/scripts/roadmap.py` + unit tests) managing canonical `openspec/roadmap/roadmap.yaml` and deterministically rendered `openspec/roadmap/ROADMAP.md`. Enforce `M-*` Milestone states (`planned`, `active`, `done`, `parked`, including unparking into `planned` or `active`) and `RE-*` Roadmap Epic states (`untouched`, `active`, `done`, `parked`, distinct from OpenSpec `epic-<E>-*` IDs), formal Parking Lot workflows (park/unpark/move/inspect/replan with reasons and provenance), strict interlink and dependency validation (`roadmap.py validate --strict` verifying links to `openspec/changes/` and `openspec/changes/archive/`, dependency cycles, and `ROADMAP.md` freshness), and `plan-waves` Tier 1/2 integration (`link` / `complete`).
  - **Wave 3 (`epic-4-flow-restructure-wave-3-user-manual-docs`):** Introduce layered `flow-config.yaml` (`built-in default: docs.capture = ask` < `~/.config/openspec-flow/flow-config.yaml` < sparse `openspec/flow-config.yaml` < explicit session override) managed by a sibling zero-dependency `skills/apply-flow/scripts/flow_config.py` CLI (following the same merge, validation, and Commit Plan denylist rules as `model-policy.yaml`). Add Step 2 (User's Manual Sync) to `apply-flow` between implementation and verification supporting `implicit` / `ask` / `off` modes, per-topic configurable `manual_dir`, `user-facing` vs. `internal-only` classification (skipping internals), and first-run greenfield/brownfield layout capture & template adoption; extend the combined Step 3 independent verifier to audit manual accuracy and sanity-check `internal-only` skips, while permitting routine `manual_dir` topic updates in Step 5 simple auto-commits.
- **Deferred (with Explicit Extension Seams):**
  - Merging `model-policy.yaml` and `flow-config.yaml` into a single unified configuration file (namespaced top-level sections inside `flow-config.yaml`, starting with `docs:`, preserve a clean forward migration seam).
  - Separate dedicated documentation verifier subagent (Step 3 starts as a single combined independent verifier with an explicit `Manual:` audit contract; a separate doc verifier can be added later if needed).
  - Native harness event hooks (`PostToolUse` / `Stop` shell guards) outside the portable `apply-flow` workflow step.
- **Dropped:**
  - Keeping a deprecated `apply-wave` shim or alias skill (doubles skill-discovery token footprint and creates trigger ambiguity).
  - Naming the generalized apply skill plain `apply` (too generic across flat-namespace harnesses).
  - Sharing `E-*` IDs between unpromoted roadmap backlog items and OpenSpec `epic-<E>-*` changes (causes numbering collisions on reordering/parking).
  - Storing `docs.capture` solely inside `roadmap.yaml` (breaks standalone projects without a roadmap).
  - Adding third-party Python dependencies (e.g., PyYAML) or non-standard keys inside `openspec/config.yaml`.
- **Deferred Technical Decisions (delegated to specific waves):**
  - Exact `apply-flow` standalone Step 0/3/4 branching text, frontmatter trigger wording, spec updates, and benchmark anchor/baseline migration -> **Wave 1**.
  - Exact `roadmap.yaml` schema, `roadmap.py` subcommand/flag/JSON contract, `ROADMAP.md` rendering format, `plan-roadmap` Explore-First & replanning workflow, and `plan-waves` link/complete hooks -> **Wave 2**.
  - Exact `flow-config.yaml` schema, `flow_config.py` CLI surface, doc-writer subagent prompt/band contract, greenfield/brownfield adoption wizard & template format, and Step 3 `Manual:` verifier check contract -> **Wave 3**.

### 3-Tier Wave-to-Phase Cascade Summary

1. **Tier 1 (this epic):** `epic-4-flow-restructure` defines cross-cutting lifecycle, naming, config-layering, and documentation-capture invariants, partitions scope, and scaffolds 3 proposal-only Wave handoffs.
2. **Tier 2 (`plan-waves`):** Each Wave (`epic-4-flow-restructure-wave-<W>-<wave-slug>`) is investigated just-in-time against the live codebase and decomposed into atomic `epic-4-flow-restructure-wave-<W>-phase-<P>-<phase-slug>` proposal-only handoffs.
3. **Tier 3 (`apply-flow` / `apply-wave` during Wave 1):** Each Phase is planned just-in-time (`isPlanningComplete: false`), implemented, independently verified, archived, and committed.

## Capabilities

### New Capabilities

- `flow-lifecycle-architecture`: Cross-cutting architectural contract for the 4-tier OpenSpec Flow skill suite (`plan-roadmap`, `plan-waves`, `apply-flow`, `configure-models`), clean `apply-wave` -> `apply-flow` generalization, `RE-*` roadmap epic / `M-*` milestone + Parking Lot lifecycle, layered `flow-config.yaml` precedence, and the Step 2/3/5 User's Manual workflow integration.

### Modified Capabilities

<!-- Downstream Waves 1-3 will introduce concrete delta specs on existing capabilities (`wave-execution-autonomy`, `wave-naming-convention`, `model-routing-configuration`, `model-policy-cli`, `token-footprint-benchmarking`) plus new capability specs for roadmap planning and flow-config/user-manual capture once each wave settles its detailed contracts. -->

## Impact

- **Planning artifacts (Tier 1):** `openspec/changes/epic-4-flow-restructure/` and 3 proposal-only wave handoffs (`epic-4-flow-restructure-wave-1-apply-flow`, `epic-4-flow-restructure-wave-2-plan-roadmap`, `epic-4-flow-restructure-wave-3-user-manual-docs`).
- **Downstream implementation targets (Waves 1-3):** `skills/apply-flow/` (renamed from `skills/apply-wave/`), `skills/plan-roadmap/`, `skills/plan-waves/`, `skills/configure-models/`, `skills/apply-flow/scripts/{decisions.py,model_policy.py,flow_config.py}`, `skills/plan-roadmap/scripts/roadmap.py`, `README.md`, `openspec/specs/`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and synced multi-harness plugin manifests (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`).
