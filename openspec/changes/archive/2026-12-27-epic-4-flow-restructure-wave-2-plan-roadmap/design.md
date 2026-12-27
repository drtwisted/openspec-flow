# Design: Wave 2 — Tier 0 `plan-roadmap` Skill & `roadmap.py` CLI

## Context

See `proposal.md` — Why, and parent epic `openspec/changes/epic-4-flow-restructure/design.md` (decision D2).

Wave 1 cleanly established `skills/apply-flow/` (`decisions.py`, `model_policy.py`), migrated all 7 active specs and token benchmarks, and verified all four harness targets. Wave 2 adds Tier 0 roadmap planning (`skills/plan-roadmap/` + `skills/plan-roadmap/scripts/roadmap.py`), wires optional roadmap link/complete hooks into `skills/plan-waves/SKILL.md`, registers `skills/plan-roadmap/scripts` in release/CI test suites (`scripts/release.py`, `.github/workflows/release.yml`, `tests/test_release.py`), and updates 4-skill token benchmarks and multi-harness plugin manifests.

## Goals / Non-Goals

**Goals:**
- Deliver a pure Python 3 stdlib `skills/plan-roadmap/scripts/roadmap.py` CLI managing canonical `openspec/roadmap/roadmap.yaml` (`version: 1`) and deterministically auto-rendered `openspec/roadmap/ROADMAP.md` with full unit/CLI tests in `skills/plan-roadmap/scripts/test_roadmap.py`.
- Deliver a compact, single-file `skills/plan-roadmap/SKILL.md` + `skills/plan-roadmap/agents/openai.yaml` for Tier 0 roadmap initialization, milestone/epic planning, Parking Lot management, and conversational replanning.
- Integrate optional silent-no-op `roadmap.py` hooks into `skills/plan-waves/SKILL.md`, wire `skills/plan-roadmap/scripts` into release/CI verification, and enforce 4-skill Effectiveness-First anchors + refreshed baseline in `tests/token_benchmark.py`.

**Non-Goals:**
- Modifying `skills/apply-flow/scripts/decisions.py` schema (Tier 0 decisions reuse `--general`).
- Implementing `flow-config.yaml` or User's Manual Step 2 capture (deferred to Wave 3).
- Introducing third-party Python dependencies (such as PyYAML).

## Decisions

### D1. Flat `milestones` + `epics` YAML Schema with Append-Only `parking_log`
- **Choice:** Canonical `openspec/roadmap/roadmap.yaml` (`version: 1`) stores:
  - Top-level scalars/lists: `version: 1`, `project`, `vision`, `non_goals` (list of strings), `updated_at` (UTC ISO-8601).
  - `milestones`: list of `{id: "M-NNN", title, status: "planned|active|done|parked", summary, depends_on: ["M-..."], parked_reason: null|str, parked_at: null|str}`.
  - `epics`: list of `{id: "RE-NNN", title, milestone: "M-NNN"|null, status: "untouched|active|done|parked", summary, change: "epic-..."|null, depends_on: ["RE-..."], from_milestone: "M-NNN"|null, parked_reason: null|str, parked_at: null|str}`.
  - `parking_log`: append-only list of `{id: "M-NNN"|"RE-NNN", action: "park|unpark", at: "<iso>", reason: "<str>", from_milestone: "M-NNN"|null, to_milestone: "M-NNN"|null, to_status: "<status>"}`.
- **Rationale:** Shallow 2-level YAML keeps the stdlib YAML parser/serializer simple and deterministic, makes atomic `move`/`park`/`unpark` operations clean without shuffling nested subtrees, and preserves full Parking Lot history even after items are unparked.
- **Alternatives Considered:**
  - *Nested `epics` inside each milestone + top-level `parking_lot` list:* Requires deeper 4-level stdlib YAML parsing and complex tree relocation on move/park/unpark.
  - *Inline provenance only without `parking_log`:* Loses historical park/unpark context once an item is unparked.

### D2. Guard Active Items on `park` (`--force --reason`) and Strict-Error on `depends_on -> parked`
- **Choice:**
  - `milestone park` refuses if the milestone is `active` OR owns any `active` `RE-*` epic unless both `--force` and `--reason "<why>"` are supplied (when forced, parked milestone preserves its child epics' explicit `from_milestone` or parks non-done child epics cleanly—specifically: child non-done `RE-*` epics either remain explicitly recorded as parked with `from_milestone: <M-ID>` and `parked_reason`, ensuring milestone-vs-epic status consistency).
  - `epic park` refuses if the epic is `active` unless both `--force` and `--reason "<why>"` are supplied.
  - `validate` treats any non-parked item whose `depends_on` references a `parked` item as a warning in normal mode and an error in `--strict` mode.
  - `validate --strict` also checks: schema version/fields, unique `M-*`/`RE-*` IDs, valid state transitions/combinations (e.g., `done` milestone has no `untouched`/`active` epics; `active`/`done` `RE-*` has non-null `change`; `active` `RE-*` links to an existing active `openspec/changes/<change>/`; `done` `RE-*` links to an active or archived `openspec/changes/archive/*-<change>/`), acyclic `depends_on` graphs (both milestone and epic DAGs), and byte-exact `ROADMAP.md` freshness.
- **Rationale:** Protects in-flight OpenSpec work from accidental stranding and catches broken dependency chains under strict checks while still supporting intentional forced pauses during reprioritization.
- **Alternatives Considered:**
  - *Forbid parking `active` items completely:* Blocks pausing active initiatives when priorities shift.
  - *Warning-only on `depends_on -> parked` even under `--strict`:* Allows broken dependency chains to slip past strict validation.

### D3. Namespaced `roadmap.py` CLI and Silent No-Op `plan-waves` Integration
- **Choice:** Expose `skills/plan-roadmap/scripts/roadmap.py` with global `--openspec-dir <path>` and `--json`, and subcommands:
  - Top-level: `init --project <name> --vision <text> [--non-goal <text>...] [--force]`, `show`, `parking-lot [--history]`, `render`, `validate [--strict]`
  - `milestone`: `add --title ... [--summary ...] [--status planned|active] [--depends-on M-...]`, `update <M-ID> [--title ...] [--summary ...] [--depends-on ...]`, `status <M-ID> <planned|active|done>`, `park <M-ID> --reason ... [--force]`, `unpark <M-ID> [--status planned|active] --reason ...`
  - `epic`: `add --milestone <M-ID> --title ... [--summary ...] [--depends-on RE-...]`, `update <RE-ID> [--title ...] [--summary ...] [--depends-on ...]`, `move <RE-ID> --to <M-ID>`, `park <RE-ID> --reason ... [--force]`, `unpark <RE-ID> --milestone <M-ID> --reason ...`, `link <RE-ID> --change <epic-slug>`, `complete (<RE-ID> | --change <epic-slug>)`
  - In `skills/plan-waves/SKILL.md`: silently no-op whenever `openspec/roadmap/roadmap.yaml` is absent; when present, Tier 1 links promoted `RE-*` via `roadmap.py epic link <RE-ID> --change <epic>`, and Tier 2 epic archival runs `roadmap.py epic complete --change <epic>` (no-op if no `RE-*` references `<epic>`) + `roadmap.py validate --strict`.
- **Rationale:** Symmetric subcommand groups mirror `decisions.py` and `model_policy.py` conventions while keeping `plan-waves` zero-overhead on repos without a roadmap.
- **Alternatives Considered:**
  - *Flat top-level commands (`add-milestone`, `park`, etc.):* Mixes milestone and epic flag contracts in shared commands.

### D4. Reuse `decisions.py --general` and Structured `ROADMAP.md` Tables
- **Choice:** Record Tier 0 strategic roadmap decisions (`vision`, milestone reprioritization, parking/unparking, Commit Plan approval) via `skills/apply-flow/scripts/decisions.py add --general ... --validate` (`openspec/decisions/_general/`). Render `openspec/roadmap/ROADMAP.md` deterministically with: Header + metadata comment, `## Vision & Non-Goals`, `## Milestone Summary` table, per-Milestone sections containing `RE-*` tables (`ID`, `Title`, `Status`, `OpenSpec Change`, `Depends On`), `## Parking Lot` table (`ID`, `Type`, `Title`, `From`, `Parked At`, `Reason`), and `## Parking Log` history table.
- **Rationale:** Zero `decisions.py` schema churn (`decisions.py validate --all --strict` already audits `_general/`) and clean, scannable Markdown rendering.
- **Alternatives Considered:**
  - *Add a new `--roadmap` scope to `decisions.py`:* Unnecessary coupling and schema expansion in Wave 2.

### D5. Atomic Phase Decomposition (`epic-4-flow-restructure-wave-2`)
- **Choice:** Split Wave 2 into three sequential, independently verifiable Tier 3 phases carrying `epic-4-flow-restructure-wave-2` verbatim:
  1. `epic-4-flow-restructure-wave-2-phase-1-roadmap-cli-and-tests`: Implement `skills/plan-roadmap/scripts/roadmap.py` (stdlib YAML engine, `M-*`/`RE-*` CRUD, Parking Lot + `parking_log`, deterministic `ROADMAP.md` renderer, strict validator) and `skills/plan-roadmap/scripts/test_roadmap.py`.
  2. `epic-4-flow-restructure-wave-2-phase-2-skill-and-plan-waves-integration`: Author `skills/plan-roadmap/SKILL.md` & `skills/plan-roadmap/agents/openai.yaml`, integrate optional `roadmap.py` hooks in `skills/plan-waves/SKILL.md`, and update `README.md`, `agent-plugin.json`, `scripts/release.py`, `.github/workflows/release.yml`, and `tests/test_release.py` to include `plan-roadmap` and `skills/plan-roadmap/scripts`.
  3. `epic-4-flow-restructure-wave-2-phase-3-benchmarks-and-plugin-sync`: Add `plan-roadmap` Effectiveness-First anchors & strip tests to `tests/token_benchmark.py` and `tests/test_token_benchmark.py`, refresh `docs/benchmarks/token-baseline.json` for 4 skills, sync & strictly validate all 4 target manifests (`sync_plugin.py`, `validate_plugin.py --strict`, `package_codex.py --check`), and verify full test suites.
- **Rationale:** Cleanly separates stdlib CLI/testing, skill authoring + `plan-waves`/release integration, and 4-skill benchmark/manifest synchronization.

## Risks / Trade-offs

- **Stdlib YAML quoting edge cases in `roadmap.yaml`** -> Mitigation: Quote strings with special YAML characters (`:`, `#`, newlines, leading/trailing spaces, booleans/nulls) consistently in serializer and cover edge cases (colons in titles/reasons, empty lists, multiline-free normalization, round-trip stability) in `test_roadmap.py`.
- **Parking a milestone that contains non-done epics** -> Mitigation: Parking a milestone cascades its non-done child `RE-*` epics into `parked` with `from_milestone: <M-ID>` and logs each transition in `parking_log`, keeping milestone-vs-epic status consistency intact; unparking the milestone leaves child epics in Parking Lot or optionally restores them explicitly via `epic unpark` (documented clearly in CLI help and `test_roadmap.py`).
- **4-skill Surface 1 footprint growth** -> Mitigation: Keep `skills/plan-roadmap/SKILL.md` concise by delegating all YAML/Markdown/validation rules to `roadmap.py`, add dedicated anchors in Phase 3, and refresh `docs/benchmarks/token-baseline.json` deliberately.
