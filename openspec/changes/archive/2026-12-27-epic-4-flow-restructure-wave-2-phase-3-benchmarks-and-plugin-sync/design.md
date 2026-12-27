# Design: Wave 2 Phase 3 — 4-Skill Benchmarks & Multi-Harness Manifest Sync

## Context

See `proposal.md` — Why, and parent Wave 2 `openspec/changes/epic-4-flow-restructure-wave-2-plan-roadmap/design.md` (decision D5).

Phase 1 delivered `skills/plan-roadmap/scripts/roadmap.py` + `test_roadmap.py`, and Phase 2 delivered `skills/plan-roadmap/SKILL.md`, `agents/openai.yaml`, optional `plan-waves` roadmap hooks, and release/CI wiring. Phase 3 completes Wave 2 by adding 5 Effectiveness-First anchors and strip tests for `skills/plan-roadmap/SKILL.md` in `tests/token_benchmark.py` and `tests/test_token_benchmark.py`, refreshing `docs/benchmarks/token-baseline.json` for the 4-skill layout, and syncing/validating all four multi-harness plugin manifests.

## Goals / Non-Goals

**Goals:**
- Add `_PLAN_ROADMAP_ANCHORS` (5 anchors: Explore-First Gate + non-echo, `roadmap.py` CLI + broken-CLI hard stop, Parking Lot & `--force --reason` active-item guard, `decisions.py --general` tracking, and mandatory Commit Plan approval + non-echo) to `tests/token_benchmark.py` and register `"plan-roadmap"` in the anchor map.
- Add strip-test cases and 4-skill Surface 1 checks in `tests/test_token_benchmark.py` confirming stripping any `plan-roadmap` anchor fails `--check`.
- Refresh `docs/benchmarks/token-baseline.json` and sync/validate all 4 target manifests (`sync_plugin.py --root .`, `validate_plugin.py --strict`, `package_codex.py --check`) plus all three unit test suites.

**Non-Goals:**
- Modifying `skills/plan-roadmap/SKILL.md` or `skills/plan-waves/SKILL.md` unless an anchor check exposes an unintended typo.
- Modifying `CHANGELOG.md`, `docs/benchmarks/token-audit.md`, or historical archived changes.

## Decisions

### D1. Mirror `configure-models` 5-Anchor Pattern for `plan-roadmap`
- **Choice:** Register 5 dedicated anchors under `"plan-roadmap"` in `tests/token_benchmark.py` (`explore_first_gate_and_no_reprint`, `roadmap_cli_and_hard_stop`, `parking_lot_active_force_guard`, `general_decision_tracking`, `commit_plan_approval_and_no_reprint`) and add corresponding strip-test cases in `tests/test_token_benchmark.py` while keeping all existing `apply-flow`, `plan-waves`, and `configure-models` anchors and 5/5 Surface 4 gates intact.
- **Rationale:** Matches the proven `configure-models` benchmark extension pattern from Epic 3 Wave 2 Phase 2 cleanly and deterministically.

## Risks / Trade-offs

- **Synced manifests touch `package.json` and `.claude-plugin/`/`.codex-plugin/`/`.antigravity-plugin/`/`.opencode/`** -> Mitigation: Expected output of `scripts/sync_plugin.py --root .`; Step 4 enforces mandatory Commit Plan approval before any git commit.
