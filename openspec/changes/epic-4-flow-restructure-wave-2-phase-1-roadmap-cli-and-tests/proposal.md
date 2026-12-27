# Proposal

## Why

The Tier 0 `plan-roadmap` skill and optional `plan-waves` integration both depend on a deterministic, zero-dependency Python 3 CLI (`skills/plan-roadmap/scripts/roadmap.py`) to manage canonical `openspec/roadmap/roadmap.yaml` (with flat `milestones`, `epics`, and append-only `parking_log`) and auto-rendered `openspec/roadmap/ROADMAP.md` with strict interlink, cycle, and freshness validation. Building and thoroughly unit-testing `roadmap.py` first establishes a rock-solid foundation before skill authoring and manifest/benchmark sync.

## What Changes

- Implement zero-dependency Python 3 CLI `skills/plan-roadmap/scripts/roadmap.py` per parent Wave 2 design decisions D1–D4:
  - Minimal stdlib YAML parser/serializer with `file:line` diagnostics and atomic writes for `openspec/roadmap/roadmap.yaml` (`version: 1`, `project`, `vision`, `non_goals`, `updated_at`, flat `milestones`, flat `epics`, and append-only `parking_log`).
  - Deterministic `openspec/roadmap/ROADMAP.md` renderer (Vision & Non-Goals, Milestone Summary table, per-Milestone `RE-*` tables, `## Parking Lot` provenance table, and `## Parking Log` history table).
  - Global flags `--openspec-dir` and `--json` with subcommands `init`, `show`, `parking-lot [--history]`, `render`, `validate [--strict]`, `milestone add|update|status|park|unpark`, and `epic add|update|move|park|unpark|link|complete`.
  - Guard parking `active` milestones/epics (or milestones with `active` child epics) behind `--force --reason`, cascade non-done child epics when parking a milestone, emit warnings (non-strict) / errors (`--strict`) on `depends_on -> parked`, validate acyclic dependency graphs, check live OpenSpec `openspec/changes/` and `openspec/changes/archive/` interlinks, and verify byte-exact `ROADMAP.md` freshness.
- Implement comprehensive stdlib unit and CLI subprocess tests in `skills/plan-roadmap/scripts/test_roadmap.py`.
- Verify `python3 -m unittest discover -s skills/plan-roadmap/scripts -p 'test_*.py' -v` exits 0 cleanly.

## Capabilities

### New Capabilities

- `roadmap-planning-and-cli`: Canonical `roadmap.yaml` + `parking_log` schema, `M-*`/`RE-*` state machines, `--force --reason` active-item parking guard, namespaced `roadmap.py` CLI, deterministic `ROADMAP.md` rendering, and strict dependency/interlink/freshness validation.

### Modified Capabilities

<!-- None -->

## Impact

- **Parent Wave:** `openspec/changes/epic-4-flow-restructure-wave-2-plan-roadmap/`
- **Depends on:** None
- **Consumed by:** `epic-4-flow-restructure-wave-2-phase-2-skill-and-plan-waves-integration`, `epic-4-flow-restructure-wave-2-phase-3-benchmarks-and-plugin-sync`
- **Concrete targets:** `skills/plan-roadmap/scripts/roadmap.py`, `skills/plan-roadmap/scripts/test_roadmap.py`.
