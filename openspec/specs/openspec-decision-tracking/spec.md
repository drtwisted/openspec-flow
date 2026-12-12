# openspec-decision-tracking Specification

## Purpose

Provides a portable, schema-independent OpenSpec decision tracking format, multi-scope directory layout, archive synchronization lifecycle, and zero-dependency CLI utility for CRUD and strict validation of attended and unattended decisions.

## Requirements

### Requirement: Schema-Independent Multi-Scope Decision Storage
The decision tracking system SHALL store decisions independently of OpenSpec's internal schema across active change, archived durable change, active session, and general standalone scopes rooted under any project's `openspec/` directory.

#### Scenario: Active change decisions stage inside the change directory
- **WHEN** a decision is recorded for an active change `<change>` that exists under `openspec/changes/<change>/`
- **THEN** the utility writes the decision record and updated `INDEX.md` inside `openspec/changes/<change>/decisions/`

#### Scenario: Post-archive change decisions append to durable directory
- **WHEN** a decision is recorded for a change `<change>` that has already been archived or synced to `openspec/decisions/<change>/`
- **THEN** the utility writes the decision record and updated `INDEX.md` directly inside `openspec/decisions/<change>/`

#### Scenario: Session and general decisions track choices outside of changes
- **WHEN** a decision is recorded with `--session <session-id>` or `--general` outside an active change
- **THEN** the utility writes the decision record and updated `INDEX.md` inside `openspec/decisions/_sessions/<session-id>/` or `openspec/decisions/_general/` respectively

### Requirement: Concise Validated Decision Record Format
Each decision record SHALL be stored as an individual Markdown file (`D-NNN-<slug>.md`) containing flat frontmatter metadata (`id`, `title`, `mode`, `actor`, `stage`, `status`, `scope`, `created_at`, optional `supersedes` and `tags`), required `## Choice` and `## Why` sections, and optional `## Alternatives` and `## Impact` sections.

#### Scenario: Valid attended human and unattended agent records pass strict validation
- **WHEN** a decision file uses valid enums (`mode` in `attended|unattended`, `actor` in `human|agent|joint`, `stage` in `explore|planning|dispatch|implementation|verification|archive|commit|general`, `status` in `active|superseded|reverted`), respects mode/actor consistency (`unattended` requires `actor: agent`; `attended` requires `actor: human` or `joint`), and provides non-empty `## Choice` and `## Why` sections
- **THEN** strict validation succeeds with exit code `0`

#### Scenario: Invalid metadata, missing required sections, or mode/actor mismatch fails validation
- **WHEN** a decision file has a missing required field, invalid enum value, `mode: unattended` paired with `actor: human`, empty `## Choice` or `## Why`, duplicate ID, or stale `INDEX.md`
- **THEN** strict validation exits non-zero and reports every concrete violation

### Requirement: Portable Zero-Dependency CRUD CLI
The bundled Python 3 utility SHALL run with standard library modules only, auto-discover the nearest `openspec/` root (with explicit `--openspec-dir` override), and provide `add`, `get`, `list`, `update`, `delete`, `validate`, `promote`, `sync`, and `summary` subcommands supporting machine-readable `--json` output.

#### Scenario: Creating, reading, updating, filtering, and deleting decisions
- **WHEN** an agent or user runs `add`, `get`, `list` (filtered by `--mode`, `--actor`, `--stage`, or `--status`), `update`, or `delete` on a scope
- **THEN** the utility allocates unique sequential `D-NNN` IDs, mutates only the targeted decision file, regenerates the scope's `INDEX.md` atomically, and outputs structured text or JSON

#### Scenario: Superseding an existing decision updates prior status
- **WHEN** a new decision is added with `--supersedes D-001` in the same scope
- **THEN** the utility validates that `D-001` exists, marks `D-001` as `status: superseded`, writes the new decision referencing `D-001`, and refreshes `INDEX.md`

### Requirement: Session Promotion and Archive Synchronization
The utility SHALL support promoting outside-of-change session decisions into a target change or `_general`, and syncing in-flight or archived change decisions into durable `openspec/decisions/<change-name>/` with strict pre-sync validation.

#### Scenario: Promoting session decisions into a newly scaffolded change
- **WHEN** `promote --from-session <id> --to-change <change>` runs with `--all` or specific `--ids`
- **THEN** the utility validates the source session decisions, allocates conflict-free sequential IDs in the target change scope, updates their `scope` metadata, refreshes both `INDEX.md` files, and removes promoted items from the source session unless `--keep-session` is passed

#### Scenario: Syncing decisions during or after OpenSpec archive
- **WHEN** `sync --change <change>` runs while `openspec/changes/<change>/decisions/` exists or after the change moved to `openspec/changes/archive/YYYY-MM-DD-<change>/decisions/`
- **THEN** the utility locates the source decisions, validates them strictly, copies/merges them cleanly into `openspec/decisions/<change>/` without duplicating existing IDs, and regenerates `openspec/decisions/<change>/INDEX.md`

### Requirement: Decision Summary Digest Generation
The utility SHALL generate concise human-readable Markdown and JSON summaries of decisions for a change, session, or repository, supporting filtering to `unattended` decisions for Commit Plan and handoff reviews.

#### Scenario: Rendering an unattended decision digest for handoff
- **WHEN** `summary --change <change> --mode unattended --markdown` is executed
- **THEN** the utility prints a concise Markdown summary listing each unattended decision's ID, stage, title, choice, and rationale (or an explicit empty-state message when none exist)
