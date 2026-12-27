# Proposal

## Why

`openspec-flow` currently starts planning at Tier 1 (`plan-waves` Epics), leaving no structured, deterministic Tier 0 layer to capture product vision, multi-milestone roadmaps, backlog epics, or Parking Lot reprioritization before committing to formal OpenSpec changes. Adding a dedicated `plan-roadmap` skill backed by a zero-dependency Python 3 verification and CRUD utility (`roadmap.py`) enables deterministic roadmap formatting, formal Parking Lot park/unpark/move/replan workflows, strict OpenSpec change interlink validation, and seamless promotion of roadmap epics (`RE-*`) into `plan-waves` Tier 1 epics (`epic-<E>-<short-name>`).

## What Changes

- Introduce `skills/plan-roadmap/` (`SKILL.md` + `agents/openai.yaml`) as the Tier 0 roadmap planning and replanning skill operating behind the Explore-First Gate and `decisions.py`.
- Implement zero-dependency Python 3 CLI `skills/plan-roadmap/scripts/roadmap.py` (with comprehensive unit tests in `skills/plan-roadmap/scripts/test_roadmap.py`) managing:
  - Canonical `openspec/roadmap/roadmap.yaml` + deterministically auto-rendered `openspec/roadmap/ROADMAP.md`.
  - Milestone IDs (`M-001`, ...) with state machine (`planned`, `active`, `done`, `parked`; unparking supports returning into `planned` or `active`) and Roadmap Epic IDs (`RE-001`, ...) with state machine (`untouched`, `active`, `done`, `parked`) kept distinct from OpenSpec `epic-<E>-<short-name>` IDs via an explicit `change` link field.
  - Formal Parking Lot commands to inspect parked items, park/unpark milestones and `RE-*` epics with provenance (`reason`, `from_milestone`, `parked_at`), move `RE-*` epics across milestones, and support conversational replanning against changing circumstances.
  - Strict validation (`roadmap.py validate --strict`) checking unique IDs, milestone-vs-epic status consistency, acyclic dependency graphs (`depends_on`), live interlinks against `openspec/changes/` and `openspec/changes/archive/`, and rendered `ROADMAP.md` freshness.
- Integrate `skills/plan-waves/SKILL.md` with `roadmap.py` so Tier 1 links promoted `RE-*` items (`active` + `change: epic-<E>-<slug>`) and Tier 2 marks linked `RE-*` items `done` when an epic archives (silently no-oping when a repo has no roadmap).
- Update `README.md`, `agent-plugin.json`, synced multi-harness manifests, `tests/token_benchmark.py` anchors/baseline, and OpenSpec specs.
- **Handoff Output:** Tier 2 investigation will decompose this wave into atomic proposal-only phase handoffs named `epic-4-flow-restructure-wave-2-phase-<P>-<phase-slug>`.

## Capabilities

### New Capabilities

- `roadmap-planning-and-cli`: Tier 0 `plan-roadmap` skill workflow, canonical `openspec/roadmap/roadmap.yaml` + auto-rendered `ROADMAP.md` storage, `M-*` / `RE-*` state machines, Parking Lot lifecycle, conversational replanning, and zero-dependency `roadmap.py` CLI CRUD + strict interlink/dependency validation.

### Modified Capabilities

- `wave-execution-autonomy`: Integrate optional `plan-waves` Tier 1/2 synchronization with `roadmap.py` (`link` on epic promotion, `complete` on epic archive) and add `plan-roadmap` sibling alignment.
- `token-footprint-benchmarking`: Add Effectiveness-First structural anchors and baseline coverage for `plan-roadmap`.

## Impact

- **Parent Epic:** `openspec/changes/epic-4-flow-restructure/`
- **Depends on:** `epic-4-flow-restructure-wave-1-apply-flow` (for settled `skills/apply-flow/scripts/decisions.py` paths and updated benchmark harness)
- **Consumed by:** End users planning multi-milestone roadmaps and `plan-waves` Tier 1/2 epic promotion/archival
- **Downstream code targets (executed in Tier 3 phases):** `skills/plan-roadmap/SKILL.md`, `skills/plan-roadmap/agents/openai.yaml`, `skills/plan-roadmap/scripts/roadmap.py`, `skills/plan-roadmap/scripts/test_roadmap.py`, `skills/plan-waves/SKILL.md`, `README.md`, `agent-plugin.json`, `.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`, `openspec/specs/`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`.
- **Open Questions to Investigate (in Tier 2 `openspec-explore`):**
  1. What exact YAML schema should `openspec/roadmap/roadmap.yaml` use (version, vision/non-goals, milestone fields, `RE-*` epic fields, `depends_on`, Parking Lot provenance)?
  2. What exact `roadmap.py` subcommands, flags, and `--json` contracts should expose init, show, parking-lot inspection, milestone/epic CRUD, park/unpark/move, link/complete, render, and strict validate?
  3. How should `roadmap.py` guard parking a milestone or `RE-*` epic that is currently `active` (e.g., refuse without `--force` + reason), and should `depends_on` referencing a `parked` item be a strict validation error or warning?
  4. Should `plan-roadmap` record strategic roadmap decisions via `decisions.py --general` or a dedicated `--session roadmap-...` scope, and how should `ROADMAP.md` format milestones, `RE-*` badges, linked `epic-<E>-*` slugs, and Parking Lot tables cleanly?
