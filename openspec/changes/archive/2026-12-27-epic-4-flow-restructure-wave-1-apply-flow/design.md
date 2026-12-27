# Design: Wave 1 — Clean Rename & Generalization of `apply-wave` to `apply-flow`

## Context

See `proposal.md` — Why, and parent epic `openspec/changes/epic-4-flow-restructure/design.md`.

A codebase audit identified all active `apply-wave` references across skills, tooling, tests, docs, and specs:
- **Skill & bundled scripts:** `skills/apply-wave/{SKILL.md,agents/openai.yaml,scripts/{decisions.py,model_policy.py,test_decisions.py,test_model_policy.py}}`
- **Sibling skills & docs:** `skills/plan-waves/SKILL.md` (11 refs), `skills/configure-models/SKILL.md` (3 refs), `README.md` (6 refs), `agent-plugin.json`
- **Release & benchmark tooling:** `scripts/release.py:438` (`_run_unittest_suite(root, "skills/apply-wave/scripts")`), `tests/test_release.py` (4 refs), `tests/token_benchmark.py` (14 refs), `tests/test_token_benchmark.py` (37 refs), `docs/benchmarks/token-baseline.json`
- **Active OpenSpec specs (7):** `wave-execution-autonomy`, `wave-naming-convention`, `model-routing-configuration`, `token-footprint-benchmarking`, `model-policy-cli`, `subagent-model-routing`, `workflow-token-efficiency`

## Goals / Non-Goals

**Goals:**
- Cleanly move `skills/apply-wave/` to `skills/apply-flow/` with zero deprecated alias.
- Generalize `skills/apply-flow/SKILL.md` to execute both standalone OpenSpec changes and wave phases (`<wave-prefix>-phase-<P>-*`) while preserving every safety gate, token-efficiency anchor, and non-echo invariant.
- Migrate all active sibling skills, release/test scripts, manifests, README, benchmark anchors/baseline, and all 7 active specs to `apply-flow`, guarded by a zero-stale-reference regression test.

**Non-Goals:**
- Introducing `plan-roadmap` or `roadmap.py` (deferred to Wave 2).
- Introducing `flow-config.yaml`, `flow_config.py`, or User's Manual Step 2 capture (deferred to Wave 3).
- Modifying historical records under `openspec/changes/archive/` or `openspec/decisions/`.

## Decisions

### D1. Standalone Step 0 Explore Gate Requires `isPlanningComplete: true` to Auto-Proceed
- **Choice:** In `skills/apply-flow/SKILL.md` Step 0, detect whether `<change>` matches `<wave-prefix>-phase-<P>-<phase-slug>`.
  - **Wave phase:** Preserve existing parent-wave resolution, prerequisite check, and settled-parent auto-proceed when `isPlanningComplete: false`.
  - **Standalone change (no parent wave):** Skip parent-wave resolution; if `isPlanningComplete: true`, promote any session decisions, validate strictly, and proceed to Pre-Step 1; if `isPlanningComplete: false`, always **HARD STOP -> interactive `openspec-explore`** before authoring `specs/`, `design.md`, and `tasks.md`.
- **Rationale:** Wave phases qualify for unattended planning only because their parent wave already passed an Explore-First Gate. Standalone changes have no parent wave settling contracts, so requiring interactive explore when `isPlanningComplete: false` upholds the Explore-First invariant cleanly.
- **Alternatives Considered:**
  - *Allow standalone `isPlanningComplete: false` auto-proceed when `proposal.md` lists 0 open questions:* Weakens the Explore-First Gate without upstream contracts.

### D2. Narrow Frontmatter Discovery Trigger for `apply-flow`
- **Choice:** Scope `skills/apply-flow/SKILL.md` frontmatter `description` narrowly to explicit invocations of `apply-flow` or `openspec apply` (for any standalone OpenSpec change or wave phase `epic-<E>-...-wave-<W>-phase-<P>-*` / legacy `wave-<W>-phase-<P>-*`), plus anti-drift triggers against skipping independent verification or auto-committing non-simple changes—avoiding broad ambient auto-triggering.
- **Rationale:** Prevents accidental skill hijacking during open-ended discussions or exploration while reliably serving as the explicit `openspec apply` / `apply-flow` execution workflow across all harnesses.
- **Alternatives Considered:**
  - *Broad ambient trigger on any implementation mention:* Risks triggering `apply-flow` when users are only exploring or asking questions.

### D3. Complete 7-Spec Migration and Zero-Stale-Reference Regression Test
- **Choice:** Update all 7 active specs in `openspec/specs/` referencing `apply-wave` (`wave-execution-autonomy`, `wave-naming-convention`, `model-routing-configuration`, `token-footprint-benchmarking`, `model-policy-cli`, `subagent-model-routing`, `workflow-token-efficiency`), update `scripts/release.py` and `tests/test_release.py`, and add a regression test in `tests/test_token_benchmark.py` asserting zero stale `apply-wave` references across active `skills/`, `scripts/`, `README.md`, `agent-plugin.json`, and synced manifests (excluding `openspec/changes/archive/` and `openspec/decisions/`).
- **Rationale:** Eliminates split-brain path references across specs, release automation, and manifests in one clean wave and prevents accidental regressions in Waves 2-3.
- **Alternatives Considered:**
  - *Update only 4 core behavioral specs and omit a stale-ref test:* Leaves stale `skills/apply-wave/scripts/` paths in `model-policy-cli`, `subagent-model-routing`, and `workflow-token-efficiency`.

### D4. Atomic Phase Decomposition (`epic-4-flow-restructure-wave-1`)
- **Choice:** Split Wave 1 into two sequential, independently verifiable Tier 3 phases carrying the `epic-4-flow-restructure-wave-1` prefix verbatim:
  1. `epic-4-flow-restructure-wave-1-phase-1-skill-rename-and-generalization`: Rename `skills/apply-wave/` -> `skills/apply-flow/`, generalize `SKILL.md` & `agents/openai.yaml` (standalone + wave-phase Step 0/3/4, narrow trigger), update `skills/plan-waves/SKILL.md`, `skills/configure-models/SKILL.md`, `README.md`, `agent-plugin.json`, `scripts/release.py`, and `tests/test_release.py`.
  2. `epic-4-flow-restructure-wave-1-phase-2-benchmarks-manifests-and-specs`: Migrate `tests/token_benchmark.py` and `tests/test_token_benchmark.py` (adding the zero-stale-`apply-wave` regression test), refresh `docs/benchmarks/token-baseline.json`, sync & strictly validate all multi-harness manifests (`sync_plugin.py`, `validate_plugin.py --strict`, `package_codex.py --check`), and verify all 7 specs + full test suites.
- **Rationale:** Separates core skill/script relocation and workflow generalization from benchmark/manifest synchronization and stale-reference verification so each phase stays small and independently testable.

## Risks / Trade-offs

- **Surface 1 token delta from generalized standalone branching** -> Mitigation: Keep conditional parent-wave notes inline and concise (single-line clauses in Steps 0, 3, and 4) so `skills/apply-flow/SKILL.md` stays within compact Surface 1 budgets before Phase 2 refreshes `docs/benchmarks/token-baseline.json`.
- **In-flight transition during Phase 1 before Phase 2 runs** -> Mitigation: Phase 1 verifies `skills/apply-flow/scripts` unit tests and `tests/test_release.py` directly; Phase 2 immediately updates `tests/token_benchmark.py` and plugin manifests so full repo CI checks return green cleanly at Wave 1 completion.
