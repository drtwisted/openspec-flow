---
name: apply-wave
description: >-
  Use when implementing, verifying, archiving, or wrapping up any wave phase
  OpenSpec change (epic-<E>-...-wave-<W>-phase-<P>-* or legacy
  wave-<W>-phase-<P>-*), or when tempted to skip independent verification,
  auto-proceed past unsettled ambiguity, or auto-commit non-simple changes.
---

# Apply Wave

## Overview

OpenSpec wave workflows execute large initiatives in **epics** (`epic-<E>-<short-name>`, e.g., `epic-1-do-stuff`), broken down into **waves** (`<epic>-wave-<W>-<wave-slug>`, e.g., `epic-1-do-stuff-wave-1-do-this`, or legacy unprefixed `wave-<W>-<wave-slug>`), whose tasks are **phases** (`<wave-prefix>-phase-<P>-<phase-slug>`, e.g., `epic-1-do-stuff-wave-1-phase-1-setup`, or legacy `wave-<W>-phase-<P>-<phase-slug>`).

Follow this exact sequence for every phase. **Violating the letter of these gates is violating their spirit.** Routine phases with settled upstream contracts and simple footprints auto-proceed without unnecessary interruptions, while ambiguity, risk, or non-simple footprints trigger unambiguous hard stops.

```text
Step 0: If planning incomplete -> Explore Gate [Auto-proceed if parent wave settled all contracts, 0 open questions, no breaking API/new deps | else STOP -> `openspec-explore`] -> promote prior session decisions + `decisions.py add` -> plan & validate phase (Higher tier: Neon High)
  -> Pre-Step 1: Hybrid Execution Plan [Auto-dispatch if `tasks.md` strictly valid, unambiguous disjoint/single split, no unrequested tier overrides | else STOP -> CONFIRM w/ user] -> `decisions.py add` (`dispatch`)
  -> Step 1: Delegate `openspec apply` to lower-tier `self` subagent(s) (Hydrogen High; Mid for trivial tasks) + record substantive micro-decisions — no git commits
  -> Step 2: Independent higher-tier `self` verifier (Neon High) — runs `decisions.py validate --change <phase> --strict` + audits decisions — loop until `VERDICT: PASS` with 0 gaps (escalate fixes to higher tier after 2 failed lower-tier attempts)
  -> Step 3: Sync specs & archive phase + `decisions.py sync --change <phase>` + update parent wave (and archive/sync parent if final phase) + `decisions.py validate --all --strict`
  -> Step 4: Commit Gate [Auto-commit local-only if simple footprint & clean tree -> `decisions.py add` (`commit`) -> execute commits -> print executed Commit Plan (w/ SHAs) + `decisions.py summary --change <phase> --mode unattended --markdown` | else STOP -> formatted Commit Plan + unattended digest -> CONFIRM -> `decisions.py add` (`commit`) -> execute commits -> concise SHA/subject + clean status confirmation (no reprint)]
```

## Model Tier Policy

| Role | Target Model & Effort | `invoke_subagent` Tier Mapping | Notes |
|------|-----------------------|--------------------------------|-------|
| **Orchestrator & Planning** (Step 0, Step 3, Step 4) | **Neon** (High effort) | Current higher-tier session / `pro` | Keeps specs, designs, and orchestration at highest reasoning tier |
| **Implementation** (Step 1 `openspec apply`, Step 2 fixes) | **Hydrogen** (High effort) | `flash` | Default for phase implementation; escalate to higher tier (`inherit`/`pro` · Neon High) after 2 failed attempts on the same gap |
| **Simple / Boilerplate Implementation** | **Hydrogen** (Mid effort) | `flash_lite` (or `flash`) | Only for trivial/mechanical tasks (fixture scaffolding, simple docs/config edits) |
| **Independent Verification** (Step 2 audit) | **Neon** (High effort) | `inherit` (or `pro`) | Fresh `self` subagent that did NOT write the code |

*Dispatch note:* `invoke_subagent` exposes abstract tier enums (`pro` / `inherit` / `flash` / `flash_lite`) rather than exact model/effort IDs. If the session is running an explicit `/swarm`, pin exact model names via `swarm(action: "models")` / `swarm(action: "add", model: ...)`. Always state the exact dispatch mechanism and model tier/effort in the Execution Plan.

## OpenSpec Sub-Skill & Availability Policy

1. **Prefer the `openspec-*` sub-skill first** (`openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-sync-specs`, `openspec-archive-change`, `openspec-update-change`) whenever its `SKILL.md` is readable.
2. **Unreadable `openspec-*` skill file + working `openspec` CLI (auto-fallback):**
   - If an `openspec-*` `SKILL.md` cannot be read (e.g., permission/symlink boundary error or not installed) **and** `openspec` CLI commands execute cleanly, **automatically fall back** to the `openspec` CLI directly (`openspec instructions <artifact|apply|archive> --change <phase> --json`, `openspec archive <phase> --yes`, `openspec validate ... --strict`) without stopping for user confirmation.
   - Record an `unattended` (`actor: agent`) decision via `decisions.py add --change <phase> --mode unattended --actor agent --stage <stage>` documenting which `openspec-*` skill could not be read and that the working `openspec` CLI fallback is active.
   - Enforce all inline gates in this skill (Explore-First Gate, strict spec-sync cleanliness with no leftover delta headers, decision tracking/validation, and Step 2 verification).
   - Explicitly notify Step 1 implementer subagent(s) of the CLI fallback so they follow `openspec instructions apply --change <phase> --json` directly instead of stalling on unreadable skill files.
3. **Missing or broken `openspec` CLI (HARD STOP):**
   - If the `openspec` CLI binary itself is missing, broken, or exits with an unexpected operational failure, **STOP immediately, notify the user**, and wait for explicit direction before continuing. Never silently fake OpenSpec validation, spec syncing, or archiving.

## Decision Tracking Policy (Mandatory Across All Steps)

Every substantive decision—both **`attended`** (`actor: human` or `joint`) and **`unattended`** (`actor: agent`)—MUST be recorded using the bundled zero-dependency Python 3 utility (`python3 scripts/decisions.py`) located beside this skill (`<skill-dir>/scripts/decisions.py`, e.g., `skills/apply-wave/scripts/decisions.py`, `.agents/skills/apply-wave/scripts/decisions.py`, or the active global skill install path).

Let `DECISIONS_CLI="python3 <skill-dir>/scripts/decisions.py"` in the commands below (auto-discovers the nearest `openspec/` root; pass `--openspec-dir <path>` if needed).

1. **HARD STOP if `decisions.py` cannot run:** If `python3` is unavailable, `decisions.py` cannot be located, or the utility fails unexpectedly, **STOP immediately, notify the user**, and wait for explicit direction. Never silently skip decision recording, syncing, or validation.
2. **Mode & actor contract:**
   - Human answers, overrides, approvals, descopes, and substantive user directives -> `--mode attended --actor human` (or `--actor joint` when co-designed).
   - Autonomous gate progressions, CLI fallbacks, and agent implementation/commit choices -> `--mode unattended --actor agent`.
3. **Scopes & lifecycle:**
   - Active phase staging: `--change <phase>` writes to `openspec/changes/<phase>/decisions/`.
   - Post-archive durable store: after Step 3 archive/sync, `--change <phase>` automatically writes to `openspec/decisions/<phase>/`.
   - Prior outside-of-change explore sessions: `--session <session-id>` (`openspec/decisions/_sessions/<session-id>/`), promoted into the phase via `promote`.
   - Standalone repository-wide choices outside changes: `--general` (`openspec/decisions/_general/`).
4. **Concurrency hygiene:** When running parallel Step 1 implementer subagents, avoid concurrent `decisions.py add` calls on the same scope—have subagents report substantive micro-decisions back to the orchestrator (or serialize recording) so sequential `D-NNN` IDs never race.

## Step 0: Resolve Phase & Complete Missing Planning Artifacts

1. Identify the target phase change (`<wave-prefix>-phase-<P>-<phase-slug>`) and derive `<wave-prefix>` directly from the phase name by stripping `-phase-<P>-<phase-slug>` (`epic-<E>-<short-name>-wave-<W>` for epic-scoped phases such as `epic-2-do-stuff-wave-1-phase-1-setup`, or legacy `wave-<W>` when the phase has no `epic-<E>-` prefix such as `wave-4-phase-1-setup`). Resolve the parent wave change matching `<wave-prefix>-<wave-slug>` under `openspec/changes/` (excluding `*-phase-*` directories—e.g., `epic-2-do-stuff-wave-1-*` or legacy `wave-4-*`). If the parent wave has not yet been investigated and decomposed into `<wave-prefix>-phase-*` handoffs, run **REQUIRED PRECEDING SKILL:** `plan-waves` first. Confirm any `Depends on:` prerequisite phases in `openspec/changes/<parent-wave>/tasks.md` are `[x]`.
2. Check baseline workspace and planning status:
   ```bash
   git status --short
   openspec status --change <phase> --json
   ```
   Note any pre-existing uncommitted files so Steps 2 and 4 keep them isolated from phase changes.
3. **If `isPlanningComplete` is `false`** (e.g., handoff `proposal.md` only):
   - **Promote prior session decisions (if any):** If explore decisions for this phase were recorded earlier in an outside-of-change session (`openspec/decisions/_sessions/<session-id>/`), promote them into the phase now:
     ```bash
     $DECISIONS_CLI promote --from-session <session-id> --to-change <phase> --all
     ```
   - **Explore-First Gate (Objective Auto-Proceed vs. Mandatory Stop):**
     - **Auto-proceed (unattended)** ONLY when **ALL** of the following hold:
       1. The parent wave's `design.md` and `specs/` already settle all contracts, interfaces/types, and target file scope for this phase.
       2. Zero unsettled open questions remain for this phase.
       3. No breaking public API, protocol, or scope change is being introduced.
       4. No new external dependencies are being introduced.
       - Record the auto-proceed decision before authoring planning files:
         ```bash
         $DECISIONS_CLI add --change <phase> \
           --title "Auto-proceed Step 0 planning for <phase>" \
           --mode unattended --actor agent --stage planning \
           --choice "Proceed directly to phase specs, design, and tasks without interactive explore" \
           --why "Parent wave design.md and specs settle all contracts and file scope with 0 open questions and no breaking API or new dependencies"
         ```
     - **HARD STOP -> Interactive `openspec-explore`** whenever **ANY** of the following hold:
       - Any unsettled open question or conflicting upstream contract exists.
       - The phase introduces a new external dependency.
       - The phase introduces a breaking public API, schema, or scope change.
       - Upstream file scope or interface contracts are ambiguous or missing.
       - Run `openspec-explore` (`/openspec-explore`, per the OpenSpec Sub-Skill & Availability Policy) to investigate the codebase and align interactively with the user before authoring planning files.
       - Record **every** resolved human decision via `$DECISIONS_CLI add --change <phase> --mode attended --actor human --stage explore ...` (or `--actor joint`) before authoring planning files.
     - **Never fabricate an auto-proceed rationale when ambiguity exists.** Upfront urgency ("skip explore / move fast") never overrides a hard-stop trigger.
   - Once auto-proceed criteria are verified and recorded (or interactive `openspec-explore` completes with user alignment and recorded decisions): generate the missing planning artifacts (`specs/`, `design.md`, `tasks.md`) using `openspec-propose` or `openspec instructions <artifact> --change <phase> --json`, grounded in the parent wave's `design.md` and `specs/`, run `openspec validate <phase> --strict` and `$DECISIONS_CLI validate --change <phase> --strict`, and proceed to Pre-Step 1.
4. **If `isPlanningComplete` is `true`**: run `openspec validate <phase> --strict` (and `$DECISIONS_CLI validate --change <phase> --strict` if decisions exist; promote any prior session explore decisions first), then proceed to Pre-Step 1.

## Step 1: Resolve Execution Plan & Delegate `openspec apply`

1. **Pre-Step 1 Hybrid Execution Plan (Deterministic Auto-Dispatch vs. Mandatory Stop):**
   - **Deterministic Hybrid Rule:**
     - `<= 5` sequential tasks -> dispatch **1** lower-tier `self` implementer (`Hydrogen High` / `flash`; or `Hydrogen Mid` / `flash_lite` only for trivial/mechanical tasks).
     - `> 5` tasks or cleanly independent parallel tracks -> split into parallel task-group lower-tier `self` subagents with strictly disjoint file scopes (the orchestrator ticks `tasks.md` after each subagent completes to prevent write conflicts).
   - **Auto-dispatch (unattended)** ONLY when **ALL** of the following hold:
     1. `tasks.md` passed `openspec validate <phase> --strict`.
     2. Task dependencies and file scopes are unambiguous (either single sequential implementer or strictly disjoint parallel tracks with zero overlapping files).
     3. No non-default model tier overrides (not already requested by the user) are required.
     - Record the dispatch decision before launching Step 1:
       ```bash
       $DECISIONS_CLI add --change <phase> \
         --title "Hybrid Step 1 dispatch for <phase>" \
         --mode unattended --actor agent --stage dispatch \
         --choice "<single flash implementer | N parallel flash subagents with disjoint scopes>" \
         --why "tasks.md is strictly valid with unambiguous dependencies and default model tiers"
       ```
   - **HARD STOP -> Present Execution Plan and wait for user confirmation** whenever **ANY** of the following hold:
     - Parallel tracks share overlapping files or have ambiguous ordering/dependencies.
     - Non-default model tier overrides are needed and were not requested by the user.
     - The user explicitly asked to review the Execution Plan before dispatch.
     - When stopping, include the chosen split, exact `tasks.md` task IDs per subagent, dispatch mechanism, and model tier/effort per role. Record the user-confirmed or adjusted plan as `--mode attended --actor human --stage dispatch` (or `--actor joint`) before dispatching Step 1.
2. **Dispatch lower-tier `self` implementer subagent(s)** (`invoke_subagent`, `TypeName: "self"`, `Model: "flash"` — or `"flash_lite"` for trivial/boilerplate tasks; or exact `Hydrogen` model under `/swarm`):
   - Instruct each implementer to use `openspec-apply-change` for `<phase>` (or follow `openspec instructions apply --change <phase> --json` directly when the CLI fallback is active; if the `openspec` CLI itself fails, stop and report back to the orchestrator immediately).
   - Implement assigned tasks in `openspec/changes/<phase>/tasks.md`, marking each `- [x]` only after its concrete verification passes (in parallel mode, leave `tasks.md` edits to the orchestrator to avoid conflicts).
   - Record substantive implementation micro-decisions via `$DECISIONS_CLI add --change <phase> --mode unattended --actor agent --stage implementation ...` (in parallel mode, report them to the orchestrator to record sequentially so IDs never race). Record any user directive received mid-implementation as `--mode attended --actor human --stage implementation`.
   - Run all project-appropriate local quality and phase verification gates (e.g., repository formatter, linter, typechecker, full test suite such as `cargo test`, `npm test`, `pytest`, or `go test`, phase-specific checks/scripts, `openspec validate <phase> --strict`, and `$DECISIONS_CLI validate --change <phase> --strict`).
   - **Do NOT run `git commit`.** Keep all changes uncommitted in the working tree until Step 4.
3. **Escalation rule:** If a lower-tier implementer gets stuck or fails Step 2 twice on the same gap, escalate that specific task/fix to the higher-tier model (`inherit` / `pro` · `Neon High`).

## Step 2: Independent Task-Completion Verification (Hard Gate)

Self-review, green test runs, and time/fatigue urgency never substitute for Step 2.

1. Dispatch a **fresh, independent higher-tier `self` subagent** (`invoke_subagent`, `TypeName: "self"`, `Model: "inherit"` or `"pro"` — target: `Neon High`) that did NOT implement the phase, instructing it not to edit repository source or spec files (only inspect and run verification commands — avoid read-only `research` when build/test tools require write access to build caches or temp artifacts).
2. Give the verifier:
   - Paths to `openspec/changes/<phase>/{proposal.md,design.md,tasks.md,specs/,decisions/}` and the phase's entry in `openspec/changes/<parent-wave>/tasks.md`.
   - Explicit instruction to inspect the actual workspace (`git status --short`, `git diff`, and untracked files) and **freshly run** every verification command instead of trusting the implementer's summary, including:
     - `$DECISIONS_CLI validate --change <phase> --strict`
     - Auditing decision tracking completeness to confirm key planning, dispatch, implementation, and human decisions are recorded in `openspec/changes/<phase>/decisions/`.
   - Required response contract:
     1. Per-task `PASS`/`FAIL` audit table covering every task in `tasks.md` and every requirement in `specs/`.
     2. Decision tracking audit result (`decisions.py validate --change <phase> --strict` exit code + completeness check).
     3. Exact verification commands run and their observed exit codes/results.
     4. Concrete list of any gaps, missing tests, missing decisions, or spec drift.
     5. Final line: `VERDICT: PASS` (zero gaps) or `VERDICT: FAIL`.
3. **If `VERDICT: FAIL`**: delegate fixes for every verified gap to a lower-tier `self` subagent (escalating to higher-tier `Neon High` / `inherit` after 2 failed attempts on the same gap), re-run checks, and **dispatch a fresh independent higher-tier `self` verifier** to re-audit the final state (full suite, not delta-only) until it returns `VERDICT: PASS` with zero gaps. Never unilaterally descope a failing task—only descope with explicit user confirmation via `openspec-update-change` (updating parent wave specs/tasks if affected), recording the human descope decision via `$DECISIONS_CLI add --change <phase> --mode attended --actor human --stage verification ...`, re-validating strictly, and re-verifying independently.
4. Never enter Step 3 until a fresh independent verifier returns `VERDICT: PASS` on the final state of the files. If any code or spec file is edited after Step 2, re-run Step 2 before archiving or committing.

## Step 3: Sync Specs, Archive Phase & Update Parent Wave

Enter Step 3 **only after** Step 2 returns `VERDICT: PASS`.

1. **Sync and archive the phase** (using `openspec-sync-specs` / `openspec-archive-change`, or `openspec archive <phase> --yes`):
   - Confirm `openspec/specs/<capability>/spec.md` is cleanly synced with no leftover delta headers.
   - Confirm `openspec/changes/<phase>/` moved under `openspec/changes/archive/YYYY-MM-DD-<phase>/`.
   - Sync staged/archived phase decisions into the durable decision store:
     ```bash
     $DECISIONS_CLI sync --change <phase>
     ```
     Confirm `openspec/decisions/<phase>/` contains the synced decision records and updated `INDEX.md`.
2. **Update the parent wave**:
   - Edit `openspec/changes/<parent-wave>/tasks.md` to mark this phase's task `- [x]`.
3. **If every task in `openspec/changes/<parent-wave>/tasks.md` is now `[x]`** (final phase of the wave):
   - Run `openspec validate <parent-wave> --strict`.
   - Sync `<parent-wave>`'s delta specs and archive `<parent-wave>` as well.
   - Sync `<parent-wave>`'s decisions into the durable store:
     ```bash
     $DECISIONS_CLI sync --change <parent-wave>
     ```
4. **Verify post-archive OpenSpec & decision state**:
   ```bash
   openspec validate --specs --strict
   openspec validate --archived
   openspec list --json
   $DECISIONS_CLI validate --all --strict
   ```
5. **Still do NOT run `git commit`.**

## Step 4: Commit Plan Gate (Simple Auto-Commit vs. Mandatory Approval)

1. Inspect the full set of uncommitted changes (`git status --short` and `git diff --stat`), covering implementation, tests, phase archive, synced decisions (`openspec/decisions/<phase>/`), parent wave update/archive, and synced main specs.
2. Build an ordered **Commit Plan** using **Conventional Commits** (`feat`, `fix`, `test`, `refactor`, `ci`, `chore`, `docs`):
   - Ordering:
     1. Logical implementation, test, and tooling commits.
     2. **Non-final phase**: phase archive & decision sync commit (including `openspec/decisions/<phase>/` and `openspec/changes/<parent-wave>/tasks.md`) -> phase main spec sync commit.
     3. **Final phase of a wave**: phase archive & decision sync commit -> phase main spec sync commit -> parent wave archive & decision sync commit (carrying the moved `tasks.md` with all `[x]` and `openspec/decisions/<parent-wave>/`) -> parent wave main spec sync commit (combine spec sync commits only if both touch the exact same `openspec/specs/` file).
   - Required Commit Plan template (keep the backticked git commit message clean Conventional Commits; use type emojis in headings for readability — `✨` feat · `🐛` fix · `🧪` test · `♻️` refactor · `⚙️` ci/build · `🗂️` chore(openspec) · `📐` docs(openspec) · `📝` docs):
     ```markdown
     ## 📦 Commit Plan

     **Branch:** `<branch>` · **Commits:** `<N>` · **Push:** 🔒 No (local only)

     ### 1. ✨ `feat(<scope>): <imperative summary>`
     > <optional 1-line rationale>
     - `A` `src/path/to/added_file`
     - `M` `src/path/to/modified_file`

     ### 2. 🧪 `test(<scope>): <imperative summary>`
     - `A` `tests/path/to/test_file`

     ### 3. 🗂️ `chore(openspec): archive <phase> and sync decisions`
     - `R` `openspec/changes/<phase>/` → `openspec/changes/archive/YYYY-MM-DD-<phase>/`
     - `A` `openspec/decisions/<phase>/`
     - `M` `openspec/changes/<parent-wave>/tasks.md`

     ### 4. 📐 `docs(openspec): sync <capability> capability to main specs`
     - `A` `openspec/specs/<capability>/spec.md`

     ### 🚫 Excluded / Untouched
     - `<path>` *(<reason>)*  *(or `None`)*
     ```
3. **Evaluate the Simple Footprint Auto-Commit Gate:**
   - **Auto-commit locally (unattended)** ONLY when **ALL** of the following hold:
     1. Step 2 returned a fresh `VERDICT: PASS` with zero gaps and Step 3 archive, spec-sync, decision-sync, and `$DECISIONS_CLI validate --all --strict` succeeded cleanly.
     2. `git status --short` has **zero** pre-existing or unrelated dirty files.
     3. Every touched path is strictly inside:
        - planned source files for this phase,
        - related test files for this phase, and
        - related OpenSpec artifacts (`openspec/changes/`, `openspec/specs/`, `openspec/decisions/`).
     4. **NONE** of the mandatory-stop denylist triggers below apply.
     5. Operations are **local-only Conventional Commits** (never `git push`, never create tags, never amend or rewrite history).
     - **Before committing**, record the unattended commit decision (which automatically appends to durable `openspec/decisions/<phase>/` post-archive) and re-validate strictly:
       ```bash
       $DECISIONS_CLI add --change <phase> \
         --title "Auto-commit simple Step 4 Commit Plan for <phase>" \
         --mode unattended --actor agent --stage commit \
         --choice "Execute ordered local-only Conventional Commits without user pause" \
         --why "Step 2 PASS with 0 gaps, clean tree, strictly planned source/test/OpenSpec paths, and zero denylist triggers"
       $DECISIONS_CLI validate --change <phase> --strict
       ```
   - **HARD STOP -> Present Commit Plan + Unattended Digest and wait for explicit user approval** whenever **ANY** of the following hold:
     - Pre-existing or unrelated dirty files exist in `git status --short`.
     - Changes touch dependency manifests or lockfiles (e.g., `package.json`, `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `Cargo.toml`, `Cargo.lock`, `pyproject.toml`, `requirements*.txt`, `poetry.lock`, `uv.lock`, `go.mod`, `go.sum`, `Gemfile*`, `pom.xml`, `build.gradle*`).
     - Changes touch CI/CD workflows or automation pipelines (e.g., `.github/workflows/`, `.gitlab-ci.yml`, `.circleci/`).
     - Changes touch packaging, release, build-system, or install scripts.
     - Changes touch agent or repository configuration (e.g., `.agents/`, `.claude/`, `.gemini/`, `AGENTS.md`, `CLAUDE.md`, `.gitignore`, `.editorconfig`, root lint/format/compiler configs).
     - Changes include **any** file deletions or renames outside OpenSpec archive moves (`openspec/changes/<name>/` -> `openspec/changes/archive/YYYY-MM-DD-<name>/`).
     - Any request or intent involves `git push`, release tagging, commit amending, or history rewriting.
     - When stopping, generate and include the unattended decisions digest right below the Commit Plan:
       ```bash
       $DECISIONS_CLI summary --change <phase> --mode unattended --markdown
       ```
       Then append:
       ```markdown
       ---
       👉 Reply **`approve`** to execute these commits in order, or tell me what to adjust.
       ```
       Never run `git add` or `git commit` before the user approves a non-simple Commit Plan—even if urged upfront or mid-session ("wrap it up", "commit everything", "no need to ping me").
     - Once the user approves (with any adjustments), record the human approval BEFORE committing and re-validate strictly:
       ```bash
       $DECISIONS_CLI add --change <phase> \
         --title "Approve Step 4 Commit Plan for <phase>" \
         --mode attended --actor human --stage commit \
         --choice "Execute user-approved Commit Plan" \
         --why "<user approval or requested adjustments>"
       $DECISIONS_CLI validate --change <phase> --strict
       ```
4. **Execute commits and print branch-appropriate final handoff:**
   - Execute the ordered local-only Conventional Commits (ensuring the newly recorded Step 4 commit decision in `openspec/decisions/<phase>/` is included in the archive/decisions commit).
   - Verify `git status --short` is clean and inspect `git log --oneline -n <count>`.
   - Do **not** run `git push` or create release tags unless explicitly asked.
   - Branch final user-facing reporting by how Step 4.3 entered commit execution:
     - **If auto-committed (unattended):** Generate the unattended decisions digest:
       ```bash
       $DECISIONS_CLI summary --change <phase> --mode unattended --markdown
       ```
       and print the executed Commit Plan (including commit SHAs) alongside the unattended decisions digest in the final handoff summary.
     - **If user-approved after HARD STOP:** Do **not** re-run `$DECISIONS_CLI summary` and do **not** reprint the already-presented Commit Plan or unattended decisions digest. Output only a concise commit confirmation: executed commit SHAs and subjects, clean `git status` confirmation, and a brief delta note only if the user requested Commit Plan adjustments.

## Rationalizations to Reject

| Excuse | Reality |
|--------|---------|
| "I'll implement Step 1 directly in the higher-tier orchestrator session to save a subagent call." | Delegate Step 1 to lower-tier implementer subagent(s) (`Hydrogen High` / `flash`); reserve the higher-tier model for planning, verification, and escalation. |
| "Parallel tasks touch the same file, but I'll auto-dispatch anyway to save a pause." | Overlapping files or unrequested model tier overrides are Pre-Step 1 hard-stop triggers. Present the Execution Plan and wait for user confirmation. |
| "All tests passed and I checked every task myself." | Self-review shares your blind spots. Dispatch a fresh independent higher-tier `self` verifier in Step 2. |
| "User is tired / in a hurry and said skip another subagent call." | Step 2 is a hard gate. Never archive on `VERDICT: FAIL` or unverified fixes. |
| "The phase only added one dependency in `package.json`/`Cargo.toml`—auto-commit it anyway." | Manifests, lockfiles, CI, packaging/install scripts, agent/repo config, non-archive deletions, and dirty trees are mandatory Step 4 hard stops. Present the Commit Plan and wait for approval. |
| "The user said 'wrap it up / commit everything', so I can skip Step 4 approval on a non-simple change." | Urgency never overrides a Step 4 hard-stop trigger. Only objectively simple footprints auto-commit; non-simple changes require explicit approval. |
| "I'll commit implementation first, then archive in a second pass." | Step 3 (sync & archive) runs BEFORE Step 4 so the phase lands as one coherent Commit Plan. |
| "I'll reprint the full Commit Plan and unattended digest after user approval so the final summary feels complete." | The user already reviewed both before approving, and `--mode unattended` cannot change during approval. Skip `decisions.py summary` and output only concise commit SHAs/subjects, clean `git status`, and any adjustment delta. |
| "Only one minor gap remains; archive now and leave a TODO." | Zero gaps required before Step 3. Fix it and re-verify independently. |
| "Proposal already lists every file; skip writing `specs/`, `design.md`, and `tasks.md`." | `openspec apply` and spec sync require complete validated planning artifacts (`isPlanningComplete: true`). |
| "There's a small open question, but I'll guess and auto-proceed past Step 0." | Any unsettled open question, conflicting contract, new external dependency, or breaking API/scope change forces interactive `openspec-explore`. |
| "I'll archive the parent wave separately later." | If this phase checks off the last task in `<parent-wave>/tasks.md`, sync and archive `<parent-wave>` in Step 3. |
| "The `openspec` CLI is broken, so I'll hand-move files into `archive/` and keep going." | Unreadable `openspec-*` skill files auto-fallback to a working CLI (with an unattended decision recorded), but a missing or broken `openspec` CLI is an immediate hard stop. |
| "This autonomous choice is small—skip calling `decisions.py` to save a tool call." | Every attended and unattended gate decision MUST be recorded via `decisions.py` and strictly validated in Step 2 so the audit trail and Step 4 digest stay complete. |
| "Python 3 isn't working here, so I'll skip decision tracking for this phase." | If `decisions.py` cannot execute, STOP and notify the user immediately; never silently omit decision recording or validation. |

## Red Flags — STOP Immediately

- Auto-proceeding past Step 0 when any open question, conflicting upstream contract, new external dependency, or breaking API/scope change exists.
- Auto-dispatching Step 1 when parallel tracks share overlapping files or require unrequested model tier overrides, or implementing Step 1 directly on the higher-tier planning model instead of delegating to lower-tier implementer(s).
- Entering Step 3 without a fresh `VERDICT: PASS` from an independent higher-tier `self` verifier on the final code (including `$DECISIONS_CLI validate --change <phase> --strict`).
- Archiving a phase without running `$DECISIONS_CLI sync --change <phase>`, leaving its checkbox `[ ]` in `<parent-wave>/tasks.md`, or leaving a completed parent wave un-archived/un-synced.
- Running `git commit` before Step 3 finishes, before recording the Step 4 commit decision, auto-committing any non-simple change (manifests/lockfiles, CI, packaging, agent/repo config, non-archive deletions/renames, or pre-existing dirty trees), or running `git push`/tags without explicit user request.
- Coding directly from a handoff `proposal.md` when `isPlanningComplete` is `false`.
- Continuing past a missing/broken `openspec` CLI or an unrunnable `decisions.py` utility instead of stopping immediately and notifying the user.
