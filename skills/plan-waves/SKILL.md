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

Large initiatives execute as a **3-tier, just-in-time OpenSpec cascade** with mandatory decision tracking across every tier (`decisions.py` bundled in the sibling `apply-wave` skill):

```text
+=======================================================================+
| TIER 1 — EPIC PLANNING (plan-waves · Higher tier: Neon High)          |
|  1. Explore Gate: run `openspec-explore`                              |
|     (or if very obvious: brief plan + why skip -> CONFIRM w/ user)    |
|     Record human choices via `decisions.py add --session <id>`        |
|  2. Create Epic -> `decisions.py promote --from-session <id>          |
|     --to-change <epic> --all` -> author `proposal.md`, `specs/`,      |
|     `design.md`, `tasks.md` (`<epic>` = `epic-<E>-<short-name>`)        |
|  3. Scaffold Wave handoffs (`<epic>-wave-<W>-<wave-slug>/proposal.md`)  |
|  4. Validate OpenSpec + `decisions.py validate --strict` ->           |
|     Commit Plan -> STOP for approval -> `decisions.py add` -> Commit  |
+=======================================================================+
                                   |
                                   v
      +-------< Next unblocked Wave (<W>) until all Waves done ---------+
      |                                                                 |
      v                                                                 |
+=======================================================================+
| TIER 2 — WAVE PLANNING (plan-waves · Higher tier: Neon High)          |
|  1. Explore Gate: run `openspec-explore`                              |
|     (or if very obvious: brief plan + why skip -> CONFIRM w/ user)    |
|     Record resolved Open Questions via `decisions.py add --change     |
|     <wave>` (or promote from prior `--session`)                       |
|  2. Author Wave (`specs/`, `design.md`, `tasks.md`)                   |
|  3. Scaffold Phase handoffs                                           |
|     (`<wave-prefix>-phase-<P>-<phase-slug>/proposal.md`)              |
|  4. Tick Wave in Epic `tasks.md` (if last Wave: sync specs, archive   |
|     Epic, and run `decisions.py sync --change <epic>`)                |
|  5. Validate OpenSpec + `decisions.py validate --strict` ->           |
|     Commit Plan -> STOP for approval -> `decisions.py add` -> Commit  |
+=======================================================================+
                                   |                                    |
                                   v                                    |
        +-----< Next Phase (<P>) until all Phases in Wave done -----+   |
        |                                                           |   |
        v                                                           |   |
+=======================================================================+
| TIER 3 — PHASE EXECUTION (apply-wave)                                 |
|  Step 0 [Higher tier: Neon High]: If `isPlanningComplete: false`:     |
|          Explore Gate [Auto-proceed if parent wave settled contracts, |
|          0 open questions, no breaking API/new deps | else STOP ->    |
|          `openspec-explore`] -> promote prior session decisions +     |
|          `decisions.py add` -> author Phase (`specs/`, `design.md`,   |
|          `tasks.md`), validate OpenSpec + decisions strictly          |
|  Step 1 [Lower tier: Hydrogen High / Mid]:                            |
|          Pre-Step 1 Hybrid Execution Plan [Auto-dispatch if valid &   |
|          unambiguous | else STOP -> CONFIRM] -> `decisions.py add`    |
|          (`dispatch`) -> delegate `openspec apply` to lower-tier      |
|          `self` subagent(s) + record micro-decisions + local checks   |
|  Step 2 [Higher tier: Neon High]:                                     |
|          Independent `self` verifier runs `decisions.py validate      |
|          --change <phase> --strict` + audits decisions (loop until    |
|          `VERDICT: PASS`; escalate fix after 2 failed attempts)       |
|  Step 3: Sync specs & archive Phase + `decisions.py sync --change     |
|          <phase>` -> tick Wave `tasks.md` (if last Phase in Wave:     |
|          validate, sync specs/decisions & archive Wave)               |
|  Step 4: Commit Gate [Auto-commit if simple footprint & clean tree -> |
|          `decisions.py add` (`commit`) -> execute commits -> print    |
|          executed Commit Plan + `summary --mode unattended` | else    |
|          STOP -> Commit Plan + unattended digest -> CONFIRM ->        |
|          `decisions.py add` (`commit`) -> execute commits -> concise  |
|          SHA/subject + clean status confirmation (no reprint)]        |
+=======================================================================+
        |                                                           |   |
        +------------------- more Phases in Wave? ------------------+   |
                                   | (Wave archived)                    |
                                   +------ more Waves in Epic? ---------+
                                   | (All Waves & Epic complete)
                                   v
                                 DONE
```

**Core principle:** Plan each tier just-in-time behind the **Explore-First Gate**, record every substantive human and planning decision via `decisions.py`, and scaffold the next tier down as **proposal-only handoffs**. A wave is **unblocked** once the upstream contracts/dependencies it relies on are settled (earlier waves need not be archived unless this wave depends on their implementation). Only create or edit OpenSpec artifacts under `openspec/` during Tier 1 and Tier 2 planning, and never commit Tier 1 or Tier 2 planning changes without user approval of a Commit Plan.

## Naming Contract

Every change across all three tiers follows this exact naming structure:

1. **Tier 1 (Epic):** `epic-<E>-<short-name>`
   - `<E>` is a globally sequential positive integer (`1, 2, 3, ...`) computed across both `openspec/changes/` and `openspec/changes/archive/` (after stripping `YYYY-MM-DD-` date prefixes) as `max_E + 1` (`1` when no `epic-<E>-*` directory exists). Never reuse an active or archived epic number.
   - `<short-name>` is a concise 2–3 word kebab-case slug (e.g., `do-stuff`, `auth-flow`, `billing-core`) containing neither `wave-` nor `phase-` segments.
2. **Tier 2 (Wave):** `epic-<E>-<short-name>-wave-<W>-<wave-slug>`
   - Carries the parent `<epic>` (`epic-<E>-<short-name>`) verbatim as its prefix.
   - `<W>` resets to `1` for every new epic (`1, 2, 3, ...`), regardless of wave numbers in other epics or legacy `wave-<W>-*` changes. When adding follow-up waves to an already-existing epic, inspect active and archived `<epic>-wave-<W>-*` directories and continue at `max_W + 1`.
3. **Tier 3 (Phase):** `<wave-prefix>-phase-<P>-<phase-slug>`
   - `<P>` resets to `1` per wave (`1, 2, 3, ...`).
   - Derive `<wave-prefix>` directly from the existing parent wave directory by stripping its trailing `-<wave-slug>`:
     - If the existing parent wave is `epic-<E>-<short-name>-wave-<W>-<wave-slug>`, `<wave-prefix>` is `epic-<E>-<short-name>-wave-<W>` (carrying the full `epic-<E>-<short-name>-` prefix verbatim).
     - If the existing parent wave has no `epic-<E>-` prefix (`wave-<W>-<wave-slug>`), `<wave-prefix>` is `wave-<W>`.

**Two-epic example (showing per-epic `wave-1` reset and verbatim phase prefixes):**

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

## Explore-First Gate (Mandatory Before Every Plan)

Applies before creating or editing **any** new OpenSpec planning files (`openspec new change`, `proposal.md`, `specs/`, `design.md`, `tasks.md`, or child handoffs) for **every Epic (Tier 1) and Wave (Tier 2)** (Tier 3 Phases follow `apply-wave` Step 0 objective auto-proceed vs. hard-stop rules).

1. **Default (required):** Use `openspec-explore` (`/openspec-explore`, per the OpenSpec Sub-Skill & Availability Policy below) to investigate the codebase, constraints, trade-offs, and open questions interactively with the user before authoring planning files. Explore is complete only once the user has aligned on the resolved questions/decisions (including explicitly accepting your presented options or recommended defaults)—never run a silent same-turn "explore" and immediately write files.
2. **Fast-path exception (ONLY when the plan is genuinely very obvious):** Applies ONLY when contracts, scope, and trade-offs are already settled upstream with **zero substantive unsettled Open Questions**. To use the fast-path, present:
   - A **brief description** of what will be planned/done (key deliverables and wave/phase breakdown), AND
   - **Why** skipping explore mode is safe (citing where contracts/decisions are already settled).
   - **STOP and ask the user to confirm** whether skipping `openspec-explore` is OK.
3. **Never skip `openspec-explore` silently—and upfront urgency does not waive this gate.** An upfront "skip explore / move fast / pick defaults" does NOT satisfy the gate before the user sees your explore options or your fast-path brief description + rationale. If substantive Open Questions remain unsettled, **enter `openspec-explore`** instead of fabricating a fast-path rationale. If the user declines the fast-path or raises questions, enter `openspec-explore`.

## OpenSpec Sub-Skill & Availability Policy

1. **Prefer the `openspec-*` sub-skill first** (`openspec-explore`, `openspec-propose`, `openspec-sync-specs`, `openspec-archive-change`, `openspec-update-change`) whenever its `SKILL.md` is readable.
2. **Unreadable `openspec-*` skill file + working `openspec` CLI (auto-fallback):**
   - If an `openspec-*` `SKILL.md` cannot be read (e.g., permission/symlink boundary error or not installed) **and** `openspec` CLI commands execute cleanly, fall back to the `openspec` CLI directly (`openspec instructions <artifact|archive> --change <name> --json`, `openspec archive <name> --yes`, `openspec validate ... --strict`) while enforcing all inline gates in this skill (read-only Explore-First investigation and interactive alignment before writing files, clean spec syncing with no leftover delta headers, and decision tracking/validation).
   - Record an `unattended` (`actor: agent`) decision via `decisions.py` documenting the CLI fallback (under `--session <session-id>` if no change exists yet, or `--change <name>`).
3. **Missing or broken `openspec` CLI (HARD STOP):**
   - If the `openspec` CLI binary itself is missing, broken, or exits with an unexpected operational failure, **STOP immediately, notify the user**, and wait for explicit direction before continuing. Never silently fake OpenSpec validation, spec syncing, or archiving.

## Decision Tracking Policy (Shared Utility)

Tier 1 and Tier 2 planning MUST record every substantive explore, scope, architecture, and commit decision using the shared zero-dependency Python 3 utility bundled in the sibling `apply-wave` skill:

- Utility path: `skills/apply-wave/scripts/decisions.py` (or `.agents/skills/apply-wave/scripts/decisions.py` / the active global skill install path).
- Let `DECISIONS_CLI="python3 <apply-wave-skill-dir>/scripts/decisions.py"` in the commands below (auto-discovers the nearest `openspec/` root; pass `--openspec-dir <path>` if needed).
- **HARD STOP if `decisions.py` cannot run:** If `python3` is unavailable, `decisions.py` cannot be located, or the utility fails unexpectedly, **STOP immediately, notify the user**, and wait for explicit direction. Never silently omit decision tracking, promotion, syncing, or validation.
- **Mode & actor contract:**
  - Human explore answers, fast-path confirmations, scope decisions, and Commit Plan approvals -> `--mode attended --actor human` (or `--actor joint` when co-designed).
  - Unattended technical/CLI-fallback choices -> `--mode unattended --actor agent`.
- **Standalone decisions outside any epic/wave:** Use `--session <session-id>` during exploratory sessions or `--general` for durable cross-cutting repository decisions.

## Choosing the Entry Point

| Situation | Entry Point |
|-----------|-------------|
| Starting a new large project, multi-component epic, or major version expansion | **Tier 1: Epic -> Waves** |
| Investigating an existing proposal-only `<wave>` (`epic-<E>-<short-name>-wave-<W>-<wave-slug>` or legacy `wave-<W>-<wave-slug>`, with `isPlanningComplete: false`) | **Tier 2: Wave -> Phases** |
| Implementing a scaffolded `<wave-prefix>-phase-<P>-<phase-slug>` | Stop here — use `apply-wave` instead |

---

## Tier 1: Organize an Epic into Waves

1. **Check baseline repo & global epic numbering:**
   ```bash
   git status --short
   openspec list --json
   ```
   Inspect both `openspec/changes/` and `openspec/changes/archive/` (stripping `YYYY-MM-DD-` date prefixes) for `epic-<E>-*` directories to find the highest existing epic number `max_E`. Name the new Tier 1 epic `epic-<max_E+1>-<short-name>` (`epic-1-<short-name>` when none exist), keeping `<short-name>` to 2–3 concise kebab-case words containing neither `wave-` nor `phase-`. Never reuse an active or archived epic number, and reset Tier 2 wave numbering `<W>` to `1` for this new epic (`<epic>-wave-1-<wave-slug>`, `<epic>-wave-2-<wave-slug>`). If extending an already-existing `<epic>` with follow-up waves, inspect active and archived `<epic>-wave-<W>-*` directories and start at `max_W + 1`.
2. **Run the Explore-First Gate & record session decisions:**
   - Execute the **Explore-First Gate** (`openspec-explore`, or if very obvious: present a brief summary of the epic scope/waves + why skipping explore is OK and **STOP for user confirmation**).
   - Partition scope explicitly into **In-Scope**, **Deferred (with explicit extension seams)**, **Dropped**, and **Deferred Technical Decisions** (delegated to an early wave rather than guessed prematurely).
   - Resolve major scope or product questions during explore (or confirm recommended defaults alongside the fast-path confirmation).
   - Because `<epic>` (`epic-<E>-<short-name>`) has not been scaffolded yet, record every resolved human or joint decision in a dedicated planning session:
     ```bash
     $DECISIONS_CLI add --session <epic>-explore \
       --title "<concise decision title>" \
       --mode attended --actor human --stage explore \
       --choice "<what was chosen>" \
       --why "<rationale>"
     ```
3. **Create the root Epic OpenSpec change & promote session decisions** (`openspec new change <epic>`):
   - Immediately promote the session explore decisions into the newly scaffolded epic change:
     ```bash
     $DECISIONS_CLI promote --from-session <epic>-explore --to-change <epic> --all
     ```
   - Record any additional epic architecture or decomposition decisions directly on `--change <epic>` (`--stage planning`).
   - Generate all 4 artifacts following `openspec instructions <artifact> --change <epic> --json`:
     - `proposal.md`: motivation, scope triage, new capability `<epic-cap>`, and the 3-tier Wave-to-Phase cascade summary.
     - `specs/<epic-cap>/spec.md`: normative cross-cutting contracts, host/system boundaries, scope partitions, and a requirement codifying the `<epic>-wave-<W>-*` -> `<epic>-wave-<W>-phase-<P>-*` convention.
     - `design.md`: architecture diagram/boundaries, numbered Decisions with Rationale & Alternatives Considered, dependency-ordered Wave Decomposition (`<epic>-wave-<W>-<wave-slug>`), Risks/Trade-offs, and Open Questions deferred to specific waves.
     - `tasks.md`:
       - `## 1. Wave Investigation Handoff Scaffolding` (`- [ ] 1.1` scaffold all wave handoffs + verify in `openspec list --json`).
       - `## 2. Wave Investigations and Phase Decomposition` (`- [ ] 2.1..2.N`, one tracked task per `<epic>-wave-<W>-<wave-slug>` naming its scope, phase scaffolding output, and `openspec validate <wave> --strict` check).
       - `## Workflow follow-up`: execute generated phases via `apply-wave`; archive `<epic>` (and sync its decisions) once all wave investigations complete.
4. **Scaffold Tier 2 Wave handoffs (proposal-only):**
   - For each wave, run `openspec new change <epic>-wave-<W>-<wave-slug>` (starting at `W = 1` for a new epic, or `max_W + 1` when extending an existing epic) and write **ONLY** `proposal.md` (alongside `.openspec.yaml`).
   - **Do NOT create `specs/`, `design.md`, `tasks.md`, or any `*-phase-*` directories yet.**
   - Every Wave handoff `proposal.md` MUST include:
     - `## Why`
     - `## What Changes` (investigation scope + `Handoff Output:` naming `<epic>-wave-<W>-phase-<P>-<phase-slug>`)
     - `## Capabilities` (`### New Capabilities` / `### Modified Capabilities`)
     - `## Impact` (Parent epic reference `openspec/changes/<epic>/`, `Depends on:`, `Consumed by:`, and numbered **Open Questions to Investigate**)
5. Mark Task `1.1` as `- [x]` in `openspec/changes/<epic>/tasks.md`, then proceed to **Validation, Commit Plan & Handoff**.

---

## Tier 2: Investigate a Wave & Decompose into Phases

Let `<wave>` be the existing wave change directory (`epic-<E>-<short-name>-wave-<W>-<wave-slug>` or legacy `wave-<W>-<wave-slug>`), and derive `<wave-prefix>` directly from `<wave>` by stripping the trailing `-<wave-slug>` (`epic-<E>-<short-name>-wave-<W>` for epic-scoped waves, or `wave-<W>` if `<wave>` has no `epic-<E>-` prefix).

1. **Inspect baseline state & upstream context:**
   ```bash
   git status --short
   openspec status --change <wave> --json
   ```
   Read `openspec/changes/<wave>/proposal.md`, the parent epic (`openspec/changes/<epic>/{design.md,specs/,decisions/}` when an epic parent exists), any investigated upstream waves (`openspec/changes/<epic>-wave-*/` or legacy `wave-*/`), and any synced specs (`openspec/specs/`) or durable decisions (`openspec/decisions/`) that constrain this wave.
2. **Run the Explore-First Gate & resolve every Open Question in `proposal.md`:**
   - Execute the **Explore-First Gate**: if `proposal.md` has unsettled Open Questions (the common case for Tier 2), **enter `openspec-explore`** to investigate the codebase and align with the user on every open question (you may present crisp options + recommended defaults inside explore so the user can align in one turn). Use the fast-path (brief wave/phase plan + why skipping explore is safe -> **STOP and confirm**) ONLY when every contract and question is already settled upstream.
   - If any prior decisions were recorded in a session (`openspec/decisions/_sessions/<session-id>/`), promote them into this wave:
     ```bash
     $DECISIONS_CLI promote --from-session <session-id> --to-change <wave> --all
     ```
   - Record every resolved Open Question and planning decision via `decisions.py` (`--change <wave>`, `--mode attended --actor human` or `joint`, `--stage explore` or `planning`) AND summarize numbered Decisions (with Rationale and Alternatives Considered) in `design.md`, leaving zero unresolved `Open Questions` in `design.md` (keep the handoff `proposal.md` intact as historical input).
3. **Complete the Wave's planning artifacts** (using `openspec instructions <artifact> --change <wave> --json`):
   - `specs/<wave-cap>/spec.md`: normative requirements (`SHALL`/`MUST`) and `WHEN`/`THEN` scenarios covering the wave's capabilities and atomic phase decomposition.
   - `design.md`: Context, Goals/Non-Goals, numbered Decisions (including a dedicated **Atomic Phase Decomposition** decision mapping `<wave-prefix>` -> `<wave-prefix>-phase-1-<phase-slug>` .. `<wave-prefix>-phase-K-<phase-slug>`), and Risks/Trade-offs.
   - `tasks.md`:
     - `## 1. Wave <W> Phase Handoff Scaffolding` (`- [ ] 1.1` scaffold all `<wave-prefix>-phase-*` handoff proposals + verify in `openspec list --json`).
     - `## 2. Phase Planning and Execution Tracking` (`- [ ] 2.1..2.K`, one tracked task per `<wave-prefix>-phase-<P>-<phase-slug>` with concrete verification commands).
     - `## Workflow follow-up`: execute phases sequentially (or per dependency order) via `apply-wave`, then sync `<wave-cap>` specs, sync wave decisions, and archive `<wave>` once all phases complete.
4. **Scaffold Tier 3 Phase handoffs (proposal-only):**
   - Split work into **small, cohesive, independently testable phases** (typically 2–4 phases; even a focused wave gets at least one `<wave-prefix>-phase-1-<phase-slug>` child change so `apply-wave` works uniformly without bypassing the cascade).
   - For each phase, run `openspec new change <wave-prefix>-phase-<P>-<phase-slug>` (carrying the full `<wave-prefix>` verbatim from `<wave>`) and write **ONLY** `proposal.md` (alongside `.openspec.yaml`).
   - **Do NOT write `specs/`, `design.md`, or `tasks.md` inside child phases now**—`apply-wave` Step 0 generates them just-in-time against the actual codebase state.
   - Every Phase handoff `proposal.md` MUST include:
     - `## Why`
     - `## What Changes` (concrete files, modules, tests, and scripts to deliver)
     - `## Capabilities`
     - `## Impact` (Parent wave reference `openspec/changes/<wave>/`, `Depends on:`, downstream consumers)
5. **Update tracking checklists & archive completed Epic:**
   - Mark Task `1.1` as `- [x]` in `openspec/changes/<wave>/tasks.md` (leaving Phase tasks `2.1..2.K` as `- [ ]`).
   - If a parent epic exists, mark Wave `<W>`'s investigation task as `- [x]` in `openspec/changes/<epic>/tasks.md`.
   - **If every task in `<epic>/tasks.md` is now `[x]`** (final wave investigation complete):
     - Run `openspec validate <epic> --strict` and `$DECISIONS_CLI validate --change <epic> --strict`.
     - Sync `<epic>`'s specs and archive `<epic>` (using `openspec-sync-specs` / `openspec-archive-change`, or `openspec archive <epic> --yes`), confirming `openspec/specs/<epic-cap>/spec.md` is clean with no duplicate or leftover delta headers.
     - Sync `<epic>`'s decisions into durable `openspec/decisions/<epic>/`:
       ```bash
       $DECISIONS_CLI sync --change <epic>
       ```
6. Proceed to **Validation, Commit Plan & Handoff**.

---

## Validation, Commit Plan & Handoff (Both Tiers)

1. **Validate completed artifacts and decisions strictly:**
   ```bash
   openspec validate <completed-epic-or-wave> --strict
   openspec status --change <completed-epic-or-wave> --json   # confirm isPlanningComplete: true
   openspec list --json                                       # confirm all child handoffs appear
   openspec validate --specs --strict
   $DECISIONS_CLI validate --change <completed-epic-or-wave> --strict
   $DECISIONS_CLI validate --all --strict
   ```
   If the parent epic was updated (and not archived), also run `openspec validate <epic> --strict`. If the parent epic was archived, also run `openspec validate --archived`.
   *Note:* Do **not** expect `openspec validate <proposal-only-handoff>` to exit `0`—proposal-only handoffs fail delta validation (`"No deltas found"`) until their next tier adds `specs/`. Verify handoffs with `openspec status --change <child> --json` (confirm `proposal` artifact has `status: "done"` and `isPlanningComplete: false`) and `openspec list --json`.
2. **Keep edits strictly under `openspec/`:** Do **not** edit application source code, tests, manifests/lockfiles (e.g., `package.json`, `Cargo.toml`, `pyproject.toml`, `go.mod`), CI workflows, or scripts during Tier 1 or Tier 2 planning.
3. **Propose a Commit Plan, STOP for approval, then commit:**
   - Inspect `git status --short` and keep new planning files (including `openspec/changes/<epic-or-wave>/decisions/` and any synced `openspec/decisions/<epic>/`) strictly isolated from any pre-existing uncommitted work.
   - Present an ordered atomic **Commit Plan** using **Conventional Commits** (`docs(openspec)`, `chore(openspec)`) with the exact shared visual format (`📐` planning/spec sync · `🗂️` scaffolding/archive):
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

     ---
     👉 Reply **`approve`** to execute these commits in order, or tell me what to adjust.
     ```
   - **Never run `git add` or `git commit` until the user explicitly approves**—even if urged upfront ("commit the planning docs right away").
   - Once approved: record the human Commit Plan approval via `$DECISIONS_CLI add --change <completed-epic-or-wave> --mode attended --actor human --stage commit ...`, re-run `$DECISIONS_CLI validate --change <completed-epic-or-wave> --strict`, execute the approved commits in order, verify `git status --short` and `git log --oneline -n <count>`, and do **not** run `git push` unless explicitly asked.
   - **Post-approval output guardrail:** Report only a concise commit confirmation (executed commit SHAs and subjects, clean working tree status, and a brief delta note only if the user requested adjustments)—do **not** reprint the already-approved Commit Plan.
4. **Hand off to the next tier:**
   - **After Tier 1 (Epic -> Waves):** Next step is **Tier 2** of `plan-waves` to investigate the first unblocked `<epic>-wave-<W>-<wave-slug>`.
   - **After Tier 2 (Wave -> Phases):** Next step is **REQUIRED NEXT SKILL:** `apply-wave` to implement the scaffolded `<wave-prefix>-phase-<P>-<phase-slug>` changes.

## Rationalizations to Reject

| Excuse | Reality |
|--------|---------|
| "This epic/wave is straightforward—skip `/openspec-explore` and go straight to writing `specs/` and `design.md`." | Even when obvious, present a brief description + why skipping explore is safe and get explicit user confirmation first. |
| "The user said 'skip ceremony / move fast / pick defaults', so I don't need to confirm skipping explore mode." | Upfront urgency does not waive the Explore-First Gate. Enter `openspec-explore` if open questions remain (offering crisp recommended defaults), or if truly obvious, summarize the brief plan + rationale and confirm skipping explore first. |
| "We already wrote decisions in `design.md`, so skip recording them in `decisions.py`." | `design.md` summarizes architecture, while `decisions.py` maintains the validated, queryable, schema-independent decision store across sessions, changes, and post-archive handoffs. Always record and strictly validate via `decisions.py`. |
| "Write all wave/phase `specs/`, `design.md`, and `tasks.md` up front so the whole roadmap is detailed." | Speculative downstream specs drift before upstream code exists. Scaffold the next tier down as `proposal.md` handoffs only. |
| "This wave is small—put implementation tasks directly in `<wave>/tasks.md` and skip `<wave-prefix>-phase-*`." | Collapsing Tier 2 and Tier 3 breaks `apply-wave` and the 3-tier spec contract. Create atomic `<wave-prefix>-phase-*` handoffs. |
| "Let's start writing `src/` code right after scaffolding the phase handoffs in the same pass." | Keep planning and implementation cleanly separated. Finish validation/commit approval for planning, then invoke `apply-wave`. |
| "Legacy `wave-3` or `epic-1-auth-wave-2` exists, so the new epic's waves must keep incrementing (`wave-4-*` or `wave-3-*`)." | Wave numbers scope inside each epic starting at `wave-1`. Inspect active and archived `epic-<E>-*` directories to pick the next global `<epic>`, then start its waves at `<epic>-wave-1-<wave-slug>`. |
| "Keep folder names short—drop `epic-<E>-<short-name>-` from Tier 3 phase directories (`wave-1-phase-1-*` or `epic-<E>-wave-1-phase-1-*`)." | Dropping or truncating `<epic>` splits phases from their epic in directory listings and breaks `apply-wave` parent resolution. Keep `<short-name>` concise (2–3 words) at Tier 1 and derive `<wave-prefix>` verbatim from `<wave>`. |
| "`epic-1-*` was already archived, so start the new epic at `epic-1-*` again." | Epic numbers `<E>` are globally sequential across both `openspec/changes/` and `openspec/changes/archive/` (stripping `YYYY-MM-DD-`). Always pick `max_E + 1`. |
| "Just commit the planning docs right away to save a turn." | Never run `git commit` for Tier 1 or Tier 2 planning before the user sees and approves the Commit Plan. |
| "Leave Open Questions unanswered in `<wave>/design.md` for later." | Tier 2 exists specifically to resolve the wave's open questions before phase implementation begins. |
| "The `openspec` CLI or `decisions.py` isn't working, so I'll work around it and keep going." | Unreadable `openspec-*` skill files can fall back to a working `openspec` CLI (with an unattended decision recorded), but a missing/broken `openspec` CLI or unrunnable `decisions.py` is an immediate hard stop. |

## Red Flags — STOP Immediately

- Creating or writing any OpenSpec planning files (`openspec new change`, `proposal.md`, `specs/`, `design.md`, `tasks.md`, or child handoffs) before `openspec-explore` completes with user alignment OR explicit user confirmation of the fast-path brief plan + rationale.
- Skipping `decisions.py` recording (`--session` / `--change`), session `promote`, archive `sync`, or `validate --strict` during Tier 1 or Tier 2 planning.
- Creating `specs/`, `design.md`, or `tasks.md` inside newly scaffolded child Wave or Phase handoffs.
- Creating `*-phase-*` directories during Tier 1 Epic planning.
- Editing any file outside `openspec/` during Tier 1 or Tier 2 planning.
- Running `git commit` before presenting a Commit Plan and receiving explicit user approval.
- Colliding with an existing active or archived epic number (`epic-<E>-*`) or continuing wave numbers across different epics instead of resetting to `wave-1` per epic.
- Dropping or abbreviating `epic-<E>-<short-name>-` when scaffolding Tier 3 `<wave-prefix>-phase-<P>-<phase-slug>` directories.
- Continuing past a missing/broken `openspec` CLI or an unrunnable `decisions.py` utility instead of stopping immediately and notifying the user.
