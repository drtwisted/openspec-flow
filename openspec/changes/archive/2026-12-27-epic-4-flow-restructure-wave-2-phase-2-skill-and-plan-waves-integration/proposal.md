# Proposal

## Why

Once `skills/plan-roadmap/scripts/roadmap.py` and its test suite are verified, `openspec-flow` needs the portable Tier 0 `plan-roadmap` skill (`SKILL.md` and `agents/openai.yaml`), optional silent-no-op roadmap link/complete hooks inside `plan-waves`, and updated repository documentation and release/CI verification so `skills/plan-roadmap/scripts` tests execute automatically in releases and CI.

## What Changes

- Author compact, single-file `skills/plan-roadmap/SKILL.md` and `skills/plan-roadmap/agents/openai.yaml` covering:
  - Tier 0 workflow: Explore-First Gate (native interactive prompting + plain-text fallback + non-echo), `decisions.py --general` strategic decision tracking, `roadmap.py` CLI CRUD/Parking Lot/conversational replanning workflows (enforcing `--force --reason` on active items), strict validation, edits restricted to `openspec/`, mandatory Commit Plan approval gate (with non-echo), and broken-CLI hard stops.
- Update `skills/plan-waves/SKILL.md` to optionally synchronize with `skills/plan-roadmap/scripts/roadmap.py` (Tier 1 links promoted `RE-*` via `roadmap.py epic link`, Tier 2 epic archival runs `roadmap.py epic complete --change <epic>` + `roadmap.py validate --strict`, and silently no-ops when `openspec/roadmap/roadmap.yaml` is absent).
- Update `README.md`, `agent-plugin.json`, `scripts/release.py`, `.github/workflows/release.yml`, and `tests/test_release.py` to include `plan-roadmap` and run `skills/plan-roadmap/scripts` unit tests alongside `skills/apply-flow/scripts` and `tests/`.
- Verify `skills/plan-roadmap/scripts`, `skills/apply-flow/scripts`, and `tests/test_release.py` unit test suites exit 0 cleanly.

## Capabilities

### New Capabilities

<!-- Extends roadmap-planning-and-cli with Tier 0 skill workflow -->

### Modified Capabilities

- `roadmap-planning-and-cli`: Deliver `skills/plan-roadmap/SKILL.md` and `skills/plan-roadmap/agents/openai.yaml` Tier 0 workflow and decision discipline.
- `wave-execution-autonomy`: Add optional silent-no-op `roadmap.py` link/complete hooks and `plan-roadmap` sibling synchronization to `plan-waves`.

## Impact

- **Parent Wave:** `openspec/changes/epic-4-flow-restructure-wave-2-plan-roadmap/`
- **Depends on:** `epic-4-flow-restructure-wave-2-phase-1-roadmap-cli-and-tests`
- **Consumed by:** `epic-4-flow-restructure-wave-2-phase-3-benchmarks-and-plugin-sync`
- **Concrete targets:** `skills/plan-roadmap/SKILL.md`, `skills/plan-roadmap/agents/openai.yaml`, `skills/plan-waves/SKILL.md`, `README.md`, `agent-plugin.json`, `scripts/release.py`, `.github/workflows/release.yml`, `tests/test_release.py`.
