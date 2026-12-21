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

OpenSpec executes large initiatives as **epics** (`epic-<E>-<short-name>`), **waves** (`<epic>-wave-<W>-<wave-slug>` or legacy `wave-<W>-<wave-slug>`), and **phases** (`<wave-prefix>-phase-<P>-<phase-slug>` or legacy `wave-<W>-phase-<P>-<phase-slug>`).

Follow this exact sequence for every phase. **Violating the letter of these gates is violating their spirit.** Routine phases with settled upstream contracts and simple footprints auto-proceed; ambiguity, risk, or non-simple footprints trigger hard stops.

```text
Step 0 [Neon High]: Resolve parent wave -> if planning incomplete: Explore Gate (auto-proceed if settled, else openspec-explore) -> promote/record decisions -> author & validate specs/design/tasks
  -> Pre-Step 1 [Hybrid]: Auto-dispatch if valid & disjoint/single (else STOP -> confirm) -> record dispatch decision
  -> Step 1 [Hydrogen High/Mid]: Delegate `openspec apply` to lower-tier `self` subagent(s) + micro-decisions + local checks (no git commit)
  -> Step 2 [Neon High]: Fresh independent `self` verifier + `decisions.py validate --strict` -> loop until `VERDICT: PASS` (0 gaps; escalate after 2 failed fixes)
  -> Step 3: Sync specs & archive phase + `decisions.py sync` -> tick parent wave (if final phase: validate, sync specs/decisions & archive parent)
  -> Step 4: Commit Gate [Simple clean footprint -> record commit -> local commits -> print Commit Plan w/ SHAs + unattended digest | else STOP -> Commit Plan + digest -> approve -> record commit -> local commits -> concise SHA/subject + clean status (no reprint)]
```

## Model Tier Policy

| Role | Target Model & Effort | `invoke_subagent` Tier | Notes |
|------|-----------------------|------------------------|-------|
| **Orchestrator & Planning** (Steps 0, 3, 4) | **Neon** (High) | Current higher-tier session / `pro` | Specs, designs, orchestration |
| **Implementation** (Step 1 `openspec apply`, Step 2 fixes) | **Hydrogen** (High) | `flash` | Escalate to `inherit`/`pro` (Neon High) after 2 failed attempts on same gap |
| **Simple / Boilerplate Implementation** | **Hydrogen** (Mid) | `flash_lite` (or `flash`) | Trivial/mechanical tasks only (fixtures, simple docs/config) |
| **Independent Verification** (Step 2 audit) | **Neon** (High) | `inherit` (or `pro`) | Fresh `self` subagent that did NOT write the code |

*Dispatch note:* `invoke_subagent` uses tier enums (`pro` / `inherit` / `flash` / `flash_lite`); under `/swarm`, pin exact models via `swarm(action: "models")` / `swarm(action: "add", model: ...)`. Always state the dispatch mechanism and model tier/effort in the Execution Plan.

## OpenSpec Sub-Skill & Availability Policy

1. **Prefer `openspec-*` sub-skills first** (`openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-sync-specs`, `openspec-archive-change`, `openspec-update-change`) when `SKILL.md` is readable.
2. **Auto-fallback when `openspec-*` `SKILL.md` is unreadable + working `openspec` CLI:**
   - Fall back automatically to `openspec` CLI (`openspec instructions <artifact|apply|archive> --change <phase> --json`, `openspec archive <phase> --yes`, `openspec validate ... --strict`) without pausing for user confirmation.
   - Record an `unattended` (`actor: agent`) decision via `$DECISIONS_CLI` documenting the missing/unreadable skill and active CLI fallback.
   - Enforce all inline gates (Explore-First Gate, clean spec sync without leftover delta headers, decision tracking/validation, Step 2 verification) and explicitly notify Step 1 subagents to follow `openspec instructions apply --change <phase> --json`.
3. **Missing or broken `openspec` CLI (HARD STOP):** If `openspec` is missing, broken, or fails unexpectedly, **STOP immediately, notify the user**, and wait for direction. Never fake validation, spec sync, or archiving.

## Decision Tracking Policy (Mandatory Across All Steps)

Record every substantive decision—**`attended`** (`human`/`joint`) and **`unattended`** (`agent`)—with the bundled Python 3 utility (`skills/apply-wave/scripts/decisions.py`, `.agents/skills/apply-wave/scripts/decisions.py`, or active global skill install). Let `DECISIONS_CLI="python3 <skill-dir>/scripts/decisions.py"` (auto-discovers `openspec/`; pass `--openspec-dir <path>` if needed).

- **Canonical `add` syntax** (referenced by Steps 0, 1, and 4):
  ```bash
  $DECISIONS_CLI add --change <phase> --title "<title>" --mode <attended|unattended> --actor <human|joint|agent> --stage <explore|planning|dispatch|implementation|verification|commit> --choice "<choice>" --why "<why>" [--validate]
  ```
- **HARD STOP if `decisions.py` cannot run:** If `python3` is unavailable, `decisions.py` is missing, or execution fails unexpectedly, **STOP immediately, notify the user**, and wait. Never skip recording, syncing, or validation.
- **Mode & actor contract:** Human answers, overrides, approvals, descopes, and substantive directives -> `--mode attended --actor human` (or `joint` when co-designed). Autonomous gate progressions, CLI fallbacks, and agent implementation/commit choices -> `--mode unattended --actor agent`.
- **Scopes & concurrency:** Active phases stage in `openspec/changes/<phase>/decisions/`; post-archive `--change <phase>` writes to durable `openspec/decisions/<phase>/`. Prior explore sessions use `--session <session-id>` (`openspec/decisions/_sessions/<session-id>/`, promoted via `promote`); repo-wide choices use `--general` (`openspec/decisions/_general/`). In parallel Step 1, report micro-decisions to the orchestrator (or serialize `add` calls) so `D-NNN` IDs never race.

## Step 0: Resolve Phase & Complete Missing Planning Artifacts

1. Identify `<phase>` (`<wave-prefix>-phase-<P>-<phase-slug>`), derive `<wave-prefix>` by stripping `-phase-<P>-<phase-slug>` (`epic-<E>-<short-name>-wave-<W>`, or legacy `wave-<W>`), and resolve the parent wave matching `<wave-prefix>-<wave-slug>` under `openspec/changes/` (excluding `*-phase-*`). If the parent wave is not yet decomposed into `<wave-prefix>-phase-*` handoffs, run **REQUIRED PRECEDING SKILL:** `plan-waves` first. Confirm any `Depends on:` prerequisite phases in `openspec/changes/<parent-wave>/tasks.md` are `[x]`.
2. Inspect baseline workspace and planning status (`git status --short` and `openspec status --change <phase>`), noting any pre-existing uncommitted files to keep isolated in Steps 2 and 4.
3. **If `isPlanningComplete` is `false`:**
   - Promote any prior outside-of-change session explore decisions:
     `$DECISIONS_CLI promote --from-session <session-id> --to-change <phase> --all`
   - **Explore-First Gate (Objective Auto-Proceed vs. Mandatory Stop):**
     - **Auto-proceed (unattended)** ONLY when **ALL** hold: (1) parent wave `design.md` and `specs/` settle all contracts, interfaces/types, and file scope; (2) 0 unsettled open questions; (3) no breaking public API, protocol, or scope change; (4) no new external dependencies. Record via `$DECISIONS_CLI add ... --validate` (`--mode unattended --actor agent --stage planning`, citing settled parent contracts and 0 open questions) before authoring.
     - **HARD STOP -> Interactive `openspec-explore`** whenever **ANY** hold: any unsettled open question or conflicting upstream contract; a new external dependency; a breaking public API, schema, or scope change; or ambiguous/missing upstream scope or interface contracts. Run `openspec-explore` to align interactively with the user and record **every** human decision via `$DECISIONS_CLI add ... --validate` (`--mode attended --actor human` or `joint`, `--stage explore`) before authoring.
     - **Never fabricate an auto-proceed rationale when ambiguity exists.** Upfront urgency never overrides a hard-stop trigger.
     - **Post-alignment non-echo:** Once aligned in `openspec-explore`, record the attended decision(s) and proceed directly to authoring—do **not** reprint already-presented explore option tables or settled trade-offs (emit only a brief delta note if adjusted).
   - Generate `specs/`, `design.md`, and `tasks.md` (via `openspec-propose` or `openspec instructions <artifact> --change <phase> --json`) grounded in the parent wave, then run `openspec validate <phase> --strict` (plus `$DECISIONS_CLI validate --change <phase> --strict` only if promoted without `add --validate`).
4. **If `isPlanningComplete` is `true`:** Promote any prior session decisions, run `openspec validate <phase> --strict` (and `$DECISIONS_CLI validate --change <phase> --strict` only if unvalidated decisions exist), and proceed to Pre-Step 1.

## Step 1: Resolve Execution Plan & Delegate `openspec apply`

1. **Pre-Step 1 Hybrid Execution Plan (Deterministic Auto-Dispatch vs. Mandatory Stop):**
   - **Hybrid Rule:** `<= 5` sequential tasks -> **1** lower-tier `self` implementer (`Hydrogen High` / `flash`; or `Hydrogen Mid` / `flash_lite` for trivial/mechanical tasks). `> 5` tasks or cleanly independent tracks -> parallel lower-tier `self` subagents with strictly disjoint file scopes (orchestrator ticks `tasks.md` sequentially to avoid conflicts).
   - **Auto-dispatch (unattended)** ONLY when **ALL** hold: (1) `tasks.md` passed `openspec validate <phase> --strict`; (2) unambiguous dependencies and single or strictly disjoint scopes; (3) no unrequested non-default model tier overrides. Record via `$DECISIONS_CLI add` (`--mode unattended --actor agent --stage dispatch`, capturing split and tiers) before launching.
   - **HARD STOP -> Present Execution Plan and wait for user confirmation** if parallel tracks share overlapping files or ambiguous ordering, unrequested tier overrides are needed, or the user requested review. Show split, task IDs per subagent, dispatch mechanism, and model tier/effort; record confirmed/adjusted plan as `--mode attended --actor human --stage dispatch` (or `joint`) before dispatch.
   - **Post-confirmation non-echo:** Once confirmed, record the attended dispatch decision and dispatch directly—do **not** reprint the already-approved Execution Plan (emit only a brief delta note if adjusted).
2. **Dispatch lower-tier `self` implementer subagent(s)** (`invoke_subagent`, `TypeName: "self"`, `Model: "flash"` or `"flash_lite"` — or exact `Hydrogen` model under `/swarm`):
   - Follow `openspec-apply-change` for `<phase>` (or `openspec instructions apply --change <phase> --json` under CLI fallback; stop and report immediately if `openspec` CLI fails).
   - Implement assigned `tasks.md` tasks, marking `- [x]` only after concrete verification passes (in parallel mode, leave `tasks.md` edits to the orchestrator).
   - Record substantive micro-decisions via `$DECISIONS_CLI add ... --validate` (`--mode unattended --actor agent --stage implementation`; serialize via orchestrator in parallel mode) and mid-implementation user directives as `--mode attended --actor human --stage implementation`.
   - Run local quality and phase checks (formatter, linter, typechecker, tests, phase scripts; run `openspec validate <phase> --strict` only if `proposal.md`/`specs/`/`design.md` changed—Step 2 covers strict decision validation).
   - **Do NOT run `git commit`.** Keep changes uncommitted until Step 4.
3. **Escalation rule:** Escalate any task/fix to higher-tier (`inherit` / `pro` · `Neon High`) after 2 failed attempts on the same gap.

## Step 2: Independent Task-Completion Verification (Hard Gate)

Self-review, green tests, and urgency never substitute for Step 2.

1. Dispatch a **fresh, independent higher-tier `self` verifier** (`invoke_subagent`, `TypeName: "self"`, `Model: "inherit"` or `"pro"` · `Neon High`) that did NOT implement the phase; prohibit editing source/spec files (avoid read-only `research` when build/test tools need cache/temp write access).
2. Provide `openspec/changes/<phase>/{proposal.md,design.md,tasks.md,specs/,decisions/}` and `<parent-wave>/tasks.md`, instructing the verifier to inspect `git status --short`, `git diff`, and untracked files, **freshly run** all verification commands including `$DECISIONS_CLI validate --change <phase> --strict`, audit decision completeness, and return:
   1. Per-task `PASS`/`FAIL` table covering all `tasks.md` items and `specs/` requirements.
   2. Decision tracking audit (`decisions.py validate --change <phase> --strict` exit code + completeness).
   3. Exact verification commands run and observed exit codes/results.
   4. Concrete list of gaps, missing tests/decisions, or spec drift.
   5. Final line: `VERDICT: PASS` (0 gaps) or `VERDICT: FAIL`.
3. **If `VERDICT: FAIL`:** Delegate fixes (escalating to `Neon High` / `inherit` after 2 failed attempts on the same gap), re-run checks, and **dispatch a fresh independent higher-tier `self` verifier** (full suite) until `VERDICT: PASS` with 0 gaps. Never unilaterally descope—only via explicit user confirmation + `openspec-update-change` (updating parent wave if affected) + `$DECISIONS_CLI add` (`--mode attended --actor human --stage verification`), strict re-validation, and independent re-verification.
4. Never enter Step 3 until fresh `VERDICT: PASS`; if any code or spec file changes afterward, re-run Step 2.

## Step 3: Sync Specs, Archive Phase & Update Parent Wave

Enter Step 3 **only after** Step 2 returns `VERDICT: PASS`.

1. **Sync and archive `<phase>`** (`openspec-sync-specs` / `openspec-archive-change`, or `openspec archive <phase> --yes`): confirm `openspec/specs/` is clean (no leftover delta headers), `openspec/changes/<phase>/` moved to `openspec/changes/archive/YYYY-MM-DD-<phase>/`, and run `$DECISIONS_CLI sync --change <phase>` (confirming `openspec/decisions/<phase>/` + updated `INDEX.md`).
2. **Update parent wave:** Mark this phase's task `- [x]` in `openspec/changes/<parent-wave>/tasks.md`.
3. **If final phase (all tasks in `<parent-wave>/tasks.md` are `[x]`):** Run `openspec validate <parent-wave> --strict`, sync `<parent-wave>` delta specs, archive `<parent-wave>`, and run `$DECISIONS_CLI sync --change <parent-wave>`.
4. **Verify post-archive state:**
   ```bash
   openspec validate --specs --strict --report findings
   openspec validate --archived
   openspec list
   $DECISIONS_CLI validate --all --strict
   ```
5. **Still do NOT run `git commit`.**

## Step 4: Commit Plan Gate (Simple Auto-Commit vs. Mandatory Approval)

1. Inspect `git status --short` and `git diff --stat` (implementation, tests, archive, `openspec/decisions/<phase>/`, parent wave, main specs).
2. Build an ordered **Commit Plan** using **Conventional Commits** (`feat`, `fix`, `test`, `refactor`, `ci`, `chore`, `docs`):
   - Ordering: (1) logical code/test/tooling commits; (2) **Non-final phase:** phase archive & decision sync commit (with `openspec/decisions/<phase>/` and `<parent-wave>/tasks.md`) -> phase spec sync commit; (3) **Final phase:** phase archive/decisions -> phase spec sync -> parent wave archive/decisions (with completed `tasks.md` and `openspec/decisions/<parent-wave>/`) -> parent wave spec sync (combine spec syncs only if touching the same `openspec/specs/` file).
   - Required template (type emojis in headings: `✨` feat · `🐛` fix · `🧪` test · `♻️` refactor · `⚙️` ci/build · `🗂️` chore(openspec) · `📐` docs(openspec) · `📝` docs):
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
   - **Auto-commit locally (unattended)** ONLY when **ALL** hold: (1) Step 2 `VERDICT: PASS` (0 gaps) and Step 3 checks/sync/archive cleanly passed; (2) `git status --short` has **zero** pre-existing/unrelated dirty files; (3) every touched path is strictly inside planned phase source files, related phase tests, and related OpenSpec artifacts (`openspec/changes/`, `openspec/specs/`, `openspec/decisions/`); (4) **NONE** of the denylist triggers below apply; (5) local-only Conventional Commits (never `git push`, tags, amend, or history rewrite).
     - Before committing, record via `$DECISIONS_CLI add ... --validate` (`--mode unattended --actor agent --stage commit`, appends to `openspec/decisions/<phase>/`).
   - **HARD STOP -> Present Commit Plan + Unattended Digest and wait for explicit user approval** whenever **ANY** hold:
     - Pre-existing or unrelated dirty files in `git status --short`.
     - Dependency manifests or lockfiles (`package.json`, `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `Cargo.toml`, `Cargo.lock`, `pyproject.toml`, `requirements*.txt`, `poetry.lock`, `uv.lock`, `go.mod`, `go.sum`, `Gemfile*`, `pom.xml`, `build.gradle*`).
     - CI/CD workflows or pipelines (`.github/workflows/`, `.gitlab-ci.yml`, `.circleci/`).
     - Packaging, release, build-system, or install scripts.
     - Agent or repo config (`.agents/`, `.claude/`, `.gemini/`, `AGENTS.md`, `CLAUDE.md`, `.gitignore`, `.editorconfig`, root lint/format/compiler configs).
     - **Any** file deletions or renames outside OpenSpec archive moves (`openspec/changes/<name>/` -> `openspec/changes/archive/YYYY-MM-DD-<name>/`).
     - Any `git push`, release tagging, commit amending, or history rewriting.
     - When stopping, append `$DECISIONS_CLI summary --change <phase> --mode unattended --markdown` and:
       ```markdown
       ---
       👉 Reply **`approve`** to execute these commits in order, or tell me what to adjust.
       ```
       Never run `git add` or `git commit` before approval on a non-simple Commit Plan—even if urged upfront or mid-session ("wrap it up", "commit everything").
     - Once approved, record via `$DECISIONS_CLI add ... --validate` (`--mode attended --actor human --stage commit`) **before** committing.
4. **Execute commits and print branch-appropriate final handoff:**
   - Execute ordered local-only commits (including the Step 4 commit decision in `openspec/decisions/<phase>/`), verify clean `git status --short` and `git log --oneline -n <count>`, and do **not** push or tag unless asked.
   - **If auto-committed (unattended):** Run `$DECISIONS_CLI summary --change <phase> --mode unattended --markdown` and print the executed Commit Plan (with SHAs) alongside the unattended digest.
   - **If user-approved after HARD STOP:** Do **not** re-run `$DECISIONS_CLI summary` and do **not** reprint the already-presented Commit Plan or unattended digest; output only concise commit SHAs and subjects, clean `git status` confirmation, and a brief delta note only if the user requested adjustments.

## Rationalizations to Reject

| Excuse | Reality |
|--------|---------|
| "I'll implement Step 1 directly in this higher-tier session to save a subagent call." | Delegate Step 1 to lower-tier `Hydrogen` (`flash`/`flash_lite`) implementer(s); reserve `Neon High` for planning, verification, and 2-fail escalation. |
| "Parallel tracks overlap or need tier overrides, but I'll auto-dispatch anyway." | Overlapping files or unrequested model tier overrides are Pre-Step 1 HARD STOP triggers. Present the Execution Plan and wait for confirmation. |
| "All tests passed and I checked it myself / user wants to skip Step 2." | Self-review and urgency never substitute for Step 2. Dispatch a fresh independent higher-tier `self` verifier until `VERDICT: PASS` (0 gaps). |
| "Only one manifest/CI/dirty file changed—or user said 'commit everything'—auto-commit anyway." | Dirty trees, manifests/lockfiles, CI, packaging, agent/repo config, and non-archive deletions/renames are Step 4 HARD STOP triggers requiring explicit approval. |
| "Reprint the full Commit Plan and unattended digest after approval for completeness." | Both were reviewed before approval and unattended decisions didn't change. Skip `decisions.py summary` and print only concise SHAs/subjects, clean `git status`, and any adjustment delta. |
| "Small open question—guess past Step 0 or code directly from handoff `proposal.md`." | Unsettled open questions, conflicting contracts, new dependencies, or breaking API/scope changes force interactive `openspec-explore`, and implementation requires `isPlanningComplete: true`. |
| "Skip `decisions.py` recording/syncing or leave the completed parent wave un-archived." | Every gate decision MUST be recorded via `decisions.py`, strictly validated in Step 2, synced via `decisions.py sync`, and completed parent waves archived in Step 3. |
| "The `openspec` CLI or `decisions.py` failed—hand-move files or skip tracking." | Unreadable `openspec-*` skill files auto-fallback to a working CLI, but a missing/broken `openspec` CLI or unrunnable `decisions.py` is an immediate HARD STOP. |

## Red Flags — STOP Immediately

- Auto-proceeding past Step 0 with unsettled open questions, conflicting contracts, new dependencies, or breaking API/scope changes, or coding when `isPlanningComplete` is `false`.
- Auto-dispatching overlapping parallel tracks or unrequested tier overrides in Pre-Step 1, or implementing Step 1 directly on the higher-tier model.
- Entering Step 3 without a fresh independent Step 2 `VERDICT: PASS` (0 gaps) including `$DECISIONS_CLI validate --change <phase> --strict`.
- Archiving without `$DECISIONS_CLI sync --change <phase>`, leaving `<parent-wave>/tasks.md` `[ ]`, or leaving a completed parent wave un-archived/un-synced.
- Running `git commit` before Step 3 or before recording the Step 4 commit decision, auto-committing any denylist item/dirty tree, or pushing/tagging unasked.
- Continuing past a missing/broken `openspec` CLI or unrunnable `decisions.py` instead of stopping and notifying the user.
