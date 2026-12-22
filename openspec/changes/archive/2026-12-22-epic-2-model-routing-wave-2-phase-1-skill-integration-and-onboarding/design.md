# Design: Wave 2 Phase 1 — Skill Integration & First-Run Onboarding

## Context

This phase integrates `skills/apply-wave/scripts/model_policy.py` into `skills/apply-wave/SKILL.md`, synchronizes `skills/plan-waves/SKILL.md`, and updates `README.md`, realizing Decisions D1–D3 of parent wave `openspec/changes/epic-2-model-routing-wave-2-skill-integration-and-onboarding/design.md` while keeping both skills strictly single-file and compact.

## Target Edits

### 1. `skills/apply-wave/SKILL.md`
- **Overview flow diagram:** Update Step 1 label from `[Hydrogen High/Mid]` to `[Policy: mechanical..complex_high]` and Step 2 label to `[Neon High+ verifier floor]`, noting 1-fail logic-gap retry step-up.
- **`## Model Tier Policy` (keep heading intact):**
  - Define `POLICY_CLI="python3 <skill-dir>/scripts/model_policy.py"` (layered config: `~/.config/openspec-flow/model-policy.yaml` global default < optional `openspec/model-policy.yaml` project override; editable anytime; HARD STOP if `model_policy.py` cannot run or active YAML fails validation).
  - Compact 6-band signal table:
    - `mechanical`: boilerplate, fixtures, docs, config, renames -> `Helium/Hydrogen (Medium)` | fallback `flash_lite`
    - `routine`: settled contracts, standard features/tests -> `Helium/Hydrogen (High)` | fallback `flash`
    - `complex`: multi-file logic, state, subtle edge cases -> `Neon (Medium)` | fallback `pro`
    - `complex_high`: coupled cross-module logic, high-risk refactors -> `Neon (High)` | fallback `pro`
    - `verifier` (Step 2 strict floor, never downgraded): independent full-suite audit -> `Neon (High)` | fallback `inherit`/`pro`
    - `ceiling` (HARD STOP confirmation): `Neon (XHigh)` / `Carbon` (`requires_confirmation: true`) -> fallback `pro`
  - **Runtime resolution & authorization:** Invoking `apply-wave` explicitly authorizes passing the exact live `invoke_subagent` `Model (Effort)` value returned by `$POLICY_CLI resolve --band <band> --available "<live-csv>"` (or `/swarm` via `swarm(action: "models")`) for bands with `requires_confirmation: false`. `Orchestrator (*)` variants are excluded for leaf subagents unless requested (`--allow-orchestrator`). When exact picker entries are unavailable (Workspace/Enterprise, partner main model, Claude Code, OpenCode, Codex), resolution automatically falls back to `flash_lite`/`flash`/`pro`/`inherit` (or harness equivalent).
  - **First-run onboarding gate:** Before Pre-Step 1 dispatch, run `$POLICY_CLI show --available "<live-csv>" --json` (fail-fast on invalid YAML). If `configured: false`, render the resolved 6-band preview, cost ceiling, and editable file paths in the message body and invoke the native picker (plain-text fallback; built-in `Other` hint for single-turn tweaks):
    - `(Recommended) Save user-global policy (~/.config/openspec-flow/model-policy.yaml) and continue`
    - `Save project policy (openspec/model-policy.yaml) and continue`
    - `Use built-in defaults for this run without saving`
    Run `$POLICY_CLI init --global` or `--project` (applying any `Other` tweaks + `$POLICY_CLI validate --all --strict`), record an `attended`/`human` decision, and proceed without reprinting the preview table (post-confirmation non-echo). When `configured: true`, proceed silently.
- **Step 1 (Pre-Step 1 Execution Plan & Dispatch):**
  - Classify each single or disjoint parallel track into a capability band (`mechanical` / `routine` / `complex` / `complex_high` / `ceiling`) and resolve via `$POLICY_CLI resolve --band <band> --available "<live-csv>"`.
  - Auto-dispatch when `tasks.md` passed `openspec validate <phase> --strict`, scopes/order are unambiguous, and all tracks resolve with `requires_confirmation: false` (record `unattended`/`agent` `dispatch` decision capturing split, bands, resolved models, and `exact|fallback` source).
  - HARD STOP -> Present Execution Plan and wait for user confirmation on overlapping files, ambiguous ordering, any `ceiling` / `requires_confirmation: true` jump or unrequested tier override, or explicit review request. Preserve Post-confirmation non-echo!
  - Dispatch Step 1 `self` implementer(s) using the resolved model (or `/swarm` exact pin) with the existing path-referenced context boundary and 5-field return.
  - Smart retry escalation: step up immediately to `next_band` after 1 failed attempt on logic/spec/design `[GAP-k]` items (2 attempts on same band only for mechanical misses), pausing for confirmation if `next_band` crosses into `ceiling`.
- **Step 2 (Independent Verification):**
  - Always resolve via `$POLICY_CLI resolve --band verifier --available "<live-csv>"` (strict flagship floor: `Neon (High)` / `inherit`/`pro` min; never scale down; `ceiling` audit requires confirmation).
  - Run `$POLICY_CLI validate --all --strict` in Step 2 ONLY if a policy YAML (`openspec/model-policy.yaml` or global) was created/modified during the phase (otherwise fail-fast `show`/`resolve` already validated active layers).
  - On `VERDICT: FAIL`, apply smart retry step-up (`logic_gap_step_up_after: 1`, `mechanical_miss_step_up_after: 2`) and prompt via native picker when crossing `ceiling` or after escalation failure.
- **Step 4 (Commit Plan Gate):**
  - Explicitly include `openspec/model-policy.yaml` in the Simple Footprint denylist (requiring explicit Commit Plan approval).
- **Rationalizations & Red Flags:**
  - Keep every existing safety row intact while updating the Step 1 delegation, ceiling/override stop, onboarding, and `model_policy.py` failure rows cleanly.
- **Critical Hygiene Checks:**
  - Every `scripts/` reference MUST be prefixed with `python3` (for `scripts/validate_plugin.py --strict`).
  - Keep ALL existing non-echo phrases (`Post-alignment non-echo`, `Post-confirmation non-echo`, `do **not** reprint`) and interactive gate anchors (`ask_question`, `request_user_input`, `plain-text fallback`, `Terminal actions only`, `(Recommended) Approve, commit, and start <next-change>`) intact!
  - Keep edits lean and crisp to respect the Effectiveness-First Surface 1 token budget.

### 2. `skills/plan-waves/SKILL.md`
- Update the Tier 3 box inside `## Workflow Loop` to reflect policy-routed Step 1 (`model_policy.py` / bands) and Step 2 verifier floor (`Neon High+`), keeping all existing `plan-waves` anchors (`Step 4: Simple -> auto-commit...`, `Naming Contract`, `proposal-only`, `--from-session`, non-echo rules) 100% intact.

### 3. `README.md`
- Under `## Included Skills` (`apply-wave`) and `## Prerequisites` / `## Maintenance`, briefly note the bundled zero-dependency Python 3 `model_policy.py` CLI (`python3 skills/apply-wave/scripts/model_policy.py`) alongside `decisions.py` and the layered `~/.config/openspec-flow/model-policy.yaml` + optional `openspec/model-policy.yaml` configuration.

## Verification Plan
- `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`
- `python3 scripts/sync_plugin.py --root .`
- `python3 scripts/validate_plugin.py --root . --strict`
- `python3 scripts/package_codex.py --root . --check`
