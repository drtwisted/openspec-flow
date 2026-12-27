---
name: plan-waves
description: >-
  Use when organizing a large feature, multi-component initiative, or epic into
  OpenSpec waves and phases, when investigating a proposal-only wave change
  (epic-<E>-...-wave-<W>-* or legacy wave-<W>-*) before implementation, or when
  tempted to cram an entire epic or wave into one monolithic change, reuse wave
  numbers across epics, or speculate phase specs up front.
---

# Plan Waves

## Workflow Loop

Large initiatives execute as a **3-tier, just-in-time OpenSpec cascade** with mandatory decision tracking (`decisions.py` bundled in sibling `apply-flow`) and optional Tier 0 `plan-roadmap` sync (`roadmap.py`, silent no-op when `openspec/roadmap/roadmap.yaml` is absent):

```text
+=======================================================================+
| TIER 1 — EPIC PLANNING (plan-waves · Neon High)                       |
|  1. Explore Gate (`openspec-explore`, or fast-path brief + confirm)   |
|     -> record human choices via `decisions.py add --session <id>`     |
|  2. `openspec new change <epic>` (`epic-<E>-<short-name>`) ->         |
|     `decisions.py promote --from-session` -> author 4 artifacts       |
|  3. Scaffold proposal-only Wave handoffs (`<epic>-wave-<W>-<slug>`)   |
|  4. Validate OpenSpec & decisions -> Commit Plan -> approve -> commit |
+=======================================================================+
                                   |
                                   v
      +-------< Next unblocked Wave (<W>) until all Waves done ---------+
      |                                                                 |
      v                                                                 |
+=======================================================================+
| TIER 2 — WAVE PLANNING (plan-waves · Neon High)                       |
|  1. Explore Gate (`openspec-explore`, or fast-path brief + confirm)   |
|     -> promote/record resolved Open Questions via `decisions.py`      |
|  2. Author Wave (`specs/`, `design.md`, `tasks.md`)                   |
|  3. Scaffold proposal-only Phases (`<wave-prefix>-phase-<P>-<slug>`)  |
|  4. Tick Wave in Epic `tasks.md` (if last Wave: sync/archive Epic     |
|     + `decisions.py sync --change <epic>`)                            |
|  5. Validate OpenSpec & decisions -> Commit Plan -> approve -> commit |
+=======================================================================+
                                   |                                    |
                                   v                                    |
        +-----< Next Phase (<P>) until all Phases in Wave done -----+   |
        |                                                           |   |
        v                                                           |   |
+============================================================================+
| TIER 3 — PHASE EXECUTION (apply-flow)                                      |
|  Step 0 [Neon]: Explore Gate (auto/explore) + decisions -> validate Phase  |
|  Step 1 [Policy]: Hybrid Plan -> model_policy.py -> openspec apply + check |
|  Step 2 [Policy]: User's Manual Sync (`flow_config.py`, `writer_band`)     |
|  Step 3 [Neon+]: Verifier floor + `Manual:` + `decisions.py` -> PASS       |
|  Step 4: Sync/archive Phase + `decisions.py sync` -> tick/archive Wave     |
|  Step 5: Simple -> auto-commit (Plan+digest) | else approve -> SHAs, no    |
|    reprint                                                                 |
+============================================================================+
        |                                                           |   |
        +------------------- more Phases in Wave? ------------------+   |
                                   | (Wave archived)                    |
                                   +------ more Waves in Epic? ---------+
                                   | (All Waves & Epic complete)
                                   v
                                 DONE
```

**Core principle:** Plan each tier just-in-time behind the **Explore-First Gate**, record substantive decisions via `decisions.py`, and scaffold the next tier down as **proposal-only handoffs**. A wave is **unblocked** once its upstream contracts/dependencies are settled. Edit only under `openspec/` during Tier 1/2, and never commit without user approval of a Commit Plan.

## Naming Contract

1. **Tier 1 (Epic):** `epic-<E>-<short-name>`
   - `<E>` is globally sequential (`1, 2, 3, ...`) across `openspec/changes/` and `openspec/changes/archive/` (stripping `YYYY-MM-DD-` prefixes) as `max_E + 1` (`1` if none). Never reuse an active or archived epic number.
   - `<short-name>` is a 2–3 word kebab-case slug containing neither `wave-` nor `phase-`.
2. **Tier 2 (Wave):** `epic-<E>-<short-name>-wave-<W>-<wave-slug>`
   - Carries `<epic>` verbatim. `<W>` resets to `1` for every new epic regardless of other epics or legacy `wave-<W>-*` changes; when extending an existing epic, inspect active/archived `<epic>-wave-<W>-*` and continue at `max_W + 1`.
3. **Tier 3 (Phase):** `<wave-prefix>-phase-<P>-<phase-slug>`
   - `<P>` resets to `1` per wave. Derive `<wave-prefix>` verbatim from the existing parent wave by stripping `-<wave-slug>` (`epic-<E>-<short-name>-wave-<W>`, or `wave-<W>` for legacy waves without `epic-<E>-`).

```text
epic-1-do-stuff/
  epic-1-do-stuff-wave-1-do-this/
    epic-1-do-stuff-wave-1-phase-1-setup/
    epic-1-do-stuff-wave-1-phase-2-core/
  epic-1-do-stuff-wave-2-do-that/
    epic-1-do-stuff-wave-2-phase-1-polish/
epic-2-do-stuff/
  epic-2-do-stuff-wave-1-init/
    epic-2-do-stuff-wave-1-phase-1-schema/
```

## Interactive Gate Prompting

Prefer the harness's native interactive question tool (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`) at every mandatory human gate and hard stop; fall back to a concise plain-text prompt with the same choices when headless or no picker tool is available.

1. **Same-turn render-before-ask:** Render the full summary, fast-path brief, trade-offs, or Commit Plan in the message body directly above the picker—never stuff prose into option strings.
2. **Terminal actions only:** Present 2–4 unnumbered concrete workflow outcomes (never bare `Yes`/`No` or two-turn `"Adjust..."` labels). Prefix `(Recommended)` on option 1; omit manual `"Other"` options and `"select all that apply"` wording; hint in the question text that built-in `Other` accepts single-turn adjustments.
3. **Track & don't echo:** Record every selection or `Other` adjustment via `$DECISIONS_CLI add ... --mode attended --actor human` (or `joint`) and obey post-selection Non-Echo rules.

## Explore-First Gate (Mandatory Before Every Plan)

Applies before creating or editing **any** new OpenSpec planning files (`openspec new change`, `proposal.md`, `specs/`, `design.md`, `tasks.md`, or child handoffs) for **every Epic (Tier 1) and Wave (Tier 2)** (`apply-flow` Step 0 governs Tier 3).

1. **Default (required):** Run `openspec-explore` (`/openspec-explore`) to investigate the codebase, trade-offs, and open questions interactively with the user before authoring files. Render grounded findings, trade-offs, and recommendations in the message body, then resolve open questions via the native picker (plain-text fallback) using **dependency-aware batching**: ask blocking questions first, batch up to 3–4 mutually independent open questions in one picker call (with `(Recommended)` on each grounded default, and multi-select where supported for scope checklists; hint built-in `Other` for adjustments). Once all open questions are resolved cleanly, record attended decisions and proceed **directly to authoring** without an extra confirmation turn (pause again only if an answer opens new trade-offs). Never run a silent same-turn "explore".
2. **Fast-path exception (ONLY when genuinely obvious):** Applies ONLY when contracts, scope, and trade-offs are already settled upstream with **zero substantive unsettled Open Questions**. Render a **brief description** of planned deliverables/breakdown AND **why** skipping explore is safe, then **STOP and confirm** via native picker (plain-text fallback; hint built-in `Other`): `(Recommended) Confirm fast-path and author plan` / `Run interactive openspec-explore instead` / `Hold without writing files`.
3. **Never skip `openspec-explore` silently—upfront urgency does not waive this gate.** If substantive Open Questions remain, or the user chooses interactive explore, enter `openspec-explore`.
4. **Post-alignment non-echo:** Once aligned in `openspec-explore` or after fast-path confirmation, record the attended decision and proceed directly—do **not** reprint already-confirmed fast-path summaries or explore option tables (emit only a brief delta note if adjusted).

## OpenSpec Sub-Skill & Availability Policy

1. **Prefer `openspec-*` sub-skills first** (`openspec-explore`, `openspec-propose`, `openspec-sync-specs`, `openspec-archive-change`, `openspec-update-change`) when `SKILL.md` is readable.
2. **Auto-fallback when `openspec-*` `SKILL.md` is unreadable + working `openspec` CLI:** Fall back to `openspec` CLI (`openspec instructions <artifact|archive> --change <name> --json`, `openspec archive <name> --yes`, `openspec validate ... --strict`) while enforcing all inline gates (Explore-First alignment, clean spec sync, decision tracking/validation) and recording an `unattended` (`actor: agent`) decision via `decisions.py`.
3. **Missing or broken `openspec` CLI (HARD STOP):** If `openspec` is missing, broken, or fails unexpectedly, **STOP immediately, notify the user**, and prompt via native picker (plain-text fallback): `(Recommended) Retry after I fix the environment` / `Stop workflow here`. Never fake validation, spec sync, or archiving.

## Decision Tracking Policy (Shared Utility)

Record every substantive explore, scope, architecture, and commit decision using `skills/apply-flow/scripts/decisions.py` (or `.agents/skills/apply-flow/scripts/decisions.py` / global install). Let `DECISIONS_CLI="python3 <apply-flow-skill-dir>/scripts/decisions.py"` (auto-discovers `openspec/`; pass `--openspec-dir <path>` if needed).

- **Canonical `add` syntax:**
  ```bash
  $DECISIONS_CLI add --session <id>|--change <name> --title "<title>" --mode <attended|unattended> --actor <human|joint|agent> --stage <explore|planning|commit> --choice "<choice>" --why "<why>" [--validate]
  ```
- **HARD STOP if `decisions.py` cannot run:** If `python3` is unavailable, `decisions.py` is missing, or execution fails unexpectedly, **STOP immediately, notify the user**, and prompt via native picker (plain-text fallback): `(Recommended) Retry after I fix the environment` / `Stop workflow here`.
- **Mode & actor:** Human explore answers, fast-path confirmations, scope choices, and Commit Plan approvals -> `--mode attended --actor human` (or `joint`); unattended technical/CLI-fallback choices -> `--mode unattended --actor agent`. Use `--session <id>` pre-change and `--general` for cross-cutting repo choices.

## Choosing the Entry Point

| Situation | Entry Point |
|-----------|-------------|
| New large initiative, multi-component epic, or major expansion | **Tier 1: Epic -> Waves** |
| Existing proposal-only `<wave>` (`epic-<E>-...-wave-<W>-*` or legacy `wave-<W>-*`, `isPlanningComplete: false`) | **Tier 2: Wave -> Phases** |
| Scaffolded `<wave-prefix>-phase-<P>-<phase-slug>` | Stop — use `apply-flow` instead |

---

## Tier 1: Organize an Epic into Waves

1. **Check baseline & global epic numbering:** Run `git status --short` and `openspec list`. Apply `## Naming Contract` across `openspec/changes/` and `openspec/changes/archive/` to pick `epic-<max_E+1>-<short-name>` (`epic-1-...` if none) and reset its waves to `wave-1`.
2. **Run Explore-First Gate & record session decisions:**
   - Execute `## Explore-First Gate` (`openspec-explore`, or fast-path brief + rationale -> **STOP for confirmation**).
   - Partition scope into **In-Scope**, **Deferred (with extension seams)**, **Dropped**, and **Deferred Technical Decisions**; resolve major scope/product questions.
   - Record each resolved human/joint choice before creating `<epic>` via `$DECISIONS_CLI add --session <epic>-explore --mode attended --actor human --stage explore ...`.
3. **Create root Epic & promote decisions** (`openspec new change <epic>`):
   - Run `$DECISIONS_CLI promote --from-session <epic>-explore --to-change <epic> --all`, and record epic architecture/decomposition choices on `--change <epic> --stage planning`.
   - Author all 4 artifacts via `openspec instructions <artifact> --change <epic> --json`:
     - `proposal.md`: motivation, scope triage, `<epic-cap>`, 3-tier cascade summary.
     - `specs/<epic-cap>/spec.md`: normative cross-cutting contracts, boundaries, scope partitions, and `<epic>-wave-<W>-*` -> `<epic>-wave-<W>-phase-<P>-*` convention.
     - `design.md`: architecture boundaries, numbered Decisions (Rationale & Alternatives), dependency-ordered Wave Decomposition (`<epic>-wave-<W>-<wave-slug>`), Risks/Trade-offs, deferred Open Questions.
     - `tasks.md`: `## 1. Wave Investigation Handoff Scaffolding` (`- [ ] 1.1` scaffold + `openspec list`), `## 2. Wave Investigations and Phase Decomposition` (`- [ ] 2.1..2.N` per wave with scope, phase output, `openspec validate <wave> --strict`), and `## Workflow follow-up` (run phases via `apply-flow`; archive/sync `<epic>` when waves finish).
4. **Scaffold Tier 2 Wave handoffs (proposal-only):**
   - For each wave, run `openspec new change <epic>-wave-<W>-<wave-slug>` and write **ONLY** `proposal.md` (plus `.openspec.yaml`). **Do NOT create `specs/`, `design.md`, `tasks.md`, or any `*-phase-*` directories yet.**
   - Include `## Why`, `## What Changes` (scope + `Handoff Output:` naming `<epic>-wave-<W>-phase-<P>-<phase-slug>`), `## Capabilities` (`### New` / `### Modified`), and `## Impact` (`openspec/changes/<epic>/`, `Depends on:`, `Consumed by:`, numbered **Open Questions to Investigate**).
5. **Optional Tier 0 roadmap link:** If `openspec/roadmap/roadmap.yaml` exists and `<epic>` promotes an `RE-*` roadmap item, run `python3 <plan-roadmap-skill-dir>/scripts/roadmap.py epic link <RE-ID> --change <epic>` and `roadmap.py validate --strict` (silent no-op when `roadmap.yaml` is absent).
6. Mark Task `1.1` as `- [x]` in `openspec/changes/<epic>/tasks.md` and proceed to **Validation, Commit Plan & Handoff**.

---

## Tier 2: Investigate a Wave & Decompose into Phases

Let `<wave>` be the existing wave (`epic-<E>-<short-name>-wave-<W>-<wave-slug>` or legacy `wave-<W>-<wave-slug>`), deriving `<wave-prefix>` per `## Naming Contract` (`epic-<E>-<short-name>-wave-<W>` or legacy `wave-<W>`).

1. **Inspect baseline & upstream context:** Run `git status --short` and `openspec status --change <wave>`. Read `<wave>/proposal.md`, parent epic (`openspec/changes/<epic>/{design.md,specs/,decisions/}` if present), upstream waves, and constraining `openspec/specs/` or `openspec/decisions/`.
2. **Run Explore-First Gate & resolve every Open Question:**
   - Execute `## Explore-First Gate` (`openspec-explore` whenever `proposal.md` has unsettled Open Questions; fast-path only when all contracts/questions are already settled).
   - Promote any prior session decisions: `$DECISIONS_CLI promote --from-session <session-id> --to-change <wave> --all`.
   - Record every resolved Open Question and planning choice via `$DECISIONS_CLI add --change <wave> --mode attended --actor human --stage explore` (or `joint`/`planning`), summarize numbered Decisions (Rationale + Alternatives) in `design.md`, and leave **zero** unresolved Open Questions in `design.md` (keep `proposal.md` intact).
3. **Complete Wave artifacts** (`openspec instructions <artifact> --change <wave> --json`):
   - `specs/<wave-cap>/spec.md`: normative requirements (`SHALL`/`MUST`) and `WHEN`/`THEN` scenarios for capabilities and phase decomposition.
   - `design.md`: Context, Goals/Non-Goals, numbered Decisions (including **Atomic Phase Decomposition** mapping `<wave-prefix>` -> `<wave-prefix>-phase-1..K-<phase-slug>`), Risks/Trade-offs.
   - `tasks.md`: `## 1. Wave <W> Phase Handoff Scaffolding` (`- [ ] 1.1` scaffold + `openspec list`), `## 2. Phase Planning and Execution Tracking` (`- [ ] 2.1..2.K` per phase with verification commands), `## Workflow follow-up` (execute via `apply-flow`, then sync specs/decisions and archive `<wave>`).
4. **Scaffold Tier 3 Phase handoffs (proposal-only):**
   - Split into small, cohesive, independently testable phases (typically 2–4; always at least one `<wave-prefix>-phase-1-<phase-slug>`).
   - Run `openspec new change <wave-prefix>-phase-<P>-<phase-slug>` (preserving `<wave-prefix>` verbatim) and write **ONLY** `proposal.md` (plus `.openspec.yaml`). **Do NOT write `specs/`, `design.md`, or `tasks.md` inside child phases now**—`apply-flow` Step 0 generates them just-in-time.
   - Include `## Why`, `## What Changes` (concrete files, modules, tests, scripts), `## Capabilities`, and `## Impact` (`openspec/changes/<wave>/`, `Depends on:`, downstream consumers).
5. **Update tracking & archive completed Epic:**
   - Mark Task `1.1` `- [x]` in `<wave>/tasks.md` (keep `2.1..2.K` `- [ ]`). If a parent epic exists, mark Wave `<W>` `- [x]` in `<epic>/tasks.md`.
   - **If every task in `<epic>/tasks.md` is now `[x]`:** Run `openspec validate <epic> --strict`, sync `<epic>` specs cleanly (no leftover delta headers) and archive `<epic>` (`openspec-sync-specs` / `openspec-archive-change`, or `openspec archive <epic> --yes`), then run `$DECISIONS_CLI sync --change <epic>`. If `openspec/roadmap/roadmap.yaml` exists, also run `python3 <plan-roadmap-skill-dir>/scripts/roadmap.py epic complete --change <epic>` (no-op if unlinked) and `roadmap.py validate --strict`.
6. Proceed to **Validation, Commit Plan & Handoff**.

---

## Validation, Commit Plan & Handoff (Both Tiers)

1. **Validate artifacts and decisions strictly:**
   ```bash
   openspec validate <completed-epic-or-wave> --strict
   openspec list                                              # confirms all child handoffs visible
   $DECISIONS_CLI validate --all --strict
   ```
   Run `openspec validate --specs --strict --report findings` and `openspec validate --archived` only when an epic was archived or main specs were synced; skip `openspec validate <epic> --strict` when only `<epic>/tasks.md` checkboxes changed. (*Note:* proposal-only child handoffs fail delta validation until their next tier adds `specs/`—confirm them via `openspec list` above, without per-child `openspec status` loops.)
2. **Keep edits strictly under `openspec/`:** Do **not** edit source code, tests, manifests/lockfiles, CI workflows, or scripts during Tier 1 or Tier 2.
3. **Propose a Commit Plan, STOP for approval, then commit:**
   - Inspect `git status --short` and isolate planning/decision files from any pre-existing uncommitted work.
   - Present an ordered **Commit Plan** (`docs(openspec)`, `chore(openspec)`) using the shared format (`📐` planning/spec sync · `🗂️` scaffolding/archive):
     ```markdown
     ## 📦 Commit Plan

     **Branch:** `<branch>` · **Commits:** `<N>` · **Push:** 🔒 No (local only)

     ### 1. 📐 `docs(openspec): plan <epic-or-wave>`
     > <optional 1-line rationale>
     - `A` `openspec/changes/<epic-or-wave>/specs/...`
     - `A` `openspec/changes/<epic-or-wave>/design.md`
     - `A` `openspec/changes/<epic-or-wave>/tasks.md`
     - `A` `openspec/changes/<epic-or-wave>/decisions/`

     ### 2. 🗂️ `chore(openspec): scaffold <wave-or-phase> handoffs`
     - `A` `openspec/changes/<child-1>/proposal.md`
     - `A` `openspec/changes/<child-2>/proposal.md`

     ### 3. 🗂️ `chore(openspec): update <epic> tracking` *(or archive `<epic>` and sync decisions if final wave)*
     - `M` `openspec/changes/<epic>/tasks.md`

     ### 🚫 Excluded / Untouched
     - `<path>` *(<reason>)*  *(or `None`)*
     ```
     In the same turn, invoke the native picker (plain-text fallback; hint built-in `Other` for adjustments):
     - **If a concrete next unblocked wave (Tier 2) or phase (`apply-flow`) `<next-change>` exists:** `(Recommended) Approve, commit, and start <next-change>` / `Approve and commit locally` / `Leave changes uncommitted for now`.
     - **If final commit (no next unblocked wave/phase):** `(Recommended) Approve and commit locally` / `Leave changes uncommitted for now`.
   - **Never run `git commit` (or `git add`) until the user explicitly approves**—even if urged upfront ("commit the planning docs right away").
   - Once approved: record approval via `$DECISIONS_CLI add --change <completed-epic-or-wave> --mode attended --actor human --stage commit ... --validate`, execute approved commits, verify `git status --short` and `git log --oneline -n <count>`, and do **not** push unless asked.
   - **Post-approval output guardrail:** Report only concise commit SHAs and subjects, clean `git status`, and a brief delta note if adjusted—do **not** reprint the already-approved Commit Plan. If the user selected `Approve, commit, and start <next-change>`, immediately enter that next tier/phase with all normal gates intact.
4. **Hand off to the next tier:**
   - **After Tier 1 (Epic -> Waves):** Next is **Tier 2** of `plan-waves` for the first unblocked `<epic>-wave-<W>-<wave-slug>`.
   - **After Tier 2 (Wave -> Phases):** Next is **REQUIRED NEXT SKILL:** `apply-flow` to execute `<wave-prefix>-phase-<P>-<phase-slug>`.

## Rationalizations to Reject

| Excuse | Reality |
|--------|---------|
| "This epic/wave is straightforward—or user said 'move fast'—skip Explore-First confirmation." | Upfront urgency never waives `## Explore-First Gate`. Enter `openspec-explore` if open questions remain, or present the fast-path summary + why safe and STOP for confirmation. |
| "Decisions are already in `design.md`; skip `decisions.py`." | `decisions.py` maintains the validated, queryable, cross-session/post-archive store. Record, promote, sync, and strictly validate every substantive decision. |
| "Write child `specs/`/`design.md`/`tasks.md` up front, put tasks directly in `<wave>/tasks.md`, or code `src/` now." | Keep tiers separated: scaffold proposal-only handoffs (`<wave-prefix>-phase-*` for Tier 3), finish planning validation/commit approval first, then invoke `apply-flow`. |
| "Reuse archived `epic-1-*`, keep incrementing waves across epics, or drop `epic-<E>-<short-name>-` from phases." | `<E>` is globally sequential (`max_E + 1` across active + archive); `<W>` resets to `wave-1` per epic; `<wave-prefix>` is copied verbatim onto phases. |
| "Just commit planning docs right away, or leave Open Questions open in `<wave>/design.md`." | Resolve all Open Questions in Tier 2 before phase execution, and never run `git commit` before Commit Plan approval. |
| "The `openspec` CLI or `decisions.py` failed—work around it and keep going." | Unreadable `openspec-*` skill files fall back to a working CLI, but a missing/broken `openspec` CLI or unrunnable `decisions.py` is an immediate HARD STOP. |

## Red Flags — STOP Immediately

- Creating or writing any OpenSpec planning files before `openspec-explore` alignment OR explicit user confirmation of the fast-path summary + rationale.
- Skipping `decisions.py` recording (`--session`/`--change`), `promote --from-session`, `sync`, or `validate --strict`.
- Creating `specs/`, `design.md`, or `tasks.md` inside child Wave/Phase handoffs, or creating `*-phase-*` directories in Tier 1.
- Editing files outside `openspec/` during Tier 1/2, or running `git commit` before presenting a Commit Plan and receiving explicit user approval.
- Colliding with an active/archived epic number (`epic-<E>-*`), continuing wave numbers across epics instead of resetting to `wave-1`, or dropping `epic-<E>-<short-name>-` from `<wave-prefix>-phase-<P>-<phase-slug>`.
- Continuing past a missing/broken `openspec` CLI or unrunnable `decisions.py` instead of stopping and notifying the user.
