---
name: configure-models
description: >-
  Use when setting up, inspecting, simulating, fine-tuning, or resetting global
  (~/.config/openspec-flow/model-policy.yaml) or sparse per-project
  (openspec/model-policy.yaml) OpenSpec subagent model-routing policies across
  harnesses.
---

# Configure Models

## Overview & CLI Discovery

Interactively manage layered OpenSpec subagent model routing across six capability bands (`mechanical`, `routine`, `complex`, `complex_high`, `verifier`, `ceiling`). Precedence is `built-in defaults < global (~/.config/openspec-flow/model-policy.yaml) < sparse project override (openspec/model-policy.yaml)`, merging per field inside each band.

Locate the sibling `model_policy.py` CLI bundled with `apply-wave` (`skills/apply-wave/scripts/model_policy.py`, `.agents/skills/apply-wave/scripts/model_policy.py`, or the active global plugin install) and set:

```bash
POLICY_CLI="python3 <apply-wave-skill-dir>/scripts/model_policy.py"
```

- **Missing or broken runtime (HARD STOP):** If `python3` or `model_policy.py` cannot run, **STOP immediately**, notify the user, and prompt via native picker (plain-text fallback): `(Recommended) Retry after I fix the environment` / `Stop workflow here`. Never hand-edit YAML to bypass the CLI or skip validation.
- **Invalid active YAML (HARD STOP):** If `$POLICY_CLI show --layers` or `$POLICY_CLI validate --all --strict` reports malformed YAML or a policy violation, report the exact `file:line` diagnostic and offer safe recovery via picker (`Reset global policy to balanced`, `Delete broken project override`, or `Stop while I fix the file manually`).

## Multi-Harness Guidance

Inspect the active harness's subagent model capabilities before rendering previews or simulating routing:

- **Live exact-enum sessions** (e.g., Antigravity personal Gemini sessions exposing exact `Gemini Helium/Hydrogen/Neon/Carbon (<Effort>)` picker strings): pass the live comma-separated model list via `--available "<live-csv>"` to `show --layers`, `presets`, `diff`, and `resolve`. Explain that `prefer` sets priority order against live enums while `fallback` acts as the safety net.
- **Abstract-only / alternate harnesses** (Claude Code, OpenCode, Codex, Workspace/Enterprise, or partner main models): omit `--available` (or pass only available abstract tiers). Explicitly state that live dispatch uses each band's `fallback` (`flash_lite`, `flash`, `pro`, `inherit`), `requires_confirmation`, and `retry_escalation`, while `prefer` chains remain portable for exact-enum environments.

## Interactive Prompting & Guardrails

Prefer the harness's native interactive question tool (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`) at every menu, confirmation, or hard stop; fall back to a concise plain-text prompt with the same choices when headless or no picker tool is available.

1. **Render-before-ask:** Render the status dashboard, preset comparison, or `--dry-run` YAML/layer delta directly in the message body above the picker—never stuff prose into option labels.
2. **Terminal actions only:** Present 2–4 unnumbered concrete outcomes with `(Recommended)` on option 1; omit manual `"Other"` options and hint in the question text that built-in `Other` accepts single-turn adjustments.
3. **Mandatory `--dry-run` & Non-Echo:** Run `--dry-run` before **every** disk write (`init`, `set`, `unset`, `reset`) and wait for explicit confirmation. After applying, emit a concise result summary and **do not reprint** the already-confirmed dry-run YAML or status table (**Post-confirmation non-echo**).
4. **Strict `verifier` Floor & `ceiling` Cost Gate:** Never downgrade `verifier` to `flash`/`flash_lite` fallback or `Helium`/`Hydrogen`/`Flash` models (`verifier` requires flagship models and `inherit` or `pro` fallback). Keep `ceiling` guarded by `requires_confirmation: true` unless the user explicitly overrides and confirms the cost impact; `Orchestrator (*)` stays excluded via `exclude_patterns` unless explicitly requested.

## Workflow

### Step 1: Inspect State & Route Intent

1. Run `$POLICY_CLI show --layers` (adding `--available "<live-csv>"` in exact-enum sessions), and run `$POLICY_CLI diff` when `configured` is `true`.
2. **Direct-Intent Shortcut:** If the user already specified a concrete action (e.g., *"set global to economy"*, *"override project complex to Neon High"*, *"unset project routine"*, *"reset project overrides"*, *"show diff"*), skip the hub menu and jump directly to Step 2.
3. **Status-First Dashboard + 4-Action Hub:** Otherwise, render a compact dashboard showing active status (`configured: true|false`), global/project paths, harness mode (`live exact-enum` vs. `abstract fallback`), and the 6-band table with layer provenance (`default`, `global`, `project`), then invoke the native picker (hint built-in `Other` for direct single-turn commands):
   - `(Recommended) Apply a named preset (economy / balanced / quality)` *(or `(Recommended) Set up global policy with a preset (economy / balanced / quality)` when `configured: false`)*
   - `Fine-tune bands, confirmation gates, retry thresholds, or excludes`
   - `Manage sparse project overrides (openspec/model-policy.yaml)`
   - `Simulate live vs. fallback routing and inspect diff (read-only)`

### Step 2: Dry-Run Preview & Confirm

Map the user's intent to exact `$POLICY_CLI` commands:

- **Presets (`economy` / `balanced` / `quality`):** Run `$POLICY_CLI presets` (with `--available` when live enums exist) to compare tiers, then preview `$POLICY_CLI init --global --preset <name> --force --dry-run` (or `--project` when explicitly scoped to the repo).
- **Fine-tuning:** Preview field edits via `$POLICY_CLI set --global|--project <key> <val...> [--append|--remove] --dry-run` for `bands.<band>.prefer|fallback|requires_confirmation`, `retry_escalation.logic_gap_step_up_after|mechanical_miss_step_up_after`, or `exclude_patterns`.
- **Sparse project overrides (`openspec/model-policy.yaml`) & clean removal:** Store only explicitly overridden keys in `openspec/model-policy.yaml` so omitted fields inherit from global/defaults. Use `set --project` to add overrides, `unset --project <key>` to remove a leaf key or section (auto-prunes empty parents and deletes the file if empty), or `reset --project` / `reset --global [--preset <name>|--delete]` to cleanly reset or delete files—always with `--dry-run` first.
- **Read-only simulation & diff:** Run `$POLICY_CLI diff` (and `$POLICY_CLI resolve --band <band>` for targeted checks) with and without `--available "<live-csv>"` to compare live exact-enum resolution against abstract fallback tiers; no confirmation needed for read-only commands.

For every mutating command, render the `--dry-run` YAML / layer delta above the picker and ask:
- `(Recommended) Apply this change`
- `Cancel without writing`

### Step 3: Apply, Validate & Git Discipline

1. Execute the confirmed `$POLICY_CLI` command (without `--dry-run`) so changes are written atomically (or cleanly deleted on empty sparse overrides / `reset --delete`).
2. Run `$POLICY_CLI validate --all --strict` and verify exit `0`.
3. Emit a concise confirmation (updated path, action, validation pass) without reprinting the dry-run preview (**Non-Echo**).
4. **Project-policy git discipline:** If `openspec/model-policy.yaml` was created, modified, or deleted, note its `git status --short` state and **leave it uncommitted by default** (matching `apply-wave` Step 4's auto-commit denylist). Never run `git add` or `git commit` unless the user explicitly asks and approves.

## Quick Command Reference

| Subcommand | Purpose | Example |
|------------|---------|---------|
| `show --layers` | Inspect effective 6-band table + layer provenance | `$POLICY_CLI show --layers --available "<live-csv>"` |
| `presets` | Compare `economy`, `balanced`, and `quality` presets | `$POLICY_CLI presets --available "<live-csv>"` |
| `init` | Write a preset policy to global or project scope | `$POLICY_CLI init --global --preset balanced --force --dry-run` |
| `set` | Set, `--append`, or `--remove` a dotted leaf key | `$POLICY_CLI set --project bands.complex.prefer "Gemini Neon (High)" --dry-run` |
| `unset` | Remove a key/section (prunes empty parents/file) | `$POLICY_CLI unset --project bands.complex --dry-run` |
| `reset` | Reset global to a preset/`--delete`, or delete project file | `$POLICY_CLI reset --project --dry-run` |
| `diff` | Show overrides vs. defaults + live/fallback simulation | `$POLICY_CLI diff --available "<live-csv>"` |
| `resolve` | Resolve a single capability band (`--band <name>`) | `$POLICY_CLI resolve --band verifier --available "<live-csv>"` |
| `validate` | Strictly validate active layers and verifier floor | `$POLICY_CLI validate --all --strict` |

## Red Flags — STOP Immediately

- Continuing when `python3` or `model_policy.py` cannot run, or bypassing invalid YAML instead of reporting `file:line` diagnostics and offering recovery.
- Writing to `~/.config/openspec-flow/model-policy.yaml` or `openspec/model-policy.yaml` without a preceding `--dry-run` preview and explicit user confirmation.
- Attempting to downgrade `verifier` to `flash`/`flash_lite` or `Helium`/`Hydrogen`, or silently disabling `ceiling` (`requires_confirmation: true`).
- Reprinting the already-confirmed `--dry-run` YAML or status table after applying (**Non-Echo** violation).
- Running `git add` or `git commit` on `openspec/model-policy.yaml` without an explicit user request and approval.
