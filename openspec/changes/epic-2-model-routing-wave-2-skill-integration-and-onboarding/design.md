# Design: Wave 2 — Skill Integration, First-Run Onboarding & Benchmark Hardening

## Context

Wave 1 (`epic-2-model-routing-wave-1-policy-config-and-resolver`, now archived with `model-policy-cli` synced to `openspec/specs/model-policy-cli/spec.md`) delivered the zero-dependency Python 3 stdlib CLI `skills/apply-wave/scripts/model_policy.py` supporting `init`, `show`, `resolve`, and `validate --strict` across six uniform capability bands (`mechanical`, `routine`, `complex`, `complex_high`, `verifier`, `ceiling`), layered per-field merge (`built-in` < `~/.config/openspec-flow/model-policy.yaml` < `openspec/model-policy.yaml`), `Orchestrator (*)` leaf exclusion, and deterministic live-enum + abstract-tier fallback.

Wave 2 integrates `model_policy.py` into `skills/apply-wave/SKILL.md`, synchronizes `skills/plan-waves/SKILL.md` and `README.md`, updates `openspec/specs/{wave-execution-autonomy,token-footprint-benchmarking}/spec.md`, updates `tests/token_benchmark.py` and `tests/test_token_benchmark.py` structural anchors and strip tests, and refreshes `docs/benchmarks/token-baseline.json` under the Effectiveness-First Guardrail.

## Goals / Non-Goals

**Goals:**
- Replace `apply-wave`'s rigid static 4-row `Model Tier Policy` table with a compact, policy-driven **Model Tier & Routing Policy** backed by `model_policy.py`, keeping `skills/apply-wave/SKILL.md` lean and single-file.
- Implement the one-time first-run onboarding gate when `model_policy.py show --json` reports `configured: false`, presenting the live routing preview and editable file paths with 3 concrete terminal choices (plus built-in `Other` for inline tweaks).
- Enable autonomous per-track right-sizing (`mechanical`, `routine`, `complex`, `complex_high`) up to the policy cost ceiling, while keeping a Pre-Step 1 HARD STOP for overlapping tracks, ambiguous ordering, ceiling-band jumps (`requires_confirmation: true`), or explicit review requests.
- Explicitly authorize passing resolved live `invoke_subagent` `Model (Effort)` strings (when present in the live tool enum) up to the policy ceiling, with seamless fallback to `flash_lite`/`flash`/`pro`/`inherit` when unavailable (Workspace/Enterprise, partner main model, Claude Code, OpenCode, Codex) and `/swarm` support via `swarm(action: "models")`.
- Enforce the strict Step 2 flagship verifier floor (`verifier` band), 1-fail smart retry step-up on logic/spec/design gaps (2 on mechanical misses), fail-fast policy validation via `show`/`resolve` (running `model_policy.py validate --all --strict` in Step 2 only when a policy YAML changed in the phase), and Step 4 denylist protection for project `openspec/model-policy.yaml`.
- Synchronize `skills/plan-waves/SKILL.md`, `README.md`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, and plugin packaging checks.

**Non-Goals:**
- Extracting `references/*.md` files from `SKILL.md` (must remain single-file per `workflow-token-efficiency`).
- Changing `model_policy.py`'s tested schema or CLI contract from Wave 1 (only consume it cleanly).
- Touching pre-existing untracked `HANDOFF.md`.

## Decisions

### D1. Compact `apply-wave` Policy Section & Explicit Live-Enum Authorization
- **Choice:** Retain the heading `## Model Tier Policy` (preserving anchor clarity while upgrading its content) with:
  - `POLICY_CLI="python3 <skill-dir>/scripts/model_policy.py"` (hard stop if unrunnable, mirroring `$DECISIONS_CLI`).
  - Compact 6-band signal rubric:
    - `mechanical` (boilerplate, fixtures, docs, config, renames) -> `Helium/Hydrogen (Medium)` / `flash_lite`
    - `routine` (settled contracts, standard features/tests) -> `Helium/Hydrogen (High)` / `flash`
    - `complex` (multi-file logic, state, subtle edge cases) -> `Neon (Medium)` / `pro`
    - `complex_high` (coupled cross-module logic, high-risk refactors) -> `Neon (High)` / `pro`
    - `verifier` (Step 2 strict flagship floor, never downgraded) -> `Neon (High)` / `inherit`/`pro`
    - `ceiling` (HARD STOP confirmation: `Neon (XHigh)` / `Carbon` / `requires_confirmation: true`)
  - Explicit authorization note: invoking `apply-wave` explicitly authorizes passing the exact live `invoke_subagent` `Model (Effort)` string returned by `$POLICY_CLI resolve --band <band> --available "<live-csv>"` (or `/swarm` via `swarm(action: "models")`) for auto-dispatchable bands (`requires_confirmation: false`), excluding `Orchestrator (*)` for leaf subagents unless requested, and falling back automatically to `flash_lite`/`flash`/`pro`/`inherit` when exact entries are absent.
  - First-run onboarding gate: before Pre-Step 1 dispatch, run `$POLICY_CLI show --available "<live-csv>" --json`. If `configured: false`, render the preview table, cost ceiling, and editable paths (`~/.config/openspec-flow/model-policy.yaml`, optional `openspec/model-policy.yaml`) in the message body and prompt via native picker (plain-text fallback; built-in `Other` hint for tweaks):
    1. `(Recommended) Save user-global policy (~/.config/openspec-flow/model-policy.yaml) and continue`
    2. `Save project policy (openspec/model-policy.yaml) and continue`
    3. `Use built-in defaults for this run without saving`
    Run `$POLICY_CLI init --global` or `--project` (applying any `Other` edits and validating via `--strict`), record an `attended`/`human` decision, and proceed without reprinting the preview table. When `configured: true`, proceed silently.
- **Rationale:** Keeps Surface 1 compact (offloading full YAML details to `model_policy.py`) while directly answering `invoke_subagent`'s schema requirement for explicit authorization of exact picker models.

### D2. Pre-Step 1, Step 2 Verifier Floor, Smart Retry Step-Up & Validation Hygiene
- **Choice:**
  - **Pre-Step 1:** Classify each track's band objectively and call `$POLICY_CLI resolve --band <band> --available "<live-csv>"`. Auto-dispatch when `tasks.md` passed `openspec validate --strict`, scopes/order are unambiguous, and all resolved tracks have `requires_confirmation: false` (recording `unattended`/`agent` `dispatch` decision with bands, models, and `exact|fallback` source). Trigger Pre-Step 1 HARD STOP on overlapping files, ambiguous ordering, any `requires_confirmation: true` (`ceiling`) jump, or explicit user review request.
  - **Step 2 Verifier Floor & Smart Retry:** Always resolve Step 2 via `$POLICY_CLI resolve --band verifier --available "<live-csv>"` (never below `Neon High` / `inherit`/`pro`; jumping to `ceiling` requires confirmation). On `VERDICT: FAIL`, step up immediately to `next_band` after 1 failed attempt for logic/spec/design `[GAP-k]` items (2 attempts on same band only for mechanical misses), stopping for confirmation if `next_band` crosses into `ceiling`.
  - **Validation Hygiene:** Rely on fail-fast validation inside `$POLICY_CLI show`/`resolve` during Step 0/Pre-Step 1 (stopping immediately with `file:line` diagnostics on malformed YAML); run `$POLICY_CLI validate --all --strict` in Step 2 ONLY when `openspec/model-policy.yaml` (or a policy file) was created/modified in that phase.
- **Rationale:** Maximizes first-pass accuracy and verification rigor while adding zero redundant Step 2 CLI invocations on standard phases.

### D3. Step 4 Denylist & Sibling Skill Synchronization
- **Choice:**
  - Add `openspec/model-policy.yaml` explicitly to `apply-wave` Step 4's Simple Footprint denylist alongside agent/repo config, so any repo-level policy edit requires explicit Commit Plan approval (while user-global `~/.config/openspec-flow/model-policy.yaml` is outside git and never triggers a stop).
  - Update `skills/plan-waves/SKILL.md` Tier 3 workflow summary (`Step 1 [Policy]: Hybrid Plan -> model_policy.py -> openspec apply + check`, `Step 2 [Neon+]: Fresh verifier floor + decisions.py validate -> VERDICT: PASS`) and `README.md` (mentioning bundled `model_policy.py` alongside `decisions.py`).
- **Rationale:** Protects repo-level routing policies with the same review discipline as `AGENTS.md` and `.gemini/`, and keeps sibling docs strictly aligned.

### D4. Structural Anchors, Strip Tests & Baseline Refresh (`tests/token_benchmark.py`)
- **Choice:**
  - Keep existing safety anchor names intact where possible and expand `_APPLY_WAVE_ANCHORS` in `tests/token_benchmark.py` (and corresponding strip tests in `tests/test_token_benchmark.py`) to verify:
    - `model_tier_policy`: `Model Tier Policy`, `model_policy.py` / `$POLICY_CLI`, `Hydrogen`, `flash`, `Neon`, `inherit|pro`, and `fallback` (`flash_lite`/`flash`/`pro`/`inherit`).
    - `pre_step_1_overlap_and_tier_stop`: `Pre-Step 1` Execution Plan gate, overlapping files / ambiguous ordering, `ceiling` / `requires_confirmation` stop trigger (replacing rigid `tier override` stop with ceiling/confirmation stop), and `HARD STOP` confirmation wait.
    - New anchor `model_policy_onboarding_and_escalation`: first-run onboarding preview/confirm (`configured: false` / `~/.config/openspec-flow/model-policy.yaml`), verifier floor, and 1-fail logic-gap retry step-up (`next_band`).
  - Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` after verifying Surface 1 remains lean and Effectiveness-First invariants pass 100%.
- **Rationale:** Guarantees future prompt edits cannot accidentally strip configurable routing, onboarding, fallback, ceiling protection, or verifier-floor invariants.

### D5. Atomic Phase Decomposition
Decompose Wave 2 (`epic-2-model-routing-wave-2`) into 2 atomic phases:
1. **`epic-2-model-routing-wave-2-phase-1-skill-integration-and-onboarding`**
   - Update `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, and `README.md` per D1–D3.
   - Verify with `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check`.
2. **`epic-2-model-routing-wave-2-phase-2-anchors-benchmarks-and-sync`**
   - Update `tests/token_benchmark.py` and `tests/test_token_benchmark.py` per D4, refresh `docs/benchmarks/token-baseline.json`, and run the full verification suite (`tests/`, `skills/apply-wave/scripts/`, `token_benchmark.py --check`, `sync_plugin.py`, `validate_plugin.py --strict`, `package_codex.py --check`).

## Risks / Trade-offs

- **Surface 1 token delta in Phase 1 before Phase 2 baseline refresh:** Updating `skills/apply-wave/SKILL.md` in Phase 1 will temporarily shift `model_tier_policy` / `pre_step_1_overlap_and_tier_stop` anchor regexes or Surface 1 est_tokens until Phase 2 updates `tests/token_benchmark.py` and refreshes `docs/benchmarks/token-baseline.json`. **Mitigation:** Keep Phase 1 wording tightly compacted (targeting near-zero or small positive delta) and clearly separate plugin validation (Phase 1) from benchmark anchor/baseline update (Phase 2).
- **Non-echo discipline on onboarding gate:** Repeating the rendered 6-band preview table after user confirmation wastes tokens. **Mitigation:** Explicitly enforce Post-confirmation non-echo on the first-run onboarding gate in `apply-wave`.
