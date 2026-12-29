---
name: configure-flow
description: >-
  Use when setting up, inspecting, validating, resetting, or fine-tuning global
  (~/.config/openspec-flow/flow-config.yaml) or sparse per-project
  (openspec/flow-config.yaml) OpenSpec flow settings, User's Manual docs and
  detect-docs starter templates, or subagent role instructions and Markdown
  playbook files across harnesses.
---

# Configure Flow

## Overview & CLI Discovery

Interactively manage layered OpenSpec Flow settings for User's Manual synchronization (`docs:`) and additive per-role subagent guidance (`subagents:`). Precedence for `docs:` is `built-in defaults < global (~/.config/openspec-flow/flow-config.yaml) < sparse project override (openspec/flow-config.yaml) < session override`; for `subagents:`, lists merge additively in order `global all -> project all -> global <role> -> project <role>`.

Locate the sibling `flow_config.py` CLI bundled with `apply-flow` (`skills/apply-flow/scripts/flow_config.py`, `.agents/skills/apply-flow/scripts/flow_config.py`, or the active global plugin install) and set:

```bash
FLOW_CONFIG_CLI="python3 <apply-flow-skill-dir>/scripts/flow_config.py"
```

- **Missing or broken runtime (HARD STOP):** If `python3` or `flow_config.py` cannot run, **STOP immediately**, notify the user, and prompt via native picker (plain-text fallback): `(Recommended) Retry after I fix the environment` / `Stop workflow here`. Never hand-edit YAML to bypass the CLI or skip validation.
- **Invalid active YAML (HARD STOP):** If `$FLOW_CONFIG_CLI show --layers` or `$FLOW_CONFIG_CLI validate --all --strict` reports malformed YAML or a validation error, surface the exact `file:line` diagnostic and offer safe recovery via picker (`Reset global flow-config to defaults`, `Delete broken project override`, or `Stop while I fix the file manually`).
- **Missing referenced instruction file(s):** Run `$FLOW_CONFIG_CLI show --layers` (does not fail on missing referenced files) to list missing `subagents.<role>.files` path(s) and offer safe recovery via picker (`Create missing playbook file(s) with preview`, `Remove stale file reference(s) via set --remove`, or `Stop while I fix manually`).

## Interactive Prompting & Guardrails

Prefer the harness's native interactive question tool (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`) at every menu, confirmation, or hard stop; fall back to a concise plain-text fallback with the same choices when headless or no picker tool is available.

1. **Render-before-ask:** Render the status dashboard, template preview, or `--dry-run` YAML/layer delta directly in the message body above the picker—never stuff prose into option labels.
2. **Terminal actions only:** Present 2–4 unnumbered concrete outcomes with `(Recommended)` on option 1; omit manual `"Other"` options and hint in the question text that built-in `Other` accepts single-turn adjustments.
3. **Mandatory `--dry-run` / content preview & non-echo:** Preview **every** disk write (`--dry-run` for `init`, `set`, `unset`, `reset`; `detect-docs --json` without `--write-template` for starter templates; full Markdown content preview for playbook files) and wait for explicit confirmation. After applying, emit a concise summary and **do not reprint** the already-confirmed preview or status table (**Post-confirmation non-echo**).
4. **Gate precedence:** Custom `subagents:` role instructions and playbooks augment task guidance only and MUST NOT weaken mandatory workflow, verification, decision-tracking, or commit gates.
5. **End-user-only manual override guidance:** `apply-flow` Step 2 defaults strictly to end-user experience only for the User's Manual (no internal module paths, private symbols, or code architecture). Inform users that `subagents.doc_writer` instructions/files or `template_path` are the explicit override mechanism when a repository intentionally documents internals.

## Workflow

### Step 1: Inspect State & Route Intent

1. Run `$FLOW_CONFIG_CLI show --layers` first (safe even when referenced playbooks are missing) and `$FLOW_CONFIG_CLI validate --all --strict` to detect invalid YAML or missing files. Apply the HARD STOP or missing-file recovery pickers above if errors occur.
2. **Direct-Intent Shortcut:** If the user already specified a concrete action (e.g., *"set docs.capture to off"*, *"create openspec/instructions/doc-writer.md"*, *"unset project docs.manual_dir"*, *"reset project overrides"*, *"resolve verifier"*), skip the hub menu and jump directly to Step 2.
3. **Status-First Dashboard + 4-Action Hub:** Otherwise, render a compact dashboard showing active `docs:` values with provenance (`default`, `global`, `project`), per-role `subagents:` instruction/file counts across `all`, `implementer`, `doc_writer`, and `verifier`, and any missing-file warning, then invoke the native picker (hint built-in `Other` for direct single-turn commands):
   - `(Recommended) Edit subagent role instructions & playbook files (all / implementer / doc_writer / verifier)`
   - `Configure User's Manual docs settings & starter template (docs.* / detect-docs)`
   - `Manage sparse project overrides & reset (openspec/flow-config.yaml)`
   - `Inspect resolved effective config per role (read-only resolve --role)`

### Step 2: Preview & Confirm

Map the user's intent to exact `$FLOW_CONFIG_CLI` commands and Markdown playbook previews:

- **Subagent role instructions (`all`, `implementer`, `doc_writer`, `verifier`):** Preview `$FLOW_CONFIG_CLI set --global|--project subagents.<role>.instructions "<text>" [--append|--remove] --dry-run`.
- **Markdown playbook files (`subagents.<role>.files`):** When creating or editing a playbook without a user-supplied path, suggest `openspec/instructions/<role>.md` (project) or `~/.config/openspec-flow/instructions/<role>.md` (global), accepting any safe chosen path. Enforce layer-aware path-safety boundaries: project paths must be repo-relative with `/`; global paths must be relative to the global config directory or `~/` home-relative; reject `..`, `.`, `\`, leading `/` in project, bare `~`/`~user`, Windows drive prefixes, trailing slashes/empty segments, control characters, and symlinks escaping their base directory. Render the full Markdown content preview **and** `$FLOW_CONFIG_CLI set --global|--project subagents.<role>.files <path> --append --dry-run` together above the confirmation picker.
- **User's Manual `docs.*` & `detect-docs`:** Preview single-value edits via `$FLOW_CONFIG_CLI set --global|--project docs.<key> <value> --dry-run` (`--append`/`--remove` are invalid for `docs.*`). Run `$FLOW_CONFIG_CLI detect-docs --json` to preview `brownfield`/`greenfield` layout and starter template content before confirming `detect-docs --write-template <template_path>`.
- **Sparse project overrides & reset:** Store only explicitly overridden keys in `openspec/flow-config.yaml`. Preview `$FLOW_CONFIG_CLI init --global|--project [--force] --dry-run`, `unset --project <key> --dry-run`, `reset --project --dry-run`, or `reset --global [--delete] --dry-run` (empty parents and empty sparse files prune cleanly).
- **Read-only inspection:** Run `$FLOW_CONFIG_CLI resolve --role <implementer|doc_writer|verifier> [--override-capture <implicit|ask|off>]` (`all` is inherited, not a valid `--role`); no confirmation needed for read-only commands.

For every mutating action, render the preview above the picker and ask:
- `(Recommended) Apply this change`
- `Cancel without writing`

### Step 3: Apply, Validate & Git Discipline

1. **Atomic write order:** When creating or updating a Markdown playbook referenced in `subagents.<role>.files`, write the confirmed Markdown file **first**, then execute `$FLOW_CONFIG_CLI set ... --append` (or the other confirmed CLI mutation without `--dry-run`) so references resolve immediately.
2. Run `$FLOW_CONFIG_CLI validate --all --strict` and verify exit `0`.
3. Emit a concise confirmation (updated path(s), action, validation pass) without reprinting the dry-run or Markdown preview (**Post-confirmation non-echo**).
4. **Git discipline:** If `openspec/flow-config.yaml`, `template_path`, or any project `subagents.*.files` playbook was created, modified, or deleted, report `git status --short` and leave them **uncommitted by default**. Never run `git add` or `git commit` unless the user explicitly asks and approves.

## Quick Command Reference

| Subcommand | Purpose | Example |
|------------|---------|---------|
| `show --layers` | Inspect effective config + provenance (safe on missing files) | `$FLOW_CONFIG_CLI show --layers` |
| `resolve` | Resolve effective `docs:` or one dispatchable role | `$FLOW_CONFIG_CLI resolve --role verifier --json` |
| `init` | Write commented default global or project YAML | `$FLOW_CONFIG_CLI init --global --dry-run` |
| `set` | Set `docs.*` or replace/`--append`/`--remove` `subagents.*` | `$FLOW_CONFIG_CLI set --project subagents.doc_writer.files openspec/instructions/doc-writer.md --append --dry-run` |
| `unset` | Remove a key/section (prunes empty parents/file) | `$FLOW_CONFIG_CLI unset --project docs.manual_dir --dry-run` |
| `reset` | Delete project overrides or reset/delete global file | `$FLOW_CONFIG_CLI reset --project --dry-run` |
| `validate` | Strictly validate active layers and referenced files | `$FLOW_CONFIG_CLI validate --all --strict` |
| `detect-docs` | Preview or write `brownfield`/`greenfield` starter template | `$FLOW_CONFIG_CLI detect-docs --write-template openspec/docs-template.md` |

## Red Flags — STOP Immediately

- Continuing when `python3` or `flow_config.py` cannot run, hand-editing YAML to bypass the CLI, or skipping `file:line` diagnostics and recovery options on invalid active YAML.
- Writing `flow-config.yaml`, a starter template, or a Markdown playbook file without a preceding `--dry-run` / content preview and explicit confirmation.
- Running `flow_config.py set ... --append` before writing a new referenced Markdown playbook, or accepting unsafe paths (`..`, `.`, `\`, leading `/` in project, escaping symlinks).
- Authoring custom role instructions that weaken mandatory workflow, verification, decision-tracking, or commit gates, or omitting the end-user-only override note for `subagents.doc_writer` / `template_path`.
- Reprinting the confirmed preview or status table after applying (**Non-Echo** violation).
- Running `git add` or `git commit` on `openspec/flow-config.yaml`, `template_path`, or project `subagents.*.files` without an explicit user request and approval.
