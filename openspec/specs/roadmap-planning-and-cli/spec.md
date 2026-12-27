# roadmap-planning-and-cli Specification

## Purpose

Defines Tier 0 product roadmap planning and conversational replanning via `skills/plan-roadmap/`, canonical `openspec/roadmap/roadmap.yaml` + deterministically auto-rendered `openspec/roadmap/ROADMAP.md` storage, `M-*` / `RE-*` state machines, formal Parking Lot provenance and append-only `parking_log`, and the zero-dependency Python 3 `skills/plan-roadmap/scripts/roadmap.py` CLI.

## Requirements

### Requirement: Canonical Flat Roadmap Schema with Append-Only Parking Log
`skills/plan-roadmap/scripts/roadmap.py` SHALL persist roadmaps in `openspec/roadmap/roadmap.yaml` (`version: 1`) using flat top-level `milestones:` and `epics:` lists with a `milestone` foreign key, inline Parking Lot provenance fields (`from_milestone`, `parked_reason`, `parked_at`), and an append-only `parking_log:` list capturing every `park` and `unpark` transition using Python 3 standard library modules only.

#### Scenario: Initializing and mutating a roadmap preserves schema fidelity and parking history
- **WHEN** `roadmap.py init` initializes `openspec/roadmap/roadmap.yaml` and subsequent commands add milestones (`M-001`), add epics (`RE-001`), park an item, and later unpark it
- **THEN** `roadmap.yaml` round-trips cleanly without third-party dependencies, updates inline status/provenance fields atomically, and appends both the `park` and `unpark` events (`id`, `action`, `at`, `reason`, `from_milestone`, `to_milestone`, `to_status`) to `parking_log`

### Requirement: Deterministic Milestone and RE-Epic State Machines
`roadmap.py` SHALL enforce deterministic state transitions for milestones (`planned`, `active`, `done`, `parked`) and `RE-*` roadmap epics (`untouched`, `active`, `done`, `parked`), keeping `RE-*` IDs distinct from OpenSpec `epic-<E>-<short-name>` changes via an explicit `change` field and supporting unparking milestones into `planned` (default) or `active` states.

#### Scenario: Unparking a milestone or RE-epic restores active or planned tracking cleanly
- **WHEN** a user runs `roadmap.py milestone unpark M-002 --status active --reason "reprioritized"` or `roadmap.py epic unpark RE-003 --milestone M-001 --reason "back in scope"`
- **THEN** `roadmap.py` transitions the target item out of `parked`, clears active parking provenance on the item while recording an `unpark` entry in `parking_log`, and regenerates `openspec/roadmap/ROADMAP.md`

#### Scenario: Linking and completing an RE-epic tracks OpenSpec change association
- **WHEN** `roadmap.py epic link RE-001 --change epic-4-flow-restructure` runs followed later by `roadmap.py epic complete --change epic-4-flow-restructure`
- **THEN** `link` sets `RE-001` to `active` with `change: epic-4-flow-restructure` (activating a `planned` parent milestone if needed) and `complete` transitions `RE-001` to `done` while preserving the `change` link

### Requirement: Active-Item Parking Guard and Dependency Validation Rules
`roadmap.py` SHALL refuse to park an `active` milestone, a milestone containing `active` `RE-*` epics, or an `active` `RE-*` epic unless both `--force` and `--reason "<why>"` are supplied, and `roadmap.py validate` SHALL report `depends_on` references targeting a `parked` item as a warning in normal mode and an error in `--strict` mode.

#### Scenario: Parking an active epic without force fails without mutating disk
- **WHEN** `roadmap.py epic park RE-001 --reason "deferring"` runs while `RE-001` has `status: active`
- **THEN** `roadmap.py` exits non-zero with a clear diagnostic requiring `--force --reason` and leaves `roadmap.yaml` and `ROADMAP.md` untouched

#### Scenario: Forced park succeeds with reason and strict validate catches parked dependency
- **WHEN** `roadmap.py epic park RE-001 --force --reason "paused for urgent work"` runs while `RE-002` (`status: untouched`) lists `RE-001` in `depends_on`
- **THEN** the forced park succeeds and appends to `parking_log`, `roadmap.py validate` emits a warning about the parked dependency, and `roadmap.py validate --strict` exits non-zero citing `RE-002 -> RE-001`

### Requirement: Namespaced Zero-Dependency Roadmap CLI and Strict Validation
`skills/plan-roadmap/scripts/roadmap.py` SHALL expose global `--openspec-dir` and `--json` flags with `init`, `show`, `parking-lot [--history]`, `render`, `validate [--strict]`, `milestone` (`add|update|status|park|unpark`), and `epic` (`add|update|move|park|unpark|link|complete`) subcommands. `validate --strict` SHALL check unique IDs, state consistency, acyclic `depends_on` graphs, live `openspec/changes/` interlinks, and `ROADMAP.md` freshness.

#### Scenario: Strict validation catches cycle, broken OpenSpec link, or stale ROADMAP.md
- **WHEN** `roadmap.py validate --strict` runs against a roadmap with a dependency cycle, an `active` `RE-*` pointing to a missing OpenSpec change, or a manually drifted `ROADMAP.md`
- **THEN** `roadmap.py` exits non-zero with actionable diagnostics naming each failing invariant and leaves files unmodified

#### Scenario: Parking-lot command displays currently parked items and optional history
- **WHEN** `roadmap.py parking-lot --history --json` runs
- **THEN** it exits 0 and returns both currently parked milestones/epics with provenance (`from_milestone`, `parked_reason`, `parked_at`) and the append-only `parking_log` history

### Requirement: Deterministic ROADMAP.md Rendering
`roadmap.py` SHALL deterministically auto-render `openspec/roadmap/ROADMAP.md` on every mutating command and via `roadmap.py render`, presenting Vision & Non-Goals, a Milestone Summary table, per-Milestone `RE-*` epic tables (ID, title, status badge, linked `epic-<E>-*` slug, `depends_on`), a dedicated `## Parking Lot` provenance table (`From`, `Parked At`, `Reason`), and a `## Parking Log` history table.

#### Scenario: Repeated render produces byte-identical ROADMAP.md
- **WHEN** `roadmap.py render` runs twice against an unchanged `openspec/roadmap/roadmap.yaml`
- **THEN** `openspec/roadmap/ROADMAP.md` is byte-identical across runs and passes `roadmap.py validate --strict` freshness verification

### Requirement: Tier 0 Plan-Roadmap Skill Workflow and Decision Discipline
The plugin SHALL ship `skills/plan-roadmap/SKILL.md` and `skills/plan-roadmap/agents/openai.yaml` as the portable Tier 0 roadmap planning and conversational replanning skill operating behind the Explore-First Gate, native interactive prompting with plain-text fallback, non-echo guardrails, `decisions.py --general` strategic decision tracking, `roadmap.py` CLI execution, mandatory Commit Plan approval, and broken-CLI hard stops.

#### Scenario: User plans or replans a roadmap through plan-roadmap
- **WHEN** a user invokes `plan-roadmap` to initialize a roadmap, inspect the Parking Lot, or reprioritize milestones and `RE-*` epics
- **THEN** the skill runs the Explore-First Gate, records strategic decisions via `decisions.py --general`, mutates and strictly validates `openspec/roadmap/` via `roadmap.py`, edits only under `openspec/`, and stops for explicit Commit Plan approval before any `git commit`
