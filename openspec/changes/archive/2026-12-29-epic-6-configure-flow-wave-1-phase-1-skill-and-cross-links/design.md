# Design

## Context

Phase 1 of Wave 1 (`epic-6-configure-flow-wave-1-configure-flow-skill`) implements the dedicated interactive `configure-flow` skill and all repository cross-links/documentation updates, grounded directly in parent wave `design.md` (Decisions D-001 through D-003) and `openspec/specs/interactive-flow-configuration/spec.md`.

`skills/configure-models/SKILL.md` (93 lines) and `skills/configure-models/agents/openai.yaml` serve as the structural reference for single-file skill layout, sibling CLI discovery, mandatory `--dry-run` previews, native picker prompting with plain-text fallback, post-confirmation non-echo, strict post-write validation, and uncommitted-by-default git discipline.

## Goals / Non-Goals

**Goals:**
- Create compact, single-file `skills/configure-flow/SKILL.md` (~95–115 lines) and `skills/configure-flow/agents/openai.yaml` wrapping `skills/apply-flow/scripts/flow_config.py` unchanged.
- Cover the complete `flow-config.yaml` surface (`docs.*`, `detect-docs` starter templates, and `subagents.{all,implementer,doc_writer,verifier}.{instructions,files}`) across global (`~/.config/openspec-flow/flow-config.yaml`) and sparse project (`openspec/flow-config.yaml`) layers.
- Support previewed creation and editing of referenced Markdown playbook files with atomic write ordering, conventional default paths, layer-aware path-safety boundaries, gate-precedence clarity, end-user-only manual override guidance, and safe recovery flows for invalid YAML or missing files.
- Cross-link `configure-flow` concisely inside `skills/apply-flow/SKILL.md` (`## Flow Config Policy`), and update `README.md`, `agent-plugin.json`, and `docs/manual/flow-config.md`.
- Keep all existing unit test suites passing without modifying `flow_config.py`, `tests/token_benchmark.py`, or `docs/benchmarks/token-baseline.json` (deferred to Phase 2).

**Non-Goals:**
- Editing `skills/apply-flow/scripts/flow_config.py` or adding CLI subcommands.
- Adding `_CONFIGURE_FLOW_ANCHORS`, refreshing `docs/benchmarks/token-baseline.json`, or running multi-harness manifest sync (`scripts/sync_plugin.py`) — all owned by Phase 2.
- Splitting `skills/configure-flow/SKILL.md` into `references/*.md` files.

## Decisions

### 1. Single-File `skills/configure-flow/SKILL.md` Layout (Grounded in Wave 1 D-001 & D-002)
- **Frontmatter:** `name: configure-flow` and concise description covering global (`~/.config/openspec-flow/flow-config.yaml`) and sparse project (`openspec/flow-config.yaml`) `docs:` settings, `detect-docs` templates, and `subagents:` role instructions/playbooks.
- **Overview & CLI Discovery:** Set `FLOW_CONFIG_CLI="python3 <apply-flow-skill-dir>/scripts/flow_config.py"`. Explain precedence (`defaults < global < project` for `docs:`; additive `global all -> project all -> global <role> -> project <role>` for `subagents:`). Enforce **HARD STOP** on missing/broken runtime (never hand-edit YAML to bypass CLI), invalid active YAML (`file:line` diagnostic + picker recovery: reset global to defaults / delete broken project override / stop), and missing referenced instruction files (`show --layers` + picker recovery: create missing playbook with preview / remove stale reference via `set --remove` / stop).
- **Interactive Prompting & Guardrails:** Prefer native picker (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`) with `plain-text fallback`, render-before-ask, terminal actions with `(Recommended)` first and built-in `Other` hint, mandatory `--dry-run` / content preview before every write, post-confirmation non-echo (do not reprint confirmed preview/dashboard), **gate precedence** (custom role instructions augment task guidance and MUST NOT weaken mandatory workflow, verification, decision-tracking, or commit gates), and **end-user-only manual override guidance** (`subagents.doc_writer` instructions/files or `template_path` are the explicit override mechanism for the default end-user-only User's Manual boundary).
- **Step 1 (Inspect State & Route Intent):** Run `$FLOW_CONFIG_CLI show --layers` and `$FLOW_CONFIG_CLI validate --all --strict`. Support Direct-Intent Shortcut; otherwise render a compact status dashboard (`docs:` + `subagents:` + missing-file warning if any) above the 4-action hub:
  1. `(Recommended) Edit subagent role instructions & playbook files (all / implementer / doc_writer / verifier)`
  2. `Configure User's Manual docs settings & starter template (docs.* / detect-docs)`
  3. `Manage sparse project overrides & reset (openspec/flow-config.yaml)`
  4. `Inspect resolved effective config per role (read-only resolve --role)`
- **Step 2 (Preview & Confirm):** Map intents to `init`, `set [--append|--remove]`, `unset`, `reset`, `detect-docs [--write-template]`, `resolve --role`, and Markdown playbook authoring (suggest `openspec/instructions/<role>.md` for project or `~/.config/openspec-flow/instructions/<role>.md` for global; enforce strict path safety: repo-relative for project, global config dir or `~/` for global, rejecting `..`, `.`, `\`, leading `/` in project, and escaping symlinks). Render full Markdown content preview plus `--dry-run` YAML/layer delta above `(Recommended) Apply this change` / `Cancel without writing`.
- **Step 3 (Apply, Validate & Git Discipline):** Write confirmed Markdown playbook file **first**, then execute `$FLOW_CONFIG_CLI set ... --append` (or other confirmed CLI mutation), run `$FLOW_CONFIG_CLI validate --all --strict`, emit concise non-echo confirmation, report `git status --short`, leave `openspec/flow-config.yaml`, `template_path`, and project `subagents.*.files` `uncommitted by default`, and `Never run git add or git commit` unless explicitly asked and approved.
- **Quick Command Reference & Red Flags:** Compact reference table covering `show --layers`, `resolve`, `init`, `set`, `unset`, `reset`, `validate`, `detect-docs`, followed by concise Red Flags matching all safety invariants.

### 2. Cross-Links, Metadata & End-User Manual Updates
- **`skills/configure-flow/agents/openai.yaml`:** Mirror `skills/configure-models/agents/openai.yaml` with `display_name: "Configure Flow"`, concise `short_description`, and `default_prompt` invoking `$configure-flow`.
- **`skills/apply-flow/SKILL.md` (`## Flow Config Policy`):** Add a single concise sentence/clause pointing to `configure-flow` for interactive setup and fine-tuning of `~/.config/openspec-flow/flow-config.yaml`, `openspec/flow-config.yaml`, `detect-docs` templates, and `subagents:` role playbooks, preserving every existing regex anchor verbatim.
- **`README.md` & `agent-plugin.json`:** Document `configure-flow` in `README.md` (Included Skills and Claude Code / Codex / Manual 5-skill copy lists) and update `agent-plugin.json` description/keywords to mention flow configuration (manifest sync across `.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/` runs in Phase 2).
- **`docs/manual/flow-config.md`:** Add end-user-focused guidance pointing to the interactive `configure-flow` skill in `Overview`, `Usage`, and `See Also` while adhering strictly to the end-user-only User's Manual boundary.

## Risks / Trade-offs

- **Preserving `skills/apply-flow/SKILL.md` anchors:** Editing `## Flow Config Policy` must not disturb any existing `flow_config_and_user_manual` or `subagent_role_instructions_and_manual_guardrails` regexes. Mitigated by running `python3 -m unittest discover -s tests -p 'test_*.py' -v` before completion.
- **Surface 1 baseline drift until Phase 2:** Adding `skills/configure-flow/SKILL.md` naturally grows Surface 1 token counts; `tests/token_benchmark.py --check` baseline refresh and 5-skill manifest sync are intentionally scoped to Phase 2 per Wave 1 D-003.
