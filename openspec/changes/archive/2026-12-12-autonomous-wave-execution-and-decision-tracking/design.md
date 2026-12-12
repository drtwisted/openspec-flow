# Design

## Context

See [proposal.md](proposal.md) for motivation and [specs/wave-execution-autonomy/spec.md](specs/wave-execution-autonomy/spec.md) and [specs/openspec-decision-tracking/spec.md](specs/openspec-decision-tracking/spec.md) for normative requirements.

`openspec-flow` is a standalone, project-agnostic repository housing reusable OpenSpec wave workflow skills (`skills/executing-wave-phases/` and `skills/planning-epic-waves/`), seeded from the original baseline workflow skills developed in `/Users/shyguy/playground/agy-statusline/.agents/skills/`.

In the baseline `executing-wave-phases` skill, every phase enforces mandatory human pauses at Step 0 (Explore Gate, even on the obvious fast-path), Pre-Step 1 (Execution Plan confirmation), Step 4 (Commit Plan approval), and unreadable `openspec-*` skill fallbacks. Because `openspec-flow` targets arbitrary projects (across Rust, TypeScript, Python, Go, etc.) and must stay insulated from future OpenSpec schema changes, decision tracking lives outside OpenSpec's schema graph and ships as a zero-dependency Python 3 CLI bundled directly inside `skills/executing-wave-phases/scripts/`.

## Goals / Non-Goals

**Goals:**
- Establish a clean standalone skill-pack layout under `skills/` in `openspec-flow`.
- Reduce routine phase execution friction by allowing unattended progression on objectively simple Step 0, Pre-Step 1, skill-fallback, and Step 4 scenarios while keeping unambiguous hard-stop escalation triggers.
- Guarantee complete auditability by recording **every** substantive decision—both `attended` (`human` / `joint`) and `unattended` (`agent`)—across changes and outside-of-change sessions.
- Keep decision storage 100% independent of OpenSpec's `spec-driven` schema while mirroring OpenSpec's `changes/<name>/ -> durable/` lifecycle (`openspec/changes/<name>/decisions/` -> `openspec/decisions/<name>/`).
- Keep the decision CLI portable across any consumer repository (zero external Python packages, auto-discovery of nearest `openspec/` root, ecosystem-agnostic skill wording).
- Keep `skills/planning-epic-waves/SKILL.md` aligned with `skills/executing-wave-phases/SKILL.md` so both tiers share one workflow diagram and one decision utility.

**Non-Goals:**
- Defining a custom OpenSpec schema or modifying consumer `openspec/config.yaml` schema definitions.
- Supporting unattended `git push`, release tagging, history rewriting, or committing across unrelated dirty files.
- Building a web UI, plugin installer, or database-backed decision tracker.

## Decisions

### Decision 1: Standalone Skill-Pack Layout in `openspec-flow`
- **Choice:** Organize `openspec-flow` with top-level skill directories:
  ```text
  skills/
  |-- executing-wave-phases/
  |   |-- SKILL.md
  |   +-- scripts/
  |       |-- decisions.py
  |       +-- test_decisions.py
  +-- planning-epic-waves/
      +-- SKILL.md
  ```
- **Rationale:** Matches standard standalone skill-pack conventions so users or skill installers can copy/link `skills/executing-wave-phases` and `skills/planning-epic-waves` into any project (`.agents/skills/` or global skills directory) while keeping `decisions.py` self-contained beside `executing-wave-phases/SKILL.md`.
- **Alternatives Considered:**
  - Nesting under `.agents/skills/` inside `openspec-flow` (conflates project-local agent config with the repo's primary deliverable).
  - Separating `decisions.py` into a top-level package outside `skills/` (breaks self-contained skill portability when only the skill directory is installed).

### Decision 2: Portable Zero-Dependency Python 3 CLI Bundled with the Skill
- **Choice:** Implement `skills/executing-wave-phases/scripts/decisions.py` using Python 3 standard library modules only (`argparse`, `dataclasses`, `datetime`, `json`, `pathlib`, `re`, `shutil`, `sys`), paired with a stdlib `unittest` suite at `skills/executing-wave-phases/scripts/test_decisions.py`.
- **Rationale:** Ships directly alongside `SKILL.md` with zero build step, zero dependency installation, and fast CLI startup across any consumer repository regardless of tech stack.
- **Alternatives Considered:**
  - Compiled binary / Rust tool (requires per-platform distribution or Cargo toolchain in consumer repos).
  - Relying on OpenSpec's `design.md` schema rules alone (couples to OpenSpec schema internals and lacks machine-enforced CRUD/validation across sessions and post-archive Step 4 commits).

### Decision 3: Multi-Scope Schema-Independent Directory Layout
- **Choice:** Resolve the nearest `openspec/` directory by walking upward from `--openspec-dir` or current working directory, and manage four predictable scopes:
  - Active change staging: `openspec/changes/<change>/decisions/`
  - Durable synced change store: `openspec/decisions/<change>/`
  - Outside-of-change session staging: `openspec/decisions/_sessions/<session-id>/`
  - Standalone durable general store: `openspec/decisions/_general/`
- **Scope Resolution Rule for `--change <name>`:**
  - If `openspec/changes/<name>/` exists, `add`/`update`/`delete` target `openspec/changes/<name>/decisions/`.
  - If `openspec/changes/<name>/` does NOT exist (e.g., already archived in Step 3) and either `openspec/decisions/<name>/` exists or an archived change `openspec/changes/archive/*-<name>/` exists, `add`/`update`/`delete` target `openspec/decisions/<name>/`.
  - `sync --change <name>` checks `openspec/changes/<name>/decisions/` first, then falls back to the matching `openspec/changes/archive/*-<name>/decisions/` directory (or explicit `--from-archived <path>`), validates every record strictly, copies/merges into `openspec/decisions/<name>/` without duplicating IDs, and rebuilds `INDEX.md`.
- **Rationale:** Mirrors OpenSpec's `changes/<c>/specs/ -> specs/` mental model without touching OpenSpec's validator or schema files, naturally handles Step 4 post-archive commit decisions without leaving untracked artifacts behind, and supports tracking human decisions during `/openspec-explore` before any change is scaffolded.
- **Alternatives Considered:**
  - Single repo-wide decision file (high merge-conflict risk across parallel subagents and harder to tie to per-change commits).
  - Active-change-only staging (drops outside-of-change human and explore decisions made prior to `openspec new change`).

### Decision 4: One-File-Per-Decision Markdown Format + Auto-Generated `INDEX.md`
- **Choice:** Store each decision as `D-NNN-<slug>.md` with strict flat YAML-style frontmatter (`key: value`, single-line scalars only—zero third-party YAML dependency) plus fixed Markdown sections (`## Choice`, `## Why`, optional `## Alternatives`, optional `## Impact`), alongside an auto-generated `INDEX.md` Markdown table (`ID | Mode | Actor | Stage | Status | Title`) regenerated atomically on every mutation/sync/promote.
- **Validation Rules (`validate --strict`):**
  - Filename matches `^D-\d{3,}-[a-z0-9-]+\.md$` and matches frontmatter `id`.
  - Unique IDs within the scope; valid ISO-8601 UTC `created_at`.
  - Enum checks: `mode` in `{attended, unattended}`; `actor` in `{human, agent, joint}`; `stage` in `{explore, planning, dispatch, implementation, verification, archive, commit, general}`; `status` in `{active, superseded, reverted}`.
  - Mode/Actor invariant: `mode: unattended` MUST have `actor: agent`; `mode: attended` MUST have `actor: human` or `actor: joint`.
  - Required non-empty `## Choice` and `## Why` sections; if `## Alternatives` or `## Impact` headings exist, they must be non-empty.
  - If `supersedes` is set, referenced ID exists in the same scope and is not self-referential.
  - `INDEX.md` exists and matches the canonical rendered table for the directory's decisions.
- **Rationale:** Human-readable directly in git diffs and editors, conflict-free for parallel subagents, trivially parseable/validatable with zero external libraries, and fast to scan via `INDEX.md`.
- **Alternatives Considered:**
  - Single `decisions.json` + rendered `decisions.md` (two sources to keep synchronized and higher merge-conflict surface across parallel subagents).

### Decision 5: Objective Ecosystem-Agnostic Autonomy Gates & Sibling Skill Sync
- **Choice:** Define crisp, verifiable criteria for each autonomous gate in `skills/executing-wave-phases/SKILL.md` and mirror them in `skills/planning-epic-waves/SKILL.md`:
  - **Step 0 (Explore Gate):** Auto-proceed ONLY when parent wave's `design.md`/`specs/` already settle contracts, types/interfaces, and file scope with 0 unsettled open questions and no breaking API or new external dependency introductions. Record `[unattended | agent | planning]`. Any open question or drift -> STOP and enter `openspec-explore`, recording `[attended | human/joint]`.
  - **Pre-Step 1 (Execution Plan):** Auto-dispatch via deterministic Hybrid rule (`<= 5` sequential tasks -> 1 lower-tier implementer; `> 5` tasks or cleanly disjoint parallel tracks -> parallel task-group subagents). Record `[unattended | agent | dispatch]`. Ambiguous/overlapping file scopes or non-default tier overrides -> STOP and confirm.
  - **Skill Read Fallback:** Auto-fallback to working `openspec` CLI if an `openspec-*` `SKILL.md` is unreadable, recording `[unattended | agent]`. Hard-STOP if `openspec` CLI itself is unavailable or fails.
  - **Step 4 (Commit Gate):** Auto-commit locally ONLY when ALL hold: (1) fresh Step 2 `VERDICT: PASS` with 0 gaps and clean Step 3 OpenSpec + strict decision validation, (2) zero unrelated/pre-existing dirty files in `git status`, (3) every touched path is strictly inside planned source files, related test files, and related OpenSpec artifacts (`openspec/changes/`, `openspec/specs/`, `openspec/decisions/`) — **never** auto-commit if changes touch manifests/lockfiles (`Cargo.toml`, `package.json`, `pyproject.toml`, `go.mod`, etc.), CI workflows, packaging/install scripts, agent/repo config, or deletions/renames outside OpenSpec archive moves, and (4) local commits only (never push/tag/amend). Record `[unattended | agent | commit]` in `openspec/decisions/<change>/` before executing commits, and include the executed Commit Plan + `decisions.py summary --mode unattended` digest in the final report.
  - **Sibling Sync (`planning-epic-waves`):** Update Tier 3 ASCII workflow diagram and require Tier 1/2 explore and planning workflows to record human and planning decisions via `decisions.py` (`--session`, `promote`, `sync`, and `validate --strict`).
- **Rationale:** Eliminates routine approval chatter while preserving firm guardrails against silent scope creep, risky infra/config mutations, or hidden agent assumptions, and keeps both skills unified.

## Workflow Architecture

```text
+-------------------------------------------------------------------+
| Tier 1 / Tier 2 (skills/planning-epic-waves)                      |
|  Explore (--session <id>) -> decisions.py add (attended/human)    |
|  Scaffold change -> decisions.py promote --to-change <epic|wave>  |
|  Archive -> decisions.py sync --change <epic|wave>                |
+-------------------------------------------------------------------+
                                  |
                                  v
+-------------------------------------------------------------------+
| Tier 3 (skills/executing-wave-phases)                             |
|  Step 0 [Auto if settled | else STOP explore]  -> decisions add   |
|  Pre-1  [Auto Hybrid | else STOP confirm]      -> decisions add   |
|  Step 1 [Lower-tier apply + micro-decisions]   -> decisions add   |
|  Step 2 [Fresh higher-tier verifier]           -> decisions       |
|         (runs `decisions.py validate --strict`)   validate        |
|  Step 3 [Archive + sync specs + sync decisions]-> decisions sync  |
|  Step 4 [Auto if simple footprint | else STOP] -> decisions add   |
|         (commits openspec/decisions/<phase>/      + summary       |
|          and prints unattended digest)                            |
+-------------------------------------------------------------------+
```

## Risks / Trade-offs

- **Over-broad interpretation of "simple" in Step 0 or Step 4** -> Countered by explicit allowlist/denylist checklists in `SKILL.md` (explicitly rejecting manifests, lockfiles, CI, packaging, agent config, non-archive deletions, and dirty trees) plus mandatory Step 2 audit and prominent `unattended` decision digest output.
- **Relative path resolution to `decisions.py` when installed into different consumer repos** -> Skills reference `scripts/decisions.py` relative to the `executing-wave-phases` skill directory (with clear lookup note for `.agents/skills/executing-wave-phases/scripts/decisions.py` or global skill install paths).
- **Parallel subagents adding decisions concurrently in Step 1** -> Each decision is its own `D-NNN-<slug>.md` file; `decisions.py` allocates the next sequential ID at write time, and `executing-wave-phases` assigns disjoint scopes or lets the orchestrator finalize sequential decisions to avoid ID races.
- **Python 3 unavailable in a minimal container** -> `SKILL.md` requires stopping and notifying the user if `decisions.py` cannot execute rather than silently skipping decision tracking or validation.
- **Extra `decisions/` directory inside `openspec/changes/<change>/`** -> Verify during implementation via `openspec validate --strict` that OpenSpec ignores `decisions/` inside a change directory and preserves it cleanly on `openspec archive`.
