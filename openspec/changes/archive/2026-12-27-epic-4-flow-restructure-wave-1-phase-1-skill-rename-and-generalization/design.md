# Design: Phase 1 — Skill Rename (`apply-wave` -> `apply-flow`) & Generalization

## Context

See `proposal.md` — Why, and parent Wave 1 `openspec/changes/epic-4-flow-restructure-wave-1-apply-flow/design.md` (decisions D1–D4).

This phase executes the skill directory relocation, generalized standalone + wave-phase workflow authoring, sibling skill updates, README/manifest updates, and release tooling/CI test updates. Benchmark migration, baseline refresh, zero-stale-reference regression tests, and multi-harness manifest syncing execute immediately afterward in Phase 2 (`epic-4-flow-restructure-wave-1-phase-2-benchmarks-manifests-and-specs`).

## Goals / Non-Goals

**Goals:**
- Move `skills/apply-wave/` cleanly to `skills/apply-flow/` (zero deprecated alias) and update bundled test docstrings.
- Generalize `skills/apply-flow/SKILL.md` and `skills/apply-flow/agents/openai.yaml` to support both standalone OpenSpec changes and wave phases (`<wave-prefix>-phase-<P>-<phase-slug>`) per Wave 1 D1 and D2, preserving all Effectiveness-First structural anchors and interactive gate non-echo guardrails while staying compact.
- Update `skills/plan-waves/SKILL.md`, `skills/configure-models/SKILL.md`, `README.md`, `agent-plugin.json`, `scripts/release.py`, `.github/workflows/release.yml`, and `tests/test_release.py` to reference `apply-flow` and `skills/apply-flow/scripts/`.

**Non-Goals:**
- Migrating `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, or running `scripts/sync_plugin.py` across generated plugin manifests (handled in Phase 2).
- Modifying `CHANGELOG.md`, `docs/benchmarks/token-audit.md`, `openspec/changes/archive/`, or `openspec/decisions/`.

## Decisions

### D1. Preserve All Existing Structural Anchors While Generalizing `skills/apply-flow/SKILL.md`
- **Choice:** Keep `skills/apply-flow/SKILL.md` single-file and compact, adding concise conditional clauses for standalone changes vs. wave phases in Overview, Step 0, Step 3, and Step 4 while keeping every Effectiveness-First anchor verbatim (Explore-First Gate, Model Tier Policy, Pre-Step 1 Execution Plan HARD STOP, First-run onboarding gate, Step 1/2 path-referenced handoff + 5-field return + Plain `Key:` / `[GAP-k]` / full-suite non-delta-only re-verification, Step 3 archive + `decisions.py sync`, Step 4 Commit Plan denylist + non-echo + conditional chaining, broken CLI hard stops, Interactive Gate Prompting).
- **Rationale:** Ensures Phase 2's benchmark migration and baseline refresh see zero weakened safety anchors and minimal Surface 1 token delta.
- **Alternatives Considered:**
  - *Rewrite `SKILL.md` prose from scratch:* Unnecessary churn and high risk of accidentally dropping regex-checked safety anchors.

### D2. Update `.github/workflows/release.yml` Alongside `scripts/release.py` and `tests/test_release.py`
- **Choice:** Update `.github/workflows/release.yml` line 48 (`skills/apply-wave/scripts` -> `skills/apply-flow/scripts`) in Phase 1 alongside `scripts/release.py:438` and `tests/test_release.py:370`.
- **Rationale:** `tests/test_release.py` asserts that `.github/workflows/release.yml` invokes `skills/apply-flow/scripts`, so updating both keeps `python3 -m unittest tests/test_release.py -v` green in Phase 1. Note that modifying `.github/workflows/release.yml` (and renaming/moving files outside OpenSpec archive moves) triggers Step 4's non-simple Commit Plan approval gate, which is expected and desired.
- **Alternatives Considered:**
  - *Defer `.github/workflows/release.yml` to Phase 2:* Would break `tests/test_release.py` verification in Phase 1.

### D3. Keep `agent-plugin.json` Description Aligned with Universal Apply Flow
- **Choice:** Update `agent-plugin.json` `description` from `"Autonomous OpenSpec epic/wave planning, decision-tracked phase execution, and configurable model routing skills."` to `"Autonomous OpenSpec epic/wave planning, decision-tracked change and phase execution, and configurable model routing skills."` without altering `version`, `targets`, or `capabilities`.
- **Rationale:** Reflects generalized standalone + wave-phase execution accurately; Phase 2 will sync it cleanly across all four harness manifests via `scripts/sync_plugin.py --root .`.

## Risks / Trade-offs

- **Manifest drift between Phase 1 and Phase 2** -> Mitigation: Phase 1 verifies `skills/apply-flow/scripts` unit tests and `tests/test_release.py` directly (note `test_release.py` runs against temporary fixtures, not repo manifests); Phase 2 immediately runs `sync_plugin.py`, `validate_plugin.py --strict`, `package_codex.py --check`, and `token_benchmark.py --check`.
- **Step 0 standalone branching wording ambiguity** -> Mitigation: State explicitly in Step 0 that wave phases (`<wave-prefix>-phase-<P>-<phase-slug>`) resolve the parent wave and allow settled-parent auto-proceed when `isPlanningComplete: false`, whereas standalone changes skip parent-wave lookup, auto-proceed ONLY when `isPlanningComplete: true`, and ALWAYS HARD STOP into interactive `openspec-explore` when `isPlanningComplete: false`.
