# Flow Configuration (`flow-config.yaml`)

## Overview

`flow-config.yaml` stores user-level and per-repository preferences for OpenSpec Flow using a single versioned YAML schema (`version: 1`). It covers two areas:

- **`docs:`** — User's Manual synchronization settings (capture mode, manual location, template path, index file, internal-only filtering, and writer model band).
- **`subagents:`** — Optional per-role extra instructions (inline text) and referenced instruction files for `all`, `implementer`, `doc_writer`, and `verifier`.

You can manage and inspect these files interactively with the **`configure-flow`** skill, or directly with the bundled Python 3 CLI:

```bash
python3 skills/apply-flow/scripts/flow_config.py <command> [options]
```

During `apply-flow` runs, `flow-config.yaml` is resolved once up front before Step 1 so Steps 1–3 share the effective `docs:` settings, end-user-only manual guardrails, and additive `subagents:` role instructions automatically.

## Usage

### Interactive Setup (`configure-flow`)

For guided setup without memorizing CLI flags or editing YAML by hand, invoke the **`configure-flow`** skill in your harness:

- **Claude Code:** `/openspec-flow:configure-flow` when loaded as a plugin (e.g., `claude --plugin-dir ./openspec-flow`), or `/configure-flow` when installed directly in `~/.claude/skills/` or `.claude/skills/`.
- **OpenCode (V1 / V2):** Add `openspec-flow` to your `opencode.json` (`"plugin"` for V1 or `"plugins"` for V2), then ask OpenCode to run the `configure-flow` skill.
- **Codex:** `$configure-flow` (explicit skill mention), or ask Codex to use `configure-flow`.
- **Antigravity (`agy`):** `/configure-flow` (namespaced as `/openspec-flow:configure-flow` if needed to avoid collisions), or ask Antigravity to run `configure-flow` after installing with `agy plugin install`.

You can either start from the status dashboard and 4-action menu, or give a direct request (such as *"set docs.capture to off"* or *"create openspec/instructions/doc-writer.md"*):

- **Edit subagent role instructions & playbook files:** Add, update, or remove inline instructions and referenced Markdown playbooks for `all`, `implementer`, `doc_writer`, and `verifier`. When no path is supplied, `configure-flow` suggests `openspec/instructions/<role>.md` (project) or `~/.config/openspec-flow/instructions/<role>.md` (global), enforces path-safety rules, and writes new playbook files before adding their reference to `flow-config.yaml`.
- **Configure User's Manual `docs.*` settings & starter template:** Edit `docs.*` keys and preview `brownfield`/`greenfield` layouts with `detect-docs` before writing a starter template.
- **Manage sparse project overrides & reset:** Initialize configs, unset individual keys/sections, or reset project or global layers cleanly.
- **Inspect resolved effective config per role:** Run read-only `resolve --role <implementer|doc_writer|verifier>` checks to see merged instructions and file paths.

`configure-flow` uses your assistant's native interactive picker (with a plain-text fallback when no picker is available), requires `python3` and the bundled `flow_config.py` CLI, and previews every write before asking for confirmation (**Apply this change** / **Cancel without writing**). After applying, it runs `validate --all --strict` and leaves `openspec/flow-config.yaml`, `template_path`, and project `subagents.*.files` uncommitted by default.

Custom `subagents:` instructions and playbooks augment task guidance only and never weaken mandatory workflow, verification, decision-tracking, or commit gates. When a repository intentionally wants internal implementation details in its User's Manual, `configure-flow` notes that `subagents.doc_writer` instructions/files or `template_path` are the explicit override mechanism for the default end-user-only boundary.

### Common Flags

These flags work before or after any subcommand:

| Flag | Description |
| --- | --- |
| `--openspec-dir <path>` | Path to an `openspec/` directory (or a repository root containing `openspec/`). Defaults to walking upward from the current directory. |
| `--global-path <path>` | Explicit path to the user-global `flow-config.yaml` (overrides default path and environment variables). |
| `--json` | Output machine-readable JSON instead of formatted text. |

### Subcommands

| Command | Purpose |
| --- | --- |
| `show [--layers]` | Display effective `docs:` settings and resolved `subagents:` counts. Add `--layers` to show per-field layer attribution (`default`, `global`, `project`), each resolved instruction/file with its `[layer/role]` origin, and raw `global`/`project` `subagent_layers` in JSON output. Does not fail if a referenced instruction file is missing. |
| `resolve [--override-capture implicit\|ask\|off] [--role implementer\|doc_writer\|verifier]` | Resolve final effective settings as text or JSON. `--override-capture` applies a session-only capture override without editing disk. `--role` returns only the additive `instructions` and `files` (plus provenance entries) for that dispatchable role. Fails if referenced instruction files are missing. |
| `init [--global\|--project] [--force] [--dry-run]` | Create a commented default `flow-config.yaml` (defaults to `--global` when neither scope flag is given). Pass `--force` to overwrite an existing file or `--dry-run` to preview without writing. |
| `set --global\|--project <key> <value...> [--append\|--remove] [--dry-run]` | Validate and update a configuration key. `docs.*` keys accept exactly one value and do not support `--append` or `--remove`. `subagents.<role>.{instructions,files}` keys accept one or more values; by default they replace the list (deduplicating items), `--append` adds items not already present, and `--remove` deletes matching items and prunes empty parents. |
| `unset --global\|--project <key> [--dry-run]` | Remove a key or entire section (`docs`, `docs.<field>`, `subagents`, `subagents.<role>`, `subagents.<role>.instructions`, or `subagents.<role>.files`). Empty parent sections are pruned; if nothing except `version` remains, the file is deleted cleanly. |
| `reset --global\|--project [--delete] [--dry-run]` | For `--project`, deletes `openspec/flow-config.yaml` so the repository inherits global/default settings. For `--global`, rewrites defaults unless `--delete` is passed. |
| `validate [--path <file> \| --all] [--strict]` | Validate YAML syntax, schema keys, and path safety. Defaults to `--all` (all active layers and merged config). Add `--strict` to also verify every referenced `subagents.<role>.files` path exists as a regular file. |
| `detect-docs [--write-template <path>]` | Detect whether the repository has existing user documentation (`brownfield`) or not (`greenfield`), ignoring `docs/benchmarks/`. Preview or write a starter topic template containing explicit end-user-experience-only guidance and user-focused section hints. |

### Inspecting and Mutating Settings

- Every write command (`init`, `set`, `unset`, `reset`) validates the resulting file and merged configuration before modifying disk. Invalid input exits non-zero and leaves existing files untouched.
- Use `--dry-run` on `init`, `set`, `unset`, or `reset` to preview the exact YAML output or deletion without making changes.
- Removing the last item in a sparse file with `set --remove` behaves like `unset`: empty lists, roles, and `subagents:` are pruned, and if only `version` remains, the file is removed.

### How `apply-flow` Uses `flow-config.yaml`

- **Up-front resolution (before Step 1):** `apply-flow` resolves `flow-config.yaml` once before Step 1 starts and reuses the result across Steps 1–3 (refreshing only if Step 2 first-run template adoption creates or updates `openspec/flow-config.yaml`). Invalid YAML, unrunnable config tooling, or missing referenced instruction files fail fast and stop the workflow before Step 1 modifies code.
- **Additive role instructions and path-referenced files:** For each spawned role—`implementer` (Step 1 and Step 3 fix-retries), `doc_writer` (Step 2), and `verifier` (Step 3)—`apply-flow` passes resolved inline `instructions` concisely and referenced `files` strictly by resolved file path (never pasting file contents). Roles with no configured instructions or files add no extra prompt overhead.
- **Gate precedence:** Custom `subagents:` instructions augment task guidance only and never relax, override, or bypass mandatory verification, decision-tracking, or commit gates.
- **User's Manual boundary and audit (Steps 2–3):** Step 2 (`User's Manual Sync`) reuses the resolved `docs:` settings and defaults strictly to **end-user experience only**—permitting user-facing CLI commands/flags, user-edited config keys/files, public APIs, workflows, copy-pasteable examples, and user-facing troubleshooting, while prohibiting internal source/module file paths, private function/class/helper names, internal data structures, and internal code architecture. Step 3 (`Independent Verification`) audits updated manual pages against the real changes and this boundary (as well as any `internal-only` skip), failing verification until unpermitted internal-detail leakage is fixed. To document internals intentionally for a repository, override this default explicitly in your project `template_path` or in `subagents.doc_writer` instructions/files.
- **Commit Plan approval for config and instruction files (Step 5):** Creating or editing `openspec/flow-config.yaml`, the configured `template_path` (default `openspec/docs-template.md`), or any project file referenced in `subagents.*.files` is excluded from simple auto-commit and requires explicit Step 5 Commit Plan approval. Routine topic pages inside `manual_dir` remain eligible for simple auto-commit when no other approval triggers apply.

### Starter Topic Templates (`detect-docs`)

When you run `detect-docs` (previewing with `--json` or saving with `--write-template <path>`), both `greenfield` and `brownfield` starter templates include:

- **End-user-only audience guidance** placed directly below the `# <Topic Title>` header, stating that manual pages must cover the end-user experience only and must **not** include internal implementation details (internal modules, class/function names, private helpers, code architecture, or internal file paths) unless explicitly overridden.
- **End-user-focused section hints** for each template heading (`Overview`, `Usage`, `Configuration`, `Examples`, `Troubleshooting`, `See Also`, and inferred brownfield headings), guiding documentation toward observable workflows, commands, configuration, examples, and recovery steps without internal implementation details.

`apply-flow` enforces this end-user-only boundary by default during Step 2 drafting and Step 3 verification unless explicitly overridden via project `template_path` or `subagents.doc_writer` instructions.

## Configuration

### File Locations and Environment Variables

| Layer | Location | Notes |
| --- | --- | --- |
| Global | `~/.config/openspec-flow/flow-config.yaml` | Respects `XDG_CONFIG_HOME` (`$XDG_CONFIG_HOME/openspec-flow/flow-config.yaml`). Can be overridden via `OPENSPEC_FLOW_CONFIG_GLOBAL` or `--global-path`. |
| Project | `openspec/flow-config.yaml` | Sparse overrides stored in the repository. Only explicitly set keys are written. |

### Precedence and Additive Layering

- **`docs:` keys (override semantics):** Built-in defaults < global `flow-config.yaml` < project `openspec/flow-config.yaml` < session override (`--override-capture`).
- **`subagents:` keys (additive semantics):** For each dispatchable role (`implementer`, `doc_writer`, `verifier`), entries are combined in this exact order:
  1. `global` `all`
  2. `project` `all`
  3. `global` `<role>`
  4. `project` `<role>`

  Exact duplicate instruction strings and exact duplicate resolved file paths are deduplicated while preserving first-seen order and recording the winning entry's `layer` and `role`.

### Schema Reference (`version: 1`)

Only three top-level keys are allowed: `version`, `docs`, and `subagents`.

#### `docs` Keys

| Key | Allowed Values | Default |
| --- | --- | --- |
| `docs.capture` | `implicit`, `ask`, `off` | `ask` |
| `docs.manual_dir` | Safe repo-relative path (subdirectories allowed) | `docs/manual` |
| `docs.template_path` | Safe repo-relative path (subdirectories allowed) | `openspec/docs-template.md` |
| `docs.index_file` | Single filename (no `/` separators) | `INDEX.md` |
| `docs.exclude_internal` | `true` or `false` | `true` |
| `docs.writer_band` | `mechanical`, `routine`, `complex`, `complex_high` (`verifier` and `ceiling` are disallowed) | `routine` |

#### `subagents` Keys

| Path | Allowed Roles / Fields | Value Type |
| --- | --- | --- |
| `subagents.<role>.instructions` | Roles: `all`, `implementer`, `doc_writer`, `verifier` | List of non-empty strings (no null bytes). |
| `subagents.<role>.files` | Roles: `all`, `implementer`, `doc_writer`, `verifier` | List of safe file path strings (rules below). |

`all` supplies shared instructions/files inherited by every dispatchable role. You cannot pass `--role all` to `resolve`; valid `--role` values are `implementer`, `doc_writer`, and `verifier`.

### Instruction File Path Rules

- **Project (`openspec/flow-config.yaml`):** Paths must be strictly repo-relative and use forward slashes (`/`). Leading `/`, `~` / `~/`, `.` or `..` segments, empty segments or trailing slashes, backslashes (`\`), Windows drive prefixes (such as `C:`), and control characters are rejected. Symlinks that resolve outside the repository root are rejected.
- **Global (`~/.config/openspec-flow/flow-config.yaml`):** Paths must be either:
  - Relative to the global config directory (for example, `instructions/common.md`), or
  - Home-relative starting with `~/` followed by a relative path (for example, `~/.config/openspec-flow/shared.md` or `~/notes/verifier.md`). Bare `~`, `~/`, and `~user/...` paths are rejected.

  In both cases, traversal segments (`.`, `..`), empty segments or trailing slashes, backslashes, Windows drive prefixes, control characters, and symlinks resolving outside their base directory (global config directory or home directory) are rejected.
- **Existence checks:** `validate --strict` (with `--all` or `--path`) and `resolve` require every checked `subagents.<role>.files` entry to exist as a regular file. When using `resolve --role <role>`, only `all` and `<role>` files are checked for existence; omitting `--role` checks all configured roles.

### YAML Formatting Rules

`flow-config.yaml` uses a strict 2-space YAML subset:

- Use 2-space indentation; tabs are not allowed.
- Quote strings containing spaces or YAML punctuation with double quotes (for example, `"Keep errors concise."`).
- Lists may use 2-space indented `- <value>` items or inline `[...]` syntax.
- YAML anchors (`&`), aliases (`*`), tags (`!`), merge keys (`<<`), inline mappings (`{...}`), and document markers (`---`, `...`) are not supported.

## Examples

### Interactive Prompts (`configure-flow`)

Harness-specific invocation examples:

```text
# Claude Code (plugin install; omit "openspec-flow:" if copied to .claude/skills/)
/openspec-flow:configure-flow inspect my flow configuration.

# OpenCode (V1 / V2 — with openspec-flow configured in opencode.json)
Load the configure-flow skill and set docs.capture to off for this project.

# Codex (explicit skill mention)
$configure-flow create openspec/instructions/verifier.md and append it to subagents.verifier.files.

# Antigravity (agy — use /openspec-flow:configure-flow if disambiguating plugins)
/configure-flow resolve verifier.
```

You can also use any of these plain-language prompts in any supported harness:

```text
# Open the status dashboard and 4-action configuration menu
Use configure-flow to inspect my flow configuration.

# Update a project docs setting (shows a --dry-run preview first)
Use configure-flow to set docs.capture to off for this project.

# Create a Markdown playbook and attach it to a role
Use configure-flow to create openspec/instructions/verifier.md and append it to subagents.verifier.files.

# Preview and write a detect-docs starter template
Use configure-flow to preview and write the detect-docs starter template.

# Inspect merged instructions and files for a dispatchable role (read-only)
Use configure-flow to resolve verifier.

# Remove all sparse project overrides (with preview)
Use configure-flow to reset project overrides.
```

### Sample Global and Project Files

Global `~/.config/openspec-flow/flow-config.yaml`:

```yaml
version: 1

docs:
  capture: ask
  manual_dir: docs/manual
  template_path: openspec/docs-template.md
  index_file: INDEX.md
  exclude_internal: true
  writer_band: routine

subagents:
  all:
    instructions:
      - "Keep errors concise and actionable."
    files:
      - instructions/common.md
  verifier:
    instructions:
      - "Check CLI exit codes."
```

Sparse project `openspec/flow-config.yaml`:

```yaml
version: 1

docs:
  manual_dir: docs/guide

subagents:
  all:
    instructions:
      - "Prefer python3 explicitly."
  verifier:
    files:
      - openspec/instructions/verifier.md
```

### Initialize, Mutate, and Clean Up

```bash
# Create a commented global config (preview first with --dry-run)
python3 skills/apply-flow/scripts/flow_config.py init --global --dry-run
python3 skills/apply-flow/scripts/flow_config.py init --global

# Set a project docs override
python3 skills/apply-flow/scripts/flow_config.py set --project docs.manual_dir docs/guide

# Append multiple instructions to a role list without touching docs: or other roles
python3 skills/apply-flow/scripts/flow_config.py set --project subagents.verifier.instructions \
  "Verify every CLI exit code." \
  "Confirm JSON output parses cleanly." \
  --append

# Append a repo-relative instruction file
python3 skills/apply-flow/scripts/flow_config.py set --project subagents.verifier.files \
  openspec/instructions/verifier.md \
  --append

# Remove a single instruction (prunes empty lists/roles, and deletes sparse file if nothing remains)
python3 skills/apply-flow/scripts/flow_config.py set --project subagents.verifier.instructions \
  "Confirm JSON output parses cleanly." \
  --remove

# Unset an entire role section or remove all project overrides
python3 skills/apply-flow/scripts/flow_config.py unset --project subagents.verifier
python3 skills/apply-flow/scripts/flow_config.py reset --project
```

### Inspect, Resolve, and Validate

```bash
# Inspect effective config with per-field and per-entry layer attribution
python3 skills/apply-flow/scripts/flow_config.py show --layers

# Resolve additive instructions and files for a single role as JSON
python3 skills/apply-flow/scripts/flow_config.py resolve --role verifier --json

# Apply a session-only capture override without editing any file
python3 skills/apply-flow/scripts/flow_config.py resolve --override-capture off --json

# Strictly validate all active layers and verify referenced instruction files exist
python3 skills/apply-flow/scripts/flow_config.py validate --all --strict

# Validate a specific file explicitly
python3 skills/apply-flow/scripts/flow_config.py validate --path openspec/flow-config.yaml --strict

# Preview the detected docs layout and starter topic template without writing files
python3 skills/apply-flow/scripts/flow_config.py detect-docs --json

# Write the starter topic template to a repo-relative path
python3 skills/apply-flow/scripts/flow_config.py detect-docs --write-template openspec/docs-template.md
```

Example JSON output from `resolve --role verifier --json` (selected fields; abbreviated paths):

```json
{
  "capture": "ask",
  "capture_source": "global",
  "role": "verifier",
  "instructions": [
    "Keep errors concise and actionable.",
    "Prefer python3 explicitly.",
    "Check CLI exit codes."
  ],
  "files": [
    "/home/user/.config/openspec-flow/instructions/common.md",
    "/path/to/repo/openspec/instructions/verifier.md"
  ],
  "instruction_entries": [
    {"text": "Keep errors concise and actionable.", "layer": "global", "role": "all"},
    {"text": "Prefer python3 explicitly.", "layer": "project", "role": "all"},
    {"text": "Check CLI exit codes.", "layer": "global", "role": "verifier"}
  ],
  "file_entries": [
    {
      "path": "instructions/common.md",
      "resolved_path": "/home/user/.config/openspec-flow/instructions/common.md",
      "layer": "global",
      "role": "all"
    },
    {
      "path": "openspec/instructions/verifier.md",
      "resolved_path": "/path/to/repo/openspec/instructions/verifier.md",
      "layer": "project",
      "role": "verifier"
    }
  ]
}
```

## Troubleshooting

- **Unknown role or subkey (`file:line` error):** Verify roles are strictly one of `all`, `implementer`, `doc_writer`, or `verifier`, and fields under each role are strictly `instructions` or `files`.
- **Invalid `--role all` on `resolve`:** `all` is a shared inheritance layer, not a dispatchable role. Pass `implementer`, `doc_writer`, or `verifier` to `resolve --role`.
- **Home-relative `~/` path rejected in project config:** `~/` paths are only allowed in the global `~/.config/openspec-flow/flow-config.yaml`. Use a repo-relative path in `openspec/flow-config.yaml`.
- **Path traversal, backslash, or absolute path rejected:** Remove leading `/`, `..`, `.`, trailing slashes, backslashes, or Windows drive prefixes, and ensure symlinks stay inside the repository root (project) or global config / home directory (global).
- **Missing referenced instruction file on `validate --strict`, `resolve`, or `apply-flow` startup:** Confirm the file exists as a regular file at the resolved path shown in the error message. Use `show --layers` to inspect configured entries without failing on missing files.
- **`apply-flow` stops before Step 1 due to invalid YAML or config errors:** Run `python3 skills/apply-flow/scripts/flow_config.py validate --all --strict` to pinpoint syntax, schema, or path issues, fix the file (or remove stale entries with `set --remove` / `unset`), and retry.
- **Step 3 verification fails due to internal-detail leakage in manual pages:** Remove internal source/module file paths, private function/class/helper names, internal data structures, and internal code architecture from updated pages under `manual_dir`, keeping content focused on end-user workflows, commands, configuration, examples, and troubleshooting—or add an explicit override in your project `template_path` or `subagents.doc_writer` instructions if your manual intentionally covers internals.
- **Step 5 stops for Commit Plan approval after editing config, templates, or instruction files:** Creating or editing `openspec/flow-config.yaml`, `template_path`, or any project file referenced in `subagents.*.files` always requires explicit approval before committing. Review the Commit Plan and approve to commit locally.
- **`--append` / `--remove` rejected on `docs.*`:** Those flags apply only to `subagents.<role>.instructions` and `subagents.<role>.files`. Omit them when setting `docs.*` keys, and pass exactly one value.
- **Standalone `validate --path` resolves paths against the wrong base:** Files matching the active project `openspec/flow-config.yaml` or located inside a directory named `openspec` are validated as project scope; all other paths are validated as global scope. Pass `--openspec-dir` if your project config lives elsewhere.
- **YAML syntax errors (`Tab characters`, `Invalid indentation`, `Duplicate key`):** Replace tabs with 2-space indentation, remove duplicate keys, and avoid unsupported YAML features (anchors, aliases, tags, merge keys, inline mappings, document markers).
- **Project config deleted after `set --remove` or `unset`:** This is expected when no `docs:` or `subagents:` overrides remain; the repository cleanly falls back to global and built-in defaults.
- **`configure-flow` stops because `python3` or `flow_config.py` cannot run:** Fix your Python 3 environment or plugin installation and choose **Retry after I fix the environment** (or **Stop workflow here**). `configure-flow` never hand-edits YAML to bypass CLI validation.
- **`configure-flow` stops on invalid YAML or missing referenced instruction files:** Review the reported `file:line` diagnostic (or missing `subagents.<role>.files` list) and choose a recovery action—**Reset global flow-config to defaults**, **Delete broken project override**, **Create missing playbook file(s) with preview**, **Remove stale file reference(s) via set --remove**, or stop to fix manually.
- **`configure-flow` displays plain-text choices instead of a picker menu:** In headless sessions or harnesses without an interactive picker tool, reply directly with your chosen option.

## See Also

- [User's Manual Index](INDEX.md)
- [OpenSpec Flow README](../../README.md)
- [Flow Config and User Manual Specification](../../openspec/specs/flow-config-and-user-manual/spec.md)
