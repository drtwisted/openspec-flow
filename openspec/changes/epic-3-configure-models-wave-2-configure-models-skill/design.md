# Design: Wave 2 — `configure-models` Skill, Cross-Links, Benchmarks & Plugin Sync

## Context

See parent epic [design.md](file:///Users/shyguy/playground/openspec-flow/openspec/changes/epic-3-configure-models/design.md) and Wave 2 [proposal.md](file:///Users/shyguy/playground/openspec-flow/openspec/changes/epic-3-configure-models-wave-2-configure-models-skill/proposal.md).

Wave 1 (`2026-12-24-epic-3-configure-models-wave-1-policy-cli-mutations`) delivered the full 9-command stdlib-only `skills/apply-wave/scripts/model_policy.py` CLI (`presets`, `init`, `set`, `unset`, `reset`, `validate`, `resolve`, `show --layers`, `diff`), passing 39 script tests and 29 repo tests. Wave 2 builds the user-facing `configure-models` skill on top of that settled CLI contract, wires discoverability cross-links into `apply-wave`, `README.md`, and `agent-plugin.json`, hardens `tests/token_benchmark.py` with 5 structural anchors + strip tests, refreshes `docs/benchmarks/token-baseline.json`, and syncs/validates all four plugin targets (`claude-code`, `opencode`, `codex`, `antigravity`).

## Goals / Non-Goals

**Goals:**
- Ship a concise, single-file, harness-agnostic `skills/configure-models/SKILL.md` plus `skills/configure-models/agents/openai.yaml` that wraps `model_policy.py` behind an intuitive Status-First Dashboard + Action Hub + Direct-Intent Shortcut wizard.
- Enforce dry-run previews before every disk write, strict `verifier` flagship floor and `ceiling` confirmation guardrails, clean sparse project override management (`openspec/model-policy.yaml`), multi-harness guidance (exact live Gemini enums vs. abstract tiers), and no-auto-commit project-policy git discipline.
- Cross-link `configure-models` concisely from `skills/apply-wave/SKILL.md` onboarding, `README.md`, and `agent-plugin.json` without inflating `apply-wave` beyond token budgets.
- Add 5 Effectiveness-First structural anchors and strip tests for `configure-models` in `tests/token_benchmark.py` and `tests/test_token_benchmark.py`, refresh `docs/benchmarks/token-baseline.json`, and pass `sync_plugin.py`, `validate_plugin.py --strict`, and `package_codex.py --check`.

**Non-Goals:**
- Changing `skills/apply-wave/scripts/model_policy.py` CLI behavior (already finalized and archived in Wave 1).
- Modifying `skills/plan-waves/SKILL.md` or introducing third-party Python/Node dependencies.
- Cutting a GitHub release or bumping `agent-plugin.json` version (handled separately by `scripts/release.py`).

## Decisions

### D1. Wizard Flow: Status-First Dashboard + Action Hub + Direct-Intent Shortcut
- **Choice:** `skills/configure-models/SKILL.md` follows a compact 4-step workflow:
  1. **Inspect State & Harness Mode:** Locate sibling `model_policy.py` (`skills/apply-wave/scripts/model_policy.py`, `.agents/skills/apply-wave/scripts/model_policy.py`, or global plugin install; **HARD STOP** if missing/broken or active YAML invalid, offering recovery/reset guidance). Run `$POLICY_CLI show --layers --available "<live-csv>"` (and `$POLICY_CLI diff --available "<live-csv>"` when `configured: true`).
  2. **Route Intent:**
     - **Direct-intent shortcut:** If the user already requested a concrete action (e.g., "set global to economy", "override project complex to Neon High", "reset project overrides", "show diff"), skip the menu and go straight to Step 3 (`--dry-run` preview or read-only output).
     - **Interactive Action Hub:** Render the compact status dashboard (status, active global/project paths, harness mode, 6-band table with layer provenance) directly above a native interactive picker (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`; plain-text fallback; built-in `Other` hint) with 4 terminal options:
       - `(Recommended) Apply a named preset (economy / balanced / quality)` (or `Set up global policy with a preset (economy / balanced / quality)` when `configured: false`)
       - `Fine-tune bands, confirmation gates, retry thresholds, or excludes`
       - `Manage sparse project overrides (openspec/model-policy.yaml)`
       - `Simulate live vs. fallback routing and inspect diff (read-only)`
  3. **Preview (`--dry-run`), Confirm & Apply:** For any mutating action (`init --preset`, `set`, `unset`, `reset`), run `--dry-run` first, render the resulting YAML / layer delta in the message body, confirm via native picker (`(Recommended) Apply this change` / `Cancel without writing`; built-in `Other` for inline tweaks), execute the atomic CLI mutation, run `$POLICY_CLI validate --all --strict`, and emit a concise confirmation summary without reprinting the dry-run preview (**Non-Echo**).
  4. **Project-Policy Git Discipline:** When `openspec/model-policy.yaml` is created, modified, or deleted, note its `git status` state and leave it **uncommitted by default** (respecting `apply-wave` Step 4's auto-commit denylist); never run `git add` or `git commit` unless the user explicitly asks and approves.
- **Rationale:** Balances 1-turn speed for power users with clear guided discovery for first-time setup, while guaranteeing every disk write is previewed and strictly validated.

### D2. Multi-Harness Capability Detection & Guidance
- **Choice:** Include an explicit compact **Multi-Harness Guidance** section inside `skills/configure-models/SKILL.md`:
  - **Live exact-enum sessions** (e.g., Antigravity personal Gemini sessions exposing exact `Gemini Helium/Hydrogen/Neon/Carbon (Effort)` picker strings): pass the live comma-separated model list to `--available` so `show`, `presets`, and `diff` display exact selections; explain that `prefer` sets priority order and `fallback` acts as safety net.
  - **Abstract-only / alternate harnesses** (Claude Code, OpenCode, Codex, Workspace/Enterprise, partner main models): omit `--available` (or pass only abstract tiers), explicitly state that live dispatch uses each band's `fallback` (`flash_lite`, `flash`, `pro`, `inherit`), `requires_confirmation`, and `retry_escalation`, while `prefer` chains remain portable for exact-enum environments.
- **Rationale:** Eliminates confusion across all four plugin targets without bloating the prompt with vendor-specific boilerplate.

### D3. Minimal `apply-wave` Cross-Link, `README.md` & `agent-plugin.json` Sync
- **Choice:**
  - In `skills/apply-wave/SKILL.md`, append a concise clause to the `First-run onboarding gate` bullet pointing users to `configure-models` (`or invoke configure-models anytime to pick presets, tune bands, or manage sparse project overrides`) — under ~20 tokens so `apply-wave` stays comfortably within Surface 1 thresholds.
  - In `README.md`, list `configure-models` under `## Included Skills` and update manual/Codex/Claude copy notes to include `skills/configure-models` alongside `plan-waves` and `apply-wave`.
  - In `agent-plugin.json`, update `description` to mention configurable model routing and add `"model-routing"` to `keywords`, then sync all target manifests via `python3 scripts/sync_plugin.py --root .`.
- **Rationale:** Ensures complete discoverability across docs and all four harnesses with minimal token footprint impact on `apply-wave`.

### D4. Five `configure-models` Effectiveness-First Benchmark Anchors
- **Choice:** Add `_CONFIGURE_MODELS_ANCHORS` to `tests/token_benchmark.py` and register `"configure-models": _CONFIGURE_MODELS_ANCHORS` in `evaluate_effectiveness_invariants`:
  1. `policy_cli_and_hard_stop`: references sibling `model_policy.py` / `$POLICY_CLI` subcommands (`presets`, `init`, `set`, `unset`, `reset`, `show`, `diff`, `validate`) and a `HARD STOP` when `python3` or `model_policy.py` cannot run.
  2. `dry_run_preview_and_interactive_prompting`: mandates `--dry-run` preview before writes, native interactive question tool preference (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`) with plain-text fallback, and post-confirmation non-echo.
  3. `verifier_floor_and_ceiling_guardrails`: enforces strict `verifier` flagship floor (never downgraded to `flash`/`flash_lite`/`Helium`/`Hydrogen`) and `ceiling` (`requires_confirmation: true`) cost-gate awareness.
  4. `sparse_project_overrides_and_reset`: covers `~/.config/openspec-flow/model-policy.yaml` global vs. sparse `openspec/model-policy.yaml` project overrides and clean `unset`/`reset` removal.
  5. `multi_harness_fallback_and_git_discipline`: covers abstract fallback tiers (`flash_lite`, `flash`, `pro`, `inherit`) for non-exact-enum harnesses and leaving `openspec/model-policy.yaml` uncommitted by default (no auto-commit).
  Add matching strip tests in `tests/test_token_benchmark.py` and refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json`.
- **Rationale:** Matches the exact Effectiveness-First invariant architecture protecting `apply-wave` and `plan-waves`.

### D5. Atomic Phase Decomposition
Decompose Wave 2 into 2 sequential, independently testable Tier 3 phases:

```text
epic-3-configure-models-wave-2-configure-models-skill
  |-- Phase 1: epic-3-configure-models-wave-2-phase-1-skill-and-cross-links
  |     Scope: skills/configure-models/SKILL.md,
  |            skills/configure-models/agents/openai.yaml,
  |            1-line cross-link in skills/apply-wave/SKILL.md,
  |            README.md updates, and agent-plugin.json metadata update
  |
  v (Depends on Phase 1)
  |-- Phase 2: epic-3-configure-models-wave-2-phase-2-benchmarks-and-plugin-sync
        Scope: tests/token_benchmark.py (_CONFIGURE_MODELS_ANCHORS),
               tests/test_token_benchmark.py (strip tests),
               scripts/sync_plugin.py manifest sync,
               docs/benchmarks/token-baseline.json refresh,
               and full validation/packaging/unittest pass
```

## Risks / Trade-offs

- **Surface 1 baseline jump between Phase 1 and Phase 2:** Adding `skills/configure-models/SKILL.md` in Phase 1 will temporarily raise total `surface_1_skills` tokens over the committed 2-skill baseline until Phase 2 refreshes `docs/benchmarks/token-baseline.json`. -> **Mitigation:** Phase 1 verifies existing `apply-wave` and `plan-waves` anchors plus `validate_plugin.py` / `unittest` (excluding baseline delta check until Phase 2), and Phase 2 adds `_CONFIGURE_MODELS_ANCHORS`, refreshes `docs/benchmarks/token-baseline.json`, and verifies `tests/token_benchmark.py --check` exits 0 with zero warnings.
- **Step 4 non-simple footprint triggers:** Phase 1 touches `agent-plugin.json` and Phase 2 touches synced manifests (`package.json`, `.claude-plugin/`, `.antigravity-plugin/`, `.codex-plugin/`, `.opencode/`), which are Step 4 Commit Plan HARD STOP triggers requiring explicit human approval. -> **Mitigation:** Expected and enforced naturally by `apply-wave` Step 4.
