# Proposal

## Why

With `flow_config.py` and `apply-flow` already supporting layered `docs:` settings, `detect-docs` templates, and additive `subagents:` role instructions/playbooks, users need a dedicated interactive `configure-flow` skill—parallel to `configure-models`—to inspect, configure, preview, validate, and manage `flow-config.yaml` and referenced Markdown instruction files safely across all harnesses without memorizing CLI flags or hand-editing strict 2-space YAML.

## What Changes

- Create `skills/configure-flow/SKILL.md` (~95–115 lines, single-file, mirroring `skills/configure-models/SKILL.md`):
  - Sibling `flow_config.py` CLI discovery (`FLOW_CONFIG_CLI="python3 <apply-flow-skill-dir>/scripts/flow_config.py"`), HARD STOP on missing/broken runtime or invalid YAML (`file:line` diagnostics + safe recovery picker), and missing-file recovery via `show --layers`.
  - Interactive prompting guardrails: native picker (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`) with `plain-text fallback`, render-before-ask, terminal actions with `(Recommended)` on option 1, mandatory `--dry-run` / content preview before every write, post-confirmation non-echo, gate precedence (custom instructions MUST NOT weaken mandatory workflow/verification/decision/commit gates), and explicit end-user-only manual override guidance (`subagents.doc_writer` / `template_path`).
  - Step 1 (`show --layers` + `validate --all --strict`, Direct-Intent Shortcut, and Status-First Dashboard + 4-Action Hub covering subagent role instructions/playbooks, User's Manual `docs.*`/`detect-docs`, sparse project overrides/reset, and read-only `resolve --role`).
  - Step 2 (atomic preview-and-confirm for `init`, `set [--append|--remove]`, `unset`, `reset`, `detect-docs --write-template`, and Markdown playbook creation/editing with suggested default paths `openspec/instructions/<role>.md` / `~/.config/openspec-flow/instructions/<role>.md` and strict path-safety boundaries).
  - Step 3 (write confirmed Markdown file before `flow_config.py set ... --append`, run `flow_config.py validate --all --strict`, emit non-echo summary, report `git status --short`, and leave `openspec/flow-config.yaml`, `template_path`, and project `subagents.*.files` uncommitted by default with `Never run git add or git commit`).
  - Quick Command Reference and Red Flags sections.
- Create `skills/configure-flow/agents/openai.yaml` (`display_name`, `short_description`, `default_prompt` mirroring `configure-models`).
- Add a concise cross-link pointer to `configure-flow` inside `skills/apply-flow/SKILL.md` (`## Flow Config Policy`).
- Update `README.md`, `agent-plugin.json`, and `docs/manual/flow-config.md` to document `configure-flow` alongside the other 4 skills.
- Sync delta spec for `wave-execution-autonomy`.

## Capabilities

### New Capabilities

<!-- None; implements cross-cutting interactive-flow-configuration contract and modifies wave-execution-autonomy. -->

### Modified Capabilities

- `wave-execution-autonomy`: Add concise cross-link pointer to `configure-flow` inside `skills/apply-flow/SKILL.md` Flow Config Policy without adding runtime overhead.

## Impact

- **Parent Wave:** `openspec/changes/epic-6-configure-flow-wave-1-configure-flow-skill/`
- **Depends on:** None
- **Consumed by:** `epic-6-configure-flow-wave-1-phase-2-benchmarks-and-plugin-sync` and all `openspec-flow` users across Claude Code, OpenCode, Codex, and Antigravity
- **Target files:** `skills/configure-flow/SKILL.md`, `skills/configure-flow/agents/openai.yaml`, `skills/apply-flow/SKILL.md`, `README.md`, `agent-plugin.json`, `docs/manual/flow-config.md`, `openspec/specs/wave-execution-autonomy/spec.md`
