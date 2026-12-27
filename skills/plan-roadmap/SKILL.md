---
name: plan-roadmap
description: >-
  Use when initializing a product roadmap, managing milestones (M-NNN) and
  roadmap epics (RE-NNN), inspecting or curating the Parking Lot, or
  conversationally reprioritizing work in openspec/roadmap/roadmap.yaml before
  promoting items to plan-waves.
---

# Plan Roadmap

## Overview & CLI Discovery

Manage Tier 0 product strategy in canonical `openspec/roadmap/roadmap.yaml` (`version: 1`) and deterministically auto-rendered `openspec/roadmap/ROADMAP.md` before promoting `RE-*` epics into Tier 1 `plan-waves`.

Locate the bundled CLIs (`skills/<skill>/scripts/...`, `.agents/skills/<skill>/scripts/...`, or active global plugin install) and set:

```bash
ROADMAP_CLI="python3 <plan-roadmap-skill-dir>/scripts/roadmap.py"
DECISIONS_CLI="python3 <apply-flow-skill-dir>/scripts/decisions.py"
```

Pass `--openspec-dir <path>` if invoking outside a repo containing `openspec/`.

- **Missing or broken CLI (HARD STOP):** If `python3`, `roadmap.py`, or `decisions.py` is missing, broken, or exits unexpectedly, **STOP immediately**, notify the user, and prompt via native picker (plain-text fallback): `(Recommended) Retry after I fix the environment` / `Stop workflow here`. Never hand-edit `roadmap.yaml` or `ROADMAP.md` to bypass the CLI or skip validation.
- **Invalid active YAML (HARD STOP):** If `$ROADMAP_CLI show` or `$ROADMAP_CLI validate --strict` reports malformed YAML or a schema/interlink error, surface the exact `file:line` diagnostic and wait for guidance—never silently rewrite invalid files.

## Interactive Gate Prompting

Prefer the harness's native interactive question tool (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`) at every gate and hard stop; fall back to a concise plain-text prompt with the same choices when headless or no picker tool is available.

1. **Render-before-ask:** Render current roadmap state, trade-offs, proposed mutations, or the Commit Plan directly in the message body above the picker—never stuff prose into option strings.
2. **Terminal actions only:** Offer 2–4 unnumbered concrete outcomes with `(Recommended)` on option 1; omit manual `"Other"` options and hint in the question text that built-in `Other` accepts single-turn adjustments.
3. **Track & don't echo:** Record every attended choice via `$DECISIONS_CLI add --general ... --mode attended --actor human` (or `joint`) and obey post-alignment and post-approval **Non-Echo** rules.

## Explore-First Gate (Mandatory Before Any Roadmap Mutation)

Applies before initializing or modifying `openspec/roadmap/roadmap.yaml`:

1. **Default (required):** Inspect current context (`git status --short`, `$ROADMAP_CLI show` if initialized, `$ROADMAP_CLI parking-lot --history` when relevant, and `openspec list`). Use `openspec-explore` (or interactive discovery when no change exists yet) to align on product vision, non-goals, milestone sequencing, dependencies, and Parking Lot trade-offs. Batch 3–4 mutually independent questions per picker call (blocking questions first), record each decision via `$DECISIONS_CLI add --general --stage explore ...`, then proceed directly to mutation.
2. **Fast-path exception (ONLY when genuinely obvious):** When the user gave an unambiguous single mutation (e.g., adding one well-scoped `RE-*` epic or checking the Parking Lot) with zero unsettled trade-offs, render a **brief summary** of the planned mutation AND **why** skipping full explore is safe, then **STOP for confirmation** via native picker (plain-text fallback): `(Recommended) Confirm and apply roadmap update` / `Explore trade-offs first` / `Hold without writing files`.
3. **Post-alignment non-echo:** Once aligned or confirmed, apply the mutations and do **not** reprint already-confirmed summaries or explore option tables (emit only a brief delta note if adjusted).

## Tier 0 Decision Tracking (`--general`)

Record substantive strategic choices (vision, non-goals, milestone reprioritization, parking/unparking, forced pauses on active items, and Commit Plan approval) in `openspec/decisions/_general/`:

```bash
$DECISIONS_CLI add --general --title "<title>" --mode <attended|unattended> --actor <human|joint|agent> --stage <explore|planning|commit> --choice "<choice>" --why "<why>" --validate
```

## Workflows

### 1. Initialize Roadmap
Confirm vision, non-goals, and initial milestones behind the Explore-First Gate, then run:
```bash
$ROADMAP_CLI init --project "<name>" --vision "<text>" [--non-goal "<text>"...] [--force]
```
`init` and every mutating subcommand atomically update both `roadmap.yaml` and `ROADMAP.md`.

### 2. Milestone (`M-NNN`) & Roadmap Epic (`RE-NNN`) Planning
Use `milestone` and `epic` subcommands to structure and evolve the roadmap:
- Add/update milestones: `milestone add --title "<t>" [--summary "<s>"] [--status planned|active] [--depends-on M-...]`, `milestone update <M-ID> [--title ...] [--summary ...] [--depends-on ... | --clear-depends-on]`, `milestone status <M-ID> <planned|active|done>` (blocks `done` while child epics remain `untouched`/`active`).
- Add/update/move epics: `epic add --milestone <M-ID> --title "<t>" [--summary "<s>"] [--depends-on RE-...]`, `epic update <RE-ID> [...]`, `epic move <RE-ID> --to <M-ID>`.
- Hand off to Tier 1 `plan-waves`: once an `RE-*` epic is promoted to an OpenSpec epic change (`epic-<E>-<short-name>`), link it via `epic link <RE-ID> --change <epic-slug>` (Tier 1 `plan-waves` automates this when `roadmap.yaml` exists); Tier 2 epic archival runs `epic complete --change <epic-slug>`.

### 3. Parking Lot & Conversational Replanning
Inspect parked items and full append-only provenance before reprioritizing:
```bash
$ROADMAP_CLI parking-lot --history
```
- **Active-item guard:** `milestone park <M-ID> --reason "<why>"` refuses if the milestone is `active` or owns any `active` `RE-*` epic; `epic park <RE-ID> --reason "<why>"` refuses if the epic is `active`. Only pass `--force --reason "<why>"` after explicit user confirmation of the paused in-flight work.
- Parking a milestone cascades non-done child `RE-*` epics into the Parking Lot (`from_milestone: <M-ID>`) and logs every transition in `parking_log`.
- **Unparking:** Restore milestones via `milestone unpark <M-ID> [--status planned|active] --reason "<why>"` and epics explicitly via `epic unpark <RE-ID> --milestone <M-ID> --reason "<why>"`.

## Validation, Commit Plan & Scope Discipline

1. **Validate strictly after every mutation batch:**
   ```bash
   $ROADMAP_CLI validate --strict
   $DECISIONS_CLI validate --all --strict
   ```
   `validate --strict` fails on non-parked items with `depends_on` referencing a `parked` item, cycles, broken OpenSpec links (`active`/`done`), or stale `ROADMAP.md` (run `$ROADMAP_CLI render` to refresh if needed).
2. **Edit strictly under `openspec/`:** During Tier 0, only `openspec/roadmap/` and `openspec/decisions/_general/` change. Do **not** edit source code, tests, manifests, CI workflows, or scripts.
3. **Commit Plan approval gate (with Non-Echo):**
   - Inspect `git status --short` and isolate `openspec/roadmap/` and `openspec/decisions/_general/` from unrelated uncommitted work.
   - Present a concise **Commit Plan** (branch, commit count, local-only, exact `M`/`A` paths, excluded files) above the native picker (plain-text fallback; hint built-in `Other`):
     - If an unblocked `RE-*` epic is ready for Tier 1 `plan-waves`: `(Recommended) Approve, commit, and start plan-waves for <RE-ID>` / `Approve and commit locally` / `Leave changes uncommitted for now`.
     - Otherwise: `(Recommended) Approve and commit locally` / `Leave changes uncommitted for now`.
   - **Never run `git add` or `git commit` until explicitly approved.** After approval, record the commit decision via `$DECISIONS_CLI add --general --mode attended --actor human --stage commit ... --validate`, execute the commits, verify `git status --short` and `git log --oneline -n <count>`, and report only concise SHAs, subjects, clean tree status, and any brief delta note—do **not** reprint the already-approved Commit Plan.

## Quick Command Reference

| Command | Purpose |
|---------|---------|
| `init --project <n> --vision <v> [--non-goal <g>...] [--force]` | Create `roadmap.yaml` + `ROADMAP.md` |
| `show` / `parking-lot [--history]` | Inspect roadmap or Parking Lot + `parking_log` |
| `render` / `validate [--strict]` | Refresh `ROADMAP.md` or strictly validate schema, DAGs, links |
| `milestone add\|update\|status\|park\|unpark` | Manage `M-NNN` milestones (`--force --reason` on active park) |
| `epic add\|update\|move\|park\|unpark\|link\|complete` | Manage `RE-NNN` epics (`--force --reason` on active park) |

## Red Flags — STOP Immediately

- Continuing past a missing/broken `python3`, `roadmap.py`, or `decisions.py`, or hand-editing `roadmap.yaml`/`ROADMAP.md` to bypass validation.
- Running mutating `roadmap.py` commands before Explore-First alignment or explicit fast-path confirmation.
- Passing `--force` to park an `active` milestone/epic without explicit user approval and `--reason "<why>"`.
- Editing files outside `openspec/`, skipping `decisions.py --general` / `validate --strict`, or running `git commit` before Commit Plan approval.
- Reprinting already-confirmed fast-path summaries, explore tables, or Commit Plans (**Non-Echo** violation).
