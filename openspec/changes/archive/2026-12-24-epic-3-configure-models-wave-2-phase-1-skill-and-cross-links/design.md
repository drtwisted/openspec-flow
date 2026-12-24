# Design: Wave 2 Phase 1 — `configure-models` Skill, Metadata & Cross-Links

## Context

See parent Wave 2 [design.md](file:///Users/shyguy/playground/openspec-flow/openspec/changes/epic-3-configure-models-wave-2-configure-models-skill/design.md) and Phase 1 [proposal.md](file:///Users/shyguy/playground/openspec-flow/openspec/changes/epic-3-configure-models-wave-2-phase-1-skill-and-cross-links/proposal.md).

Phase 1 authors the new `skills/configure-models/` skill (`SKILL.md` + `agents/openai.yaml`), adds the concise cross-link inside `skills/apply-wave/SKILL.md`, and updates `README.md` and `agent-plugin.json`. Phase 2 will follow immediately to add `_CONFIGURE_MODELS_ANCHORS` + strip tests in `tests/token_benchmark.py` / `tests/test_token_benchmark.py`, run `scripts/sync_plugin.py --root .`, and refresh `docs/benchmarks/token-baseline.json`.

## Goals / Non-Goals

**Goals:**
- Author a lean, single-file, harness-agnostic `skills/configure-models/SKILL.md` (target ~110–150 lines, zero `references/*.md` files) satisfying all 5 Wave 2 Effectiveness-First contracts:
  1. Sibling `model_policy.py` CLI discovery & all 9 subcommands (`presets`, `init`, `set`, `unset`, `reset`, `show --layers`, `diff`, `resolve`, `validate --strict`) + immediate `HARD STOP` if `python3` or `model_policy.py` cannot run or active YAML fails validation.
  2. Status-First Dashboard + 4-action Interactive Hub + Direct-Intent Shortcut, mandatory `--dry-run` preview before every disk write, native interactive gate prompting (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`) with plain-text fallback, and post-confirmation non-echo.
  3. Strict `verifier` flagship floor (never downgraded to `flash`/`flash_lite`/`Helium`/`Hydrogen`) and `ceiling` (`requires_confirmation: true`) cost-gate guardrails.
  4. Global (`~/.config/openspec-flow/model-policy.yaml`) vs. sparse project override (`openspec/model-policy.yaml`) workflows plus clean `unset` / `reset` removal.
  5. Multi-harness guidance contrasting exact live Gemini `Model (Effort)` enums against abstract fallback tiers (`flash_lite`, `flash`, `pro`, `inherit`) across Claude Code, OpenCode, Codex, Workspace/Enterprise, and partner models, PLUS explicit git discipline leaving `openspec/model-policy.yaml` uncommitted by default (no auto-commit).
- Author `skills/configure-models/agents/openai.yaml` matching the exact schema of `skills/plan-waves/agents/openai.yaml` and `skills/apply-wave/agents/openai.yaml`.
- Add a concise 1-line cross-link inside `skills/apply-wave/SKILL.md`'s first-run onboarding bullet without regressing any existing `apply-wave` structural anchors.
- Update `README.md` (`Included Skills`, manual/Codex/Claude copy notes) and `agent-plugin.json` (`description` + `"model-routing"` keyword).

**Non-Goals:**
- Modifying `skills/apply-wave/scripts/model_policy.py`, `tests/token_benchmark.py`, `docs/benchmarks/token-baseline.json`, or generated target manifests (manifest sync and baseline refresh happen in Phase 2).

## Implementation Details

### 1. `skills/configure-models/SKILL.md` Structure
- YAML frontmatter:
  - `name: configure-models`
  - `description:` concise trigger description covering setting up, inspecting, simulating, fine-tuning, or resetting global (`~/.config/openspec-flow/model-policy.yaml`) and per-project (`openspec/model-policy.yaml`) subagent model routing across harnesses.
- Compact sections:
  1. `## Overview & CLI Discovery`: sibling `model_policy.py` discovery (`skills/apply-wave/scripts/model_policy.py`, `.agents/skills/apply-wave/scripts/model_policy.py`, or global plugin install), `POLICY_CLI="python3 <apply-wave-skill-dir>/scripts/model_policy.py"`, and immediate **HARD STOP** (native picker with plain-text fallback: `(Recommended) Retry after I fix the environment` / `Stop workflow here`) if `python3` or `model_policy.py` cannot run. When active YAML fails `validate --strict`, report the `file:line` diagnostic and offer safe recovery (`reset --global` / `reset --project` / manual fix) via picker.
  2. `## Multi-Harness Guidance`: exact live-enum detection (`--available "<live-csv>"` on Antigravity personal Gemini sessions exposing `Gemini Helium/Hydrogen/Neon/Carbon (...)`) vs. abstract-only/alternate harnesses (Claude Code, OpenCode, Codex, Workspace/Enterprise, partner models) where `fallback` (`flash_lite`, `flash`, `pro`, `inherit`), `requires_confirmation`, and `retry_escalation` govern active routing while `prefer` chains remain portable.
  3. `## Interactive Prompting & Guardrails`: prefer `ask_question`, `AskUserQuestion`, `question`, `request_user_input` with plain-text fallback; render dashboard/preview above picker; terminal actions only (`(Recommended)` first, unnumbered, no manual `Other`, built-in `Other` hint); post-confirmation **non-echo** (do not reprint already-confirmed dry-run YAML or tables). Explicitly state strict `verifier` flagship floor (never `flash`/`flash_lite`/`Helium`/`Hydrogen`) and `ceiling` (`requires_confirmation: true`) cost-gate invariants.
  4. `## Workflow`:
     - **Step 1 — Inspect & Route:** Run `$POLICY_CLI show --layers --available "<live-csv>"` (and `diff --available "<live-csv>"` when configured). If the user already specified a concrete request (Direct-Intent Shortcut), jump straight to Step 2; otherwise render the compact status dashboard + harness mode and invoke the 4-action hub picker:
       - `(Recommended) Apply a named preset (economy / balanced / quality)` (or `Set up global policy with a preset (economy / balanced / quality)` when unconfigured)
       - `Fine-tune bands, confirmation gates, retry thresholds, or excludes`
       - `Manage sparse project overrides (openspec/model-policy.yaml)`
       - `Simulate live vs. fallback routing and inspect diff (read-only)`
     - **Step 2 — Dry-Run Preview & Confirm:** Map intent to exact `model_policy.py` commands (`presets`, `init --global|--project --preset <name> --force`, `set --global|--project <key> <val...> [--append|--remove]`, `unset --global|--project <key>`, `reset --global|--project [--preset <name>|--delete]`, `diff`, `resolve`). For every write, run `--dry-run` first, render the resulting YAML / layer delta above the picker (`(Recommended) Apply this change` / `Cancel without writing`), and never touch disk before confirmation.
     - **Step 3 — Apply, Validate & Git Discipline:** Execute the confirmed command (atomic write / clean auto-delete on empty sparse project override), run `$POLICY_CLI validate --all --strict`, and emit a concise summary without reprinting the preview. If `openspec/model-policy.yaml` changed, note its git status and **leave it uncommitted by default** (preserving `apply-wave` Step 4's auto-commit denylist; never run `git add` or `git commit` unless the user explicitly requests and approves).
  5. `## Quick Command Reference` & `## Red Flags — STOP Immediately`: compact 1-table CLI cheat sheet + crisp anti-drift guardrails.

### 2. `skills/configure-models/agents/openai.yaml`
```yaml
interface:
  display_name: "Configure Models"
  short_description: "Interactively set up, tune, simulate, and manage global and per-project OpenSpec model routing policies."
  default_prompt: "Use $configure-models to inspect or tune global and project model routing."
```

### 3. Cross-Links (`skills/apply-wave/SKILL.md`, `README.md`, `agent-plugin.json`)
- `skills/apply-wave/SKILL.md`: append concise cross-link in the `First-run onboarding gate` bullet pointing to `configure-models` for presets, band tuning, and sparse project overrides.
- `README.md`: add `configure-models` to `## Included Skills` and include `skills/configure-models` in Claude Code / Codex / Manual copy notes.
- `agent-plugin.json`: update `description` to include configurable model routing and add `"model-routing"` to `keywords`.
