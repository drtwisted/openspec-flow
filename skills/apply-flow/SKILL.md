---
name: apply-flow
description: >-
  Use when explicitly invoking apply-flow or openspec apply on any standalone
  OpenSpec change or wave phase (epic-<E>-...-wave-<W>-phase-<P>-* or legacy
  wave-<W>-phase-<P>-*), or when tempted to skip independent verification,
  auto-proceed past unsettled ambiguity, or auto-commit non-simple changes.
---

# Apply Flow

## Overview

`apply-flow` executes both **standalone OpenSpec changes** (`<change>`) and **wave phases** (`<wave-prefix>-phase-<P>-<phase-slug>` or legacy `wave-<W>-phase-<P>-<phase-slug>` within epics `epic-<E>-<short-name>` and waves `<epic>-wave-<W>-<wave-slug>`).

Follow this exact sequence for every change. **Violating the letter of these gates is violating their spirit.** Settled wave phases and already-planned changes (`isPlanningComplete: true`) with simple footprints auto-proceed; incomplete standalone changes, ambiguity, risk, or non-simple footprints trigger hard stops.

```text
Step 0 [Neon High]: Detect standalone vs. wave phase (wave: resolve parent) -> if planning incomplete: Explore Gate (wave: auto-proceed if settled, else openspec-explore; standalone: always openspec-explore) -> promote/record decisions -> author & validate specs/design/tasks
  -> Pre-Step 1 [Hybrid]: Policy onboarding (if unconfigured) + `flow_config.py resolve` (`docs:` + `subagents.*`) + auto-dispatch if valid, disjoint & non-ceiling (else STOP -> confirm) -> record dispatch decision
  -> Step 1 [Policy: mechanical..complex_high]: Delegate `openspec apply` to resolved `self` subagent(s) (+ `implementer` instructions) + micro-decisions + local checks (no git commit)
  -> Step 2 [Policy: writer_band]: User's Manual Sync (reuse `docs:`, skip `off`/`internal-only`, first-run `detect-docs` template adoption, `writer_band` `doc_writer` updates end-user-only `manual_dir` + `index_file`)
  -> Step 3 [Neon High+ verifier floor]: Fresh independent `self` verifier (+ `verifier` instructions; `Manual:` accuracy & leakage audit + `decisions.py validate --strict`) -> loop until `VERDICT: PASS` (0 gaps; 1-fail logic-gap retry step-up)
  -> Step 4: Sync specs & archive `<change>` + `decisions.py sync` -> (wave phase: tick parent wave; final phase: validate, sync specs/decisions & archive parent)
  -> Step 5: Commit Gate [Simple clean footprint -> record commit -> local commits -> print Commit Plan w/ SHAs + unattended digest | else STOP -> Commit Plan + digest -> approve -> record commit -> local commits -> concise SHA/subject + clean status (no reprint)]
```

## Model Tier Policy

Let `POLICY_CLI="python3 <skill-dir>/scripts/model_policy.py"` (layered YAML: `~/.config/openspec-flow/model-policy.yaml` global default `<` optional `openspec/model-policy.yaml` project override; editable anytime). **HARD STOP** if `python3` or `model_policy.py` cannot run or active YAML fails validation (prompt `(Recommended) Retry after I fix the environment` / `Stop workflow here` via native picker with plain-text fallback).

| Band | Signal Rubric | Default Target | Abstract Fallback | Gate |
|------|---------------|----------------|-------------------|------|
| `mechanical` | Boilerplate, fixtures, docs, config, renames | `Helium` / `Hydrogen (Medium)` | `flash_lite` | Auto |
| `routine` | Settled contracts, standard features/tests | `Helium` / `Hydrogen (High)` | `flash` | Auto |
| `complex` | Multi-file logic, state, subtle edge cases | `Neon (Medium)` | `pro` | Auto |
| `complex_high` | Coupled cross-module logic, high-risk refactors | `Neon (High)` | `pro` | Auto |
| `verifier` | Step 3 independent full-suite audit (strict floor) | `Neon (High)` | `inherit` / `pro` | Floor (never downgraded) |
| `ceiling` | Highest-cost tier (`Neon (XHigh)` / `Carbon`) | `Neon (XHigh)` / `Carbon` | `pro` | **HARD STOP** (`requires_confirmation: true`) |

- **Live-enum authorization & fallback:** Invoking `apply-flow` explicitly authorizes passing the exact live `invoke_subagent` `Model (Effort)` value returned by `$POLICY_CLI resolve --band <band> --available "<live-csv>"` (or `/swarm` via `swarm(action: "models")` / `swarm(action: "add", model: ...)`) for bands with `requires_confirmation: false`. `Orchestrator (*)` variants are excluded for leaf subagents unless requested (`--allow-orchestrator`). When exact picker entries are absent (Workspace/Enterprise, partner main model, Claude Code, OpenCode, Codex), resolution automatically falls back to `flash_lite`/`flash`/`pro`/`inherit` (or harness equivalent).
- **First-run onboarding gate (one-time when `configured: false`):** Before Pre-Step 1 dispatch, run `$POLICY_CLI show --available "<live-csv>" --json` (fails fast with `file:line` diagnostics on malformed YAML). If `configured` is `false`, render the resolved 6-band routing preview, cost ceiling, editable file paths (`~/.config/openspec-flow/model-policy.yaml`, optional `openspec/model-policy.yaml`), and a concise pointer to `configure-models` for preset selection or fine-tuning in the message body and invoke the native picker (plain-text fallback; hint built-in `Other` for single-turn tweaks):
  - `(Recommended) Save user-global policy (~/.config/openspec-flow/model-policy.yaml) and continue`
  - `Save project policy (openspec/model-policy.yaml) and continue`
  - `Use built-in defaults for this run without saving`
  Run `$POLICY_CLI init --global` or `--project` if saving (applying any `Other` edits + `$POLICY_CLI validate --all --strict`), record an `attended`/`human` decision, and proceed without reprinting the preview table (**Post-confirmation non-echo**). When `configured` is `true`, skip onboarding silently.

## Flow Config Policy

Let `FLOW_CONFIG_CLI="python3 <skill-dir>/scripts/flow_config.py"` (layered YAML: `~/.config/openspec-flow/flow-config.yaml` global default `<` optional sparse `openspec/flow-config.yaml` project override). **HARD STOP** if `python3` or `flow_config.py` cannot run, active YAML fails validation, or any referenced instruction file is missing (prompt `(Recommended) Retry after I fix the environment` / `Stop workflow here` via native picker with plain-text fallback).

- **Up-front resolve (once before Step 1):** Run `$FLOW_CONFIG_CLI resolve [--override-capture <implicit|ask|off>] --json` once before Step 1 dispatch (pass `--override-capture` only on an explicit session override and record it via `$DECISIONS_CLI add ... --validate` with `--mode attended --actor human --stage implementation`). Reuse the returned `docs:` and `subagents.{implementer,doc_writer,verifier}` payload across Steps 1–3 (refresh/re-validate only if Step 2 first-run adoption writes `openspec/flow-config.yaml`).
- **Role-instruction injection contract:** For every spawned `implementer` (Step 1 and Step 3 fix-retry), `doc_writer` (Step 2), and `verifier` (Step 3), omit the block completely when both `instructions` and `files` are empty. Otherwise pass inline `instructions` concisely and `files` strictly by concrete `resolved_path` (never pasting file contents), with explicit **gate precedence**: custom role instructions augment task guidance and MUST NOT weaken mandatory workflow, verification, decision-tracking, or commit gates.
- For interactive setup and fine-tuning of `~/.config/openspec-flow/flow-config.yaml`, sparse `openspec/flow-config.yaml` overrides, `detect-docs` starter templates, or `subagents:` role instructions and Markdown playbooks, use the `configure-flow` skill.

## OpenSpec Sub-Skill & Availability Policy

1. **Prefer `openspec-*` sub-skills first** (`openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-sync-specs`, `openspec-archive-change`, `openspec-update-change`) when `SKILL.md` is readable.
2. **Auto-fallback when `openspec-*` `SKILL.md` is unreadable + working `openspec` CLI:**
   - Fall back automatically to `openspec` CLI (`openspec instructions <artifact|apply|archive> --change <change> --json`, `openspec archive <change> --yes`, `openspec validate ... --strict`) without pausing for user confirmation.
   - Record an `unattended` (`actor: agent`) decision via `$DECISIONS_CLI` documenting the missing/unreadable skill and active CLI fallback.
   - Enforce all inline gates (Explore-First Gate, clean spec sync without leftover delta headers, decision tracking/validation, Step 3 verification) and explicitly notify Step 1 subagents to follow `openspec instructions apply --change <change> --json`.
3. **Missing or broken `openspec` CLI (HARD STOP):** If `openspec` is missing, broken, or fails unexpectedly, **STOP immediately, notify the user**, and prompt via native picker (plain-text fallback): `(Recommended) Retry after I fix the environment` / `Stop workflow here`. Never fake validation, spec sync, or archiving.

## Decision Tracking Policy (Mandatory Across All Steps)

Record every substantive decision—**`attended`** (`human`/`joint`) and **`unattended`** (`agent`)—with the bundled Python 3 utility (`skills/apply-flow/scripts/decisions.py`, `.agents/skills/apply-flow/scripts/decisions.py`, or active global skill install). Let `DECISIONS_CLI="python3 <skill-dir>/scripts/decisions.py"` (auto-discovers `openspec/`; pass `--openspec-dir <path>` if needed).

- **Canonical `add` syntax** (referenced by Steps 0, 1, 2, and 5):
  ```bash
  $DECISIONS_CLI add --change <change> --title "<title>" --mode <attended|unattended> --actor <human|joint|agent> --stage <explore|planning|dispatch|implementation|verification|commit> --choice "<choice>" --why "<why>" [--validate]
  ```
- **HARD STOP if `decisions.py` cannot run:** If `python3` is unavailable, `decisions.py` is missing, or execution fails unexpectedly, **STOP immediately, notify the user**, and prompt via native picker (plain-text fallback): `(Recommended) Retry after I fix the environment` / `Stop workflow here`. Never skip recording, syncing, or validation.
- **Mode & actor contract:** Human answers, overrides, approvals, descopes, and substantive directives -> `--mode attended --actor human` (or `joint` when co-designed). Autonomous gate progressions, CLI fallbacks, and agent implementation/commit choices -> `--mode unattended --actor agent`.
- **Scopes & concurrency:** Active changes stage in `openspec/changes/<change>/decisions/`; post-archive `--change <change>` writes to durable `openspec/decisions/<change>/`. Prior explore sessions use `--session <session-id>` (`openspec/decisions/_sessions/<session-id>/`, promoted via `promote`); repo-wide choices use `--general` (`openspec/decisions/_general/`). In parallel Step 1, report micro-decisions to the orchestrator (or serialize `add` calls) so `D-NNN` IDs never race.

## Interactive Gate Prompting

Prefer the harness's native interactive question tool (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`) at every mandatory human gate and hard stop; fall back to a concise plain-text prompt with the same choices when headless or no picker tool is available.

1. **Same-turn render-before-ask:** Render the full Execution Plan, trade-offs, `[GAP-k]` summary, or Commit Plan + unattended digest in the message body directly above the picker—never stuff prose into option strings.
2. **Terminal actions only:** Present 2–4 unnumbered concrete workflow outcomes (never bare `Yes`/`No` or two-turn `"Adjust..."` labels). Prefix `(Recommended)` on option 1; omit manual `"Other"` options and `"select all that apply"` wording; hint in the question text that built-in `Other` accepts single-turn adjustments.
3. **Track & don't echo:** Record every selection or `Other` adjustment via `$DECISIONS_CLI add ... --mode attended --actor human` (or `joint`) and obey post-selection Non-Echo rules.

## Step 0: Resolve Change & Complete Missing Planning Artifacts

1. **Detect wave phase vs. standalone change `<change>`:**
   - **Wave phase** (`<wave-prefix>-phase-<P>-<phase-slug>`): derive `<wave-prefix>` by stripping `-phase-<P>-<phase-slug>` (`epic-<E>-<short-name>-wave-<W>`, or legacy `wave-<W>`), and resolve the parent wave matching `<wave-prefix>-<wave-slug>` under `openspec/changes/` (excluding `*-phase-*`). If the parent wave is not yet decomposed into `<wave-prefix>-phase-*` handoffs, run **REQUIRED PRECEDING SKILL:** `plan-waves` first. Confirm any `Depends on:` prerequisite phases in `openspec/changes/<parent-wave>/tasks.md` are `[x]`.
   - **Standalone change** (no `-phase-<P>-` match): skip parent-wave lookup and prerequisite checks.
2. Inspect baseline workspace and planning status (`git status --short` and `openspec status --change <change>`), noting any pre-existing uncommitted files to keep isolated in Steps 3 and 5.
3. **If `isPlanningComplete` is `false`:**
   - Promote any prior outside-of-change session explore decisions:
     `$DECISIONS_CLI promote --from-session <session-id> --to-change <change> --all`
   - **Explore-First Gate (Objective Auto-Proceed vs. Mandatory Stop):**
     - **Auto-proceed (unattended)** ONLY for a **wave phase** when **ALL** hold: (1) parent wave `design.md` and `specs/` settle all contracts, interfaces/types, and file scope; (2) 0 unsettled open questions; (3) no breaking public API, protocol, or scope change; (4) no new external dependencies. Record via `$DECISIONS_CLI add ... --validate` (`--mode unattended --actor agent --stage planning`, citing settled parent contracts and 0 open questions) before authoring.
     - **HARD STOP -> Interactive `openspec-explore`** for **any standalone change with `isPlanningComplete: false`**, OR whenever **ANY** hold on a wave phase: any unsettled open question or conflicting upstream contract; a new external dependency; a breaking public API, schema, or scope change; or ambiguous/missing upstream scope or interface contracts. Render grounded findings, trade-offs, and recommendations in the message body, then resolve open questions via `openspec-explore` and the native picker (plain-text fallback) using **dependency-aware batching**: ask blocking questions first, batch up to 3–4 independent open questions in one picker call (`(Recommended)` on each grounded default, multi-select where supported for scope checklists, built-in `Other` hint for adjustments). Record **every** human decision via `$DECISIONS_CLI add ... --validate` (`--mode attended --actor human` or `joint`, `--stage explore`) and proceed **directly to authoring** once all open questions are resolved cleanly without an extra confirmation turn (pause again only if an answer opens new trade-offs).
     - **Never fabricate an auto-proceed rationale when ambiguity exists.** Upfront urgency never overrides a hard-stop trigger.
     - **Post-alignment non-echo:** Once aligned in `openspec-explore`, record the attended decision(s) and proceed directly to authoring—do **not** reprint already-presented explore option tables or settled trade-offs (emit only a brief delta note if adjusted).
   - Generate `specs/`, `design.md`, and `tasks.md` (via `openspec-propose` or `openspec instructions <artifact> --change <change> --json`; grounded in the parent wave when present), then run `openspec validate <change> --strict` (plus `$DECISIONS_CLI validate --change <change> --strict` only if promoted without `add --validate`).
4. **If `isPlanningComplete` is `true`** (standalone or wave phase): Promote any prior session decisions, run `openspec validate <change> --strict` (and `$DECISIONS_CLI validate --change <change> --strict` only if unvalidated decisions exist), and proceed to Pre-Step 1.

## Step 1: Resolve Execution Plan & Delegate `openspec apply`

1. **Pre-Step 1 Execution Plan (Auto-Dispatch vs. Stop):**
   - **Split & Classify:** `<= 5` sequential tasks -> 1 `self` implementer; `> 5` tasks or independent tracks -> parallel `self` subagents with disjoint file scopes (orchestrator ticks `tasks.md`). Classify each track (`mechanical`, `routine`, `complex`, `complex_high`, or `ceiling`) and resolve via `$POLICY_CLI resolve --band <band> --available "<live-csv>" --json`.
   - **Auto-dispatch** when `tasks.md` passed `openspec validate <change> --strict`, scopes/order are unambiguous, and every track resolves to an auto-dispatchable band (`requires_confirmation: false`) without unrequested tier overrides; record `$DECISIONS_CLI add` (`unattended`/`agent`, `dispatch`, capturing split, bands, resolved models, and `source`: `exact` or `fallback`) first.
   - **HARD STOP -> Present Execution Plan and wait for user confirmation** on overlapping files, ambiguous ordering, any `ceiling` (`requires_confirmation: true`) jump or unrequested tier override, or review requests (split, task IDs, mechanism, bands, resolved models/tiers). Render the Execution Plan with band/model rationale in the message body and prompt via native picker (plain-text fallback; hint built-in `Other` for adjustments): `(Recommended) Dispatch as planned` / `Run sequentially with single policy-routed implementer` / `Hold before implementation`; record `attended`/`human|joint` `dispatch` decision first.
   - **Post-confirmation non-echo:** Once confirmed, dispatch directly—do **not** reprint the approved Execution Plan (brief delta only if adjusted).
2. **Dispatch policy-routed `self` implementer(s)** (resolved exact `Model (Effort)`, fallback `flash_lite`/`flash`/`pro`/`inherit`, or `/swarm` pin):
   - **Context boundary:** Inline only `<change>`, task IDs, disjoint file paths, active CLI fallback notice, current `[GAP-k]` retries, resolved `subagents.implementer` role instructions (if non-empty, per Flow Config Policy), and non-disk user directives; pass `openspec/changes/<change>/{proposal.md,design.md,tasks.md,specs/}` (and parent-wave `design.md`/`tasks.md` when present) by concrete path only—never paste spec/design prose.
   - Apply via `openspec-apply-change` (or `openspec instructions apply --change <change> --json` fallback; stop if CLI fails), ticking `- [x]` only after checks pass (orchestrator ticks in parallel). Never `git commit`.
   - Record micro-decisions (`unattended`/`agent`, `implementation`) and directives (`attended`/`human`) via `$DECISIONS_CLI add ... --validate` (parallel: return tuples for sequential orchestrator recording); run local checks (`openspec validate <change> --strict` only if spec/design/proposal changed).
   - **5-field return:** `Tasks`, `Files`, `Checks` (`<cmd> -> exit 0`), `Decisions` (`D-NNN` IDs if single; `- <title> | <choice> | <why>` tuples if parallel), `Blockers`.
3. **Smart Retry Escalation:** Step up immediately to `next_band` after `1` failed attempt on logic/spec/design `[GAP-k]` items (`logic_gap_step_up_after: 1`; keep `2` attempts on same band only for mechanical misses, `mechanical_miss_step_up_after: 2`), pausing for confirmation if `next_band` crosses into `ceiling`.

## Step 2: User's Manual Sync (`flow_config.py`)

Reuse the `docs:` payload resolved up front via `$FLOW_CONFIG_CLI resolve` (see **Flow Config Policy**).

1. **Check `docs.capture`:** If `capture == off`, skip Step 2 cleanly and proceed to Step 3.
2. **Pre-classify `user-facing` vs. `internal-only`:** Inspect `git diff` and `openspec/changes/<change>/` specs/proposal before prompting. When `exclude_internal: true` and the change is strictly `internal-only` (internal refactors, test-only changes, benchmark/CI maintenance with zero user-facing CLI/API/workflow/config changes), auto-skip Step 2 silently (even under `ask`), record an `unattended` (`actor: agent`, `stage: implementation`) rationale, and proceed to Step 3.
3. **Confirm under `ask` (`user-facing` or ambiguous only):** Render the affected topics/summary in the message body and prompt via native picker (plain-text fallback; hint built-in `Other` for adjustments): `(Recommended) Update User's Manual now` / `Skip User's Manual for this change` / `Skip and set docs.capture=off in project config`. Record selection (`attended`/`human`, `implementation`); do **not** reprint the summary afterward (**Post-confirmation non-echo**).
4. **First-run template adoption (one picker turn):** When Step 2 is active and no project setup exists (`openspec/flow-config.yaml` or configured `template_path` missing), run `$FLOW_CONFIG_CLI detect-docs --json` (classifies `brownfield` vs. `greenfield`; excludes `docs/benchmarks/`). Render `mode`, recommended `manual_dir`, `index_file`, `template_path`, and `headings` above the native picker (plain-text fallback; hint built-in `Other` for tweaks): `(Recommended) Adopt detected layout and write starter template` / `Use defaults (docs/manual, INDEX.md, openspec/docs-template.md)` / `Skip manual update for this change`. On adoption, persist sparse overrides via `$FLOW_CONFIG_CLI set --project docs.<key> <val>`, write the starter via `$FLOW_CONFIG_CLI detect-docs --write-template <template_path>`, validate with `$FLOW_CONFIG_CLI validate --all --strict`, refresh resolved `docs:` settings, record `attended`/`human` `implementation`, and proceed without echoing the preview (**Post-confirmation non-echo**).
5. **Dispatch policy-routed `writer_band` `doc_writer` subagent:** Resolve `writer_band` (default `routine`; valid: `mechanical|routine|complex|complex_high`) via `$POLICY_CLI resolve --band <writer_band> --available "<live-csv>" --json` and dispatch a `self` subagent passing `<change>`, `manual_dir`, `index_file`, `template_path`, concrete paths `openspec/changes/<change>/{proposal.md,design.md,tasks.md,specs/}`, changed files, and resolved `subagents.doc_writer` role instructions (if non-empty, per Flow Config Policy; never paste spec/design prose). Update only affected topic pages and `index_file` under `manual_dir` following `template_path` (never `git commit`).
   - **End-user-only boundary (default):** Permit user-facing CLI commands/flags, user-edited config keys/files, public APIs, workflows, copy-pasteable examples, and user-facing troubleshooting/recovery. Prohibit internal source/module file paths, private function/class/helper names, internal data structures, and internal code architecture unless explicitly overridden by `template_path` or resolved `subagents.doc_writer` instructions.

## Step 3: Independent Task-Completion Verification (Hard Gate)

Self-review and urgency never substitute for Step 3.

1. Dispatch a **fresh, independent higher-tier `self` verifier** resolved via `$POLICY_CLI resolve --band verifier --available "<live-csv>"` (strict floor: `Neon (High)` / `inherit` or `pro` min; never downgrade; `ceiling` audit requires confirmation) that did NOT write the change; forbid source/spec edits (not read-only `research` if checks need cache/temp writes).
2. Pass `<change>`, CLI fallback/non-disk directives inline, resolved `subagents.verifier` role instructions (if non-empty, per Flow Config Policy), `manual_dir`, `template_path`, resolved `subagents.doc_writer` override context (`override: none | template_path | doc_writer` plus concrete `doc_writer` instruction summary/`resolved_path`s when present), and paths `openspec/changes/<change>/{proposal.md,design.md,tasks.md,specs/,decisions/}` (plus `<parent-wave>/tasks.md` when present; never paste prose). Verifier must inspect `git status --short`, `git diff`, and untracked files, **freshly run** all checks + strict decision validation (plus `$POLICY_CLI validate --all --strict` ONLY if a model-policy YAML changed, and `$FLOW_CONFIG_CLI validate --all --strict` ONLY if a flow-config YAML changed in this change), audit Step 2 User's Manual accuracy against the real diff/tests (sanity-checking any `internal-only` skip and flagging unpermitted internal implementation-detail leakage—internal source/module paths, private symbols, internal data structures, or code architecture—unless explicitly overridden by `template_path` or resolved `doc_writer` instructions), and return:
   - **`VERDICT: PASS`:** Plain `Key:` lines only (no Markdown prose tables or raw stdout): `Tasks: N/N PASS (comma-separated IDs)`, `Specs: M/M requirements PASS`, `Manual: PASS (<updated files>)` or `Manual: SKIP verified (internal-only|off)`, `Workspace:` cleanliness, `Decisions: decisions.py validate --change <change> --strict -> exit 0 (K/K valid; completeness)`, `Checks:` `<cmd> -> exit 0`, `Gaps: None`, `VERDICT: PASS`.
   - **`VERDICT: FAIL`:** Omit PASS-row tables; report `Tasks:`/`Specs:` counts/IDs, `Manual:` status, `Decisions:`, `Checks:`, `[GAP-k] <task/req> | <file:line> | <expected vs observed> | <minimal fix hint> | <verify cmd>` (including missing/inaccurate docs, unjustified `internal-only` skips, or unpermitted leaked internals under `Manual:`), and `VERDICT: FAIL`.
3. **If `VERDICT: FAIL`:** Pass fix subagent only `attempt N`, current `[GAP-k]` bullets, affected files, artifact paths, and resolved `subagents.implementer` role instructions (if non-empty, per Flow Config Policy)—zero prior attempt logs—apply smart retry step-up (`next_band` after `1` failure on logic/spec/design gaps, `2` on mechanical misses), then dispatch a **fresh independent higher-tier `self` verifier** for mandatory **full-suite** (non-delta-only) re-verification on the final working tree until `VERDICT: PASS`. Never unilaterally descope (if `next_band` crosses `ceiling`, escalation exhausts, or descope is needed, render `[GAP-k]` / trade-offs and prompt via native picker with plain-text fallback and built-in `Other` hint: `(Recommended) Escalate to higher-tier model and retry` / `Descope failing item and update OpenSpec` / `Stop here for manual takeover`; descope still requires `openspec-update-change`, `attended`/`human` `verification` decision, strict re-validation, and re-verification).
4. Never enter Step 4 until fresh `VERDICT: PASS`; re-run Step 3 if any code/spec/manual file changes afterward.

## Step 4: Sync Specs, Archive Change & Update Parent Wave (If Present)

Enter Step 4 **only after** Step 3 returns `VERDICT: PASS`.

1. **Sync and archive `<change>`** (`openspec-sync-specs` / `openspec-archive-change`, or `openspec archive <change> --yes`): confirm `openspec/specs/` is clean (no leftover delta headers), `openspec/changes/<change>/` moved to `openspec/changes/archive/YYYY-MM-DD-<change>/`, and run `$DECISIONS_CLI sync --change <change>` (confirming `openspec/decisions/<change>/` + updated `INDEX.md`).
2. **If wave phase — update parent wave:** Mark this phase's task `- [x]` in `openspec/changes/<parent-wave>/tasks.md`. (Omit on standalone changes.)
3. **If wave phase and final phase (all tasks in `<parent-wave>/tasks.md` are `[x]`):** Run `openspec validate <parent-wave> --strict`, sync `<parent-wave>` delta specs, archive `<parent-wave>`, and run `$DECISIONS_CLI sync --change <parent-wave>`.
4. **Verify post-archive state:**
   ```bash
   openspec validate --specs --strict --report findings
   openspec validate --archived
   openspec list
   $DECISIONS_CLI validate --all --strict
   ```
5. **Still do NOT run `git commit`.**

## Step 5: Commit Plan Gate (Simple Auto-Commit vs. Mandatory Approval)

1. Inspect `git status --short` and `git diff --stat` (implementation, tests, manual, archive, `openspec/decisions/<change>/`, parent wave if present, main specs).
2. Build an ordered **Commit Plan** using **Conventional Commits** (`feat`, `fix`, `test`, `refactor`, `ci`, `chore`, `docs`):
   - Ordering: (1) logical code/test/tooling/manual commits; (2) **Standalone change:** archive & decision sync commit (with `openspec/decisions/<change>/`) -> spec sync commit; (3) **Non-final wave phase:** phase archive & decision sync commit (with `openspec/decisions/<change>/` and `<parent-wave>/tasks.md`) -> phase spec sync commit; (4) **Final wave phase:** phase archive/decisions -> phase spec sync -> parent wave archive/decisions (with completed `tasks.md` and `openspec/decisions/<parent-wave>/`) -> parent wave spec sync (combine spec syncs only if touching the same `openspec/specs/` file).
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

     ### 3. 🗂️ `chore(openspec): archive <change> and sync decisions`
     - `R` `openspec/changes/<change>/` → `openspec/changes/archive/YYYY-MM-DD-<change>/`
     - `A` `openspec/decisions/<change>/`
     - `M` `openspec/changes/<parent-wave>/tasks.md` *(wave phase only)*

     ### 4. 📐 `docs(openspec): sync <capability> capability to main specs`
     - `A` `openspec/specs/<capability>/spec.md`

     ### 🚫 Excluded / Untouched
     - `<path>` *(<reason>)*  *(or `None`)*
     ```
3. **Evaluate the Simple Footprint Auto-Commit Gate:**
   - **Auto-commit locally (unattended)** ONLY when **ALL** hold: (1) Step 3 `VERDICT: PASS` (0 gaps) and Step 4 checks/sync/archive cleanly passed; (2) `git status --short` has **zero** pre-existing/unrelated dirty files; (3) every touched path is strictly inside planned source files, related tests, routine topic pages inside `manual_dir`, and related OpenSpec artifacts (`openspec/changes/`, `openspec/specs/`, `openspec/decisions/`, excluding `openspec/model-policy.yaml`, `openspec/flow-config.yaml`, configured `template_path`, and configured project `subagents.*.files` paths); (4) **NONE** of the denylist triggers below apply; (5) local-only Conventional Commits (never `git push`, tags, amend, or history rewrite).
     - Before committing, record via `$DECISIONS_CLI add ... --validate` (`--mode unattended --actor agent --stage commit`, appends to `openspec/decisions/<change>/`).
   - **HARD STOP -> Present Commit Plan + Unattended Digest and wait for explicit user approval** whenever **ANY** hold:
     - Pre-existing or unrelated dirty files in `git status --short`.
     - Dependency manifests or lockfiles (`package.json`, `package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `Cargo.toml`, `Cargo.lock`, `pyproject.toml`, `requirements*.txt`, `poetry.lock`, `uv.lock`, `go.mod`, `go.sum`, `Gemfile*`, `pom.xml`, `build.gradle*`).
     - CI/CD workflows or pipelines (`.github/workflows/`, `.gitlab-ci.yml`, `.circleci/`).
     - Packaging, release, build-system, or install scripts.
     - Agent, policy, or repo config (`.agents/`, `.claude/`, `.gemini/`, `AGENTS.md`, `CLAUDE.md`, `openspec/model-policy.yaml`, `openspec/flow-config.yaml`, configured `template_path` e.g. `openspec/docs-template.md`, configured project `subagents.*.files` paths, `.gitignore`, `.editorconfig`, root lint/format/compiler configs).
     - **Any** file deletions or renames outside OpenSpec archive moves (`openspec/changes/<name>/` -> `openspec/changes/archive/YYYY-MM-DD-<name>/`).
     - Any `git push`, release tagging, commit amending, or history rewriting.
     - When stopping, append `$DECISIONS_CLI summary --change <change> --mode unattended --markdown` in the message body and invoke the native picker in the same turn (plain-text fallback; hint built-in `Other` for adjustments):
       - **If a wave phase has a concrete next unblocked sibling phase (or next unblocked wave if final phase) `<next-change>`:** `(Recommended) Approve, commit, and start <next-change>` / `Approve and commit locally` / `Leave changes uncommitted for now`.
       - **If final commit (no next unblocked phase/wave) or standalone change:** `(Recommended) Approve and commit locally` / `Leave changes uncommitted for now`.
       Never run `git add` or `git commit` before approval on a non-simple Commit Plan—even if urged upfront or mid-session ("wrap it up", "commit everything").
     - Once approved, record via `$DECISIONS_CLI add ... --validate` (`--mode attended --actor human --stage commit`) **before** committing.
4. **Execute commits and print branch-appropriate final handoff:**
   - Execute ordered local-only commits (including the Step 5 commit decision in `openspec/decisions/<change>/`), verify clean `git status --short` and `git log --oneline -n <count>`, and do **not** push or tag unless asked.
   - **If auto-committed (unattended):** Run `$DECISIONS_CLI summary --change <change> --mode unattended --markdown` and print the executed Commit Plan (with SHAs) alongside the unattended digest.
   - **If user-approved after HARD STOP:** Do **not** re-run `$DECISIONS_CLI summary` and do **not** reprint the already-presented Commit Plan or unattended digest; output only concise commit SHAs and subjects, clean `git status` confirmation, and a brief delta note only if the user requested adjustments. If the user selected `Approve, commit, and start <next-change>`, immediately transition to `<next-change>` (`apply-flow` Step 0 for next phase, or `plan-waves` Tier 2 for next wave) with all normal gates intact.

## Rationalizations to Reject

| Excuse | Reality |
|--------|---------|
| "I'll implement Step 1 directly in this higher-tier session to save a subagent call." | Delegate Step 1 to policy-routed `self` implementer(s) (`mechanical`..`complex_high` via `model_policy.py`); keep Step 3 at the strict `verifier` floor (`Neon High` / `inherit`). |
| "Parallel tracks overlap, hit `ceiling`, or need tier overrides—auto-dispatch anyway." | Overlapping files, `ceiling` (`requires_confirmation: true`) jumps, or unrequested tier overrides are Pre-Step 1 HARD STOP triggers. Present the Execution Plan and wait for confirmation. |
| "All tests passed and I checked it myself / user wants to skip Step 3." | Self-review and urgency never substitute for Step 3. Dispatch a fresh independent higher-tier `self` verifier until `VERDICT: PASS` (0 gaps). |
| "Only one manifest/CI/policy/dirty file changed—or user said 'commit everything'—auto-commit anyway." | Dirty trees, manifests/lockfiles, CI, packaging, `openspec/model-policy.yaml`, `openspec/flow-config.yaml`, `template_path`, configured project `subagents.*.files` paths, agent/repo config, and non-archive deletions/renames are Step 5 HARD STOP triggers requiring explicit approval. |
| "Reprint the full Commit Plan and unattended digest after approval for completeness." | Both were reviewed before approval and unattended decisions didn't change. Skip `decisions.py summary` and print only concise SHAs/subjects, clean `git status`, and any adjustment delta. |
| "Small open question—guess past Step 0 or code directly from handoff `proposal.md`." | Unsettled open questions, conflicting contracts, new dependencies, breaking API/scope changes, or standalone `isPlanningComplete: false` force interactive `openspec-explore`, and implementation requires `isPlanningComplete: true`. |
| "Skip `decisions.py` recording/syncing, skip Step 2 manual audit, or leave a completed parent wave un-archived." | Every gate decision MUST be recorded via `decisions.py`, Step 2 skips audited as `Manual:` in Step 3 alongside strict validation, synced via `decisions.py sync`, and completed parent waves archived in Step 4. |
| "The `openspec` CLI, `decisions.py`, `model_policy.py`, or `flow_config.py` failed—hand-move files or skip checks." | Unreadable `openspec-*` skill files auto-fallback to a working CLI, but a missing/broken `openspec` CLI, unrunnable `decisions.py`, or failing `model_policy.py` / `flow_config.py` / invalid YAML is an immediate HARD STOP. |

## Red Flags — STOP Immediately

- Auto-proceeding past Step 0 on a standalone change with `isPlanningComplete: false`, or on a wave phase with unsettled open questions, conflicting contracts, new dependencies, or breaking API/scope changes, or coding when `isPlanningComplete` is `false`.
- Skipping first-run policy onboarding when `configured: false`, auto-dispatching overlapping tracks or `ceiling`/tier overrides in Pre-Step 1, or implementing Step 1 directly on the orchestrator session.
- Skipping Step 2 User's Manual Sync silently on a user-facing change or fabricating an `internal-only` skip without recording the rationale for Step 3 verification.
- Entering Step 4 without a fresh independent Step 3 `VERDICT: PASS` (0 gaps) including `Manual:` audit and `$DECISIONS_CLI validate --change <change> --strict` (or downgrading Step 3 below the `verifier` floor).
- Archiving without `$DECISIONS_CLI sync --change <change>`, or on wave phases leaving `<parent-wave>/tasks.md` `[ ]` or a completed parent wave un-archived/un-synced.
- Running `git commit` before Step 4 or before recording the Step 5 commit decision, auto-committing any denylist item (including `openspec/model-policy.yaml`, `openspec/flow-config.yaml`, `template_path`, and configured project `subagents.*.files` paths) or dirty tree, or pushing/tagging unasked.
- Continuing past a missing/broken `openspec` CLI, unrunnable `decisions.py`, or invalid/unrunnable `model_policy.py` / `flow_config.py` instead of stopping and notifying the user.
