# Design: Wave 2 Phase 1 — Zero-Dependency `roadmap.py` CLI & Unit Tests

## Context

See `proposal.md` — Why, and parent Wave 2 `openspec/changes/epic-4-flow-restructure-wave-2-plan-roadmap/design.md` (decisions D1–D5).

Phase 1 delivers the standalone, zero-dependency Python 3 CLI (`skills/plan-roadmap/scripts/roadmap.py`) and comprehensive unit/CLI test suite (`skills/plan-roadmap/scripts/test_roadmap.py`) without yet adding `SKILL.md` or touching sibling skills/benchmarks/manifests (handled in Phases 2 and 3).

## Goals / Non-Goals

**Goals:**
- Implement a clean, self-contained stdlib YAML parser and deterministic serializer inside `skills/plan-roadmap/scripts/roadmap.py` supporting `version: 1` flat `milestones`, `epics`, and `parking_log` lists with `file:line` syntax error diagnostics and atomic file replacement (`tempfile` + `os.replace`).
- Implement deterministic `M-NNN` and `RE-NNN` ID allocation (`max + 1`, 3-digit zero-padded), state machines, active-item `--force --reason` parking guards, cascading milestone park, `link`/`complete` OpenSpec synchronization (with silent no-op when `--change` matches no `RE-*` on `complete` if `--if-linked` or standard idempotency), cycle detection (DFS), live OpenSpec interlink verification (`openspec/changes/<slug>` and `openspec/changes/archive/*-<slug>`), and byte-exact `ROADMAP.md` rendering + freshness validation.
- Cover all CLI subcommands, JSON output shapes, error paths, YAML edge cases, and validation checks in `skills/plan-roadmap/scripts/test_roadmap.py`.

**Non-Goals:**
- Writing `skills/plan-roadmap/SKILL.md`, `agents/openai.yaml`, updating `plan-waves`, or touching `scripts/release.py` / `tests/token_benchmark.py` (deferred to Phases 2 and 3).

## Decisions

### D1. Dedicated Minimal Stdlib YAML Engine Tailored to `roadmap.yaml`
- **Choice:** Build a focused stdlib YAML parser/serializer inside `skills/plan-roadmap/scripts/roadmap.py` supporting top-level mappings, scalar values (`str`, `int`, `bool`, `null`), string lists (`non_goals`, `depends_on`), inline empty lists (`[]`), and lists of flat dicts (`milestones`, `epics`, `parking_log`) with strict `file:line` error reporting and deterministic double-quoted string escaping whenever needed.
- **Rationale:** Matches `skills/apply-flow/scripts/model_policy.py`'s zero-dependency philosophy while keeping `skills/plan-roadmap/scripts/roadmap.py` 100% standalone so users can copy `skills/plan-roadmap` independently without cross-folder Python import path hacks.

### D2. Milestone Park Cascade & Epic Complete Ergonomics
- **Choice:**
  - Parking a milestone (`milestone park <M-ID> --reason ... [--force]`): refuses if milestone is `done`; refuses if milestone is `active` or has any `active` child epic unless `--force` is passed; sets milestone `status: parked`, `parked_reason`, `parked_at`, appends to `parking_log`, and cascades every non-`done`, non-`parked` child `RE-*` epic into `status: parked` with `milestone: null`, `from_milestone: <M-ID>`, `parked_reason`, `parked_at`, plus a `parking_log` entry per cascaded epic.
  - `epic complete`: accepts either positional `<RE-ID>` OR `--change <epic-slug>` (mutually exclusive). When invoked with `--change <epic-slug>`, if no `RE-*` epic links to `<epic-slug>`, exits 0 with a clean `"matched": false` no-op JSON/text response so `plan-waves` Tier 2 epic archival can call `roadmap.py epic complete --change <epic>` unconditionally whenever `roadmap.yaml` exists!
  - `epic link <RE-ID> --change <epic-slug>`: refuses if `RE-*` is `done` or `parked` (unpark first), refuses duplicate `change` already linked to another `RE-*`, sets `status: active`, `change: <epic-slug>`, and promotes a `planned` parent milestone to `active` automatically.
- **Rationale:** Guarantees milestone-vs-epic consistency on park and makes `plan-waves` Tier 2 completion hook completely idempotent and safe.

### D3. Auto-Discovery of `openspec/` Root and Atomic Dual-File Writes
- **Choice:** Mirror `decisions.py`'s `--openspec-dir` auto-discovery (walk upward from CWD to find `openspec/`; `init` creates `<openspec_dir>/roadmap/` if absent), validate the mutated roadmap in memory BEFORE writing, write `roadmap.yaml` atomically via temp file + `os.replace`, and immediately render `ROADMAP.md` atomically via temp file + `os.replace`.
- **Rationale:** Prevents half-written or schema-invalid states on disk when a command fails validation.

## Risks / Trade-offs

- **Special characters (colons, quotes, pipes) in titles/reasons breaking YAML or Markdown tables** -> Mitigation: Escape double quotes/backslashes in YAML serializer and escape `|` -> `\|` and newlines -> spaces in Markdown table cells; test explicitly in `test_roadmap.py`.
