# Design

## Context

`epic-6-configure-flow` establishes a dedicated interactive `configure-flow` skill wrapping the existing zero-dependency sibling CLI `skills/apply-flow/scripts/flow_config.py` unchanged across both `docs:` (User's Manual settings and `detect-docs` starter templates) and `subagents:` (additive inline instructions and referenced Markdown playbooks for `all`, `implementer`, `doc_writer`, and `verifier`).

`skills/configure-models/SKILL.md` (93 lines) and `skills/configure-models/agents/openai.yaml` provide the exact architectural pattern for a compact, interactive configuration wizard with sibling CLI discovery, mandatory `--dry-run` previews, native picker prompting with plain-text fallback, post-confirmation non-echo, strict post-write validation, and no-auto-commit git discipline. See `proposal.md` and parent epic `design.md` for full motivation.

## Goals / Non-Goals

**Goals:**
- Author compact, portable `skills/configure-flow/SKILL.md` (~95–115 lines) and `skills/configure-flow/agents/openai.yaml` covering the complete `flow-config.yaml` surface and Markdown playbook authoring.
- Reuse `skills/apply-flow/scripts/flow_config.py` unchanged (`show --layers`, `resolve`, `init`, `set`, `unset`, `reset`, `validate --all --strict`, `detect-docs`).
- Cross-link `configure-flow` concisely in `skills/apply-flow/SKILL.md` (Flow Config Policy), `README.md`, `agent-plugin.json`, and `docs/manual/flow-config.md`.
- Enforce 5 Effectiveness-First anchor groups on `skills/configure-flow/SKILL.md` in `tests/token_benchmark.py` (33 → 38 total checks across 5 skills) with strip-mutation regression tests in `tests/test_token_benchmark.py`, refreshed `docs/benchmarks/token-baseline.json`, and synced/validated multi-harness manifests.

**Non-Goals:**
- Modifying `skills/apply-flow/scripts/flow_config.py` or adding new CLI subcommands.
- Splitting `skills/configure-flow/SKILL.md` into `references/*.md` files.
- Auto-committing `openspec/flow-config.yaml`, `template_path`, or project `subagents.*.files`.

## Decisions

### Decision 1: Status-first dashboard, direct-intent shortcut, and 4-action hub UX (D-001)
- **Choice:** Structure `skills/configure-flow/SKILL.md` to mirror `configure-models` cleanly:
  1. **Overview & CLI Discovery:** Locate sibling `flow_config.py` (`FLOW_CONFIG_CLI="python3 <apply-flow-skill-dir>/scripts/flow_config.py"`), explain precedence (`defaults < global < project` for `docs:`; additive `global all -> project all -> global <role> -> project <role>` for `subagents:`), and enforce HARD STOP on broken runtime or invalid YAML (`file:line` diagnostics).
  2. **Interactive Prompting & Guardrails:** Native picker (`ask_question`, `AskUserQuestion`, `question`, `request_user_input`) with `plain-text fallback`, render-before-ask, terminal actions with `(Recommended)` on option 1, mandatory `--dry-run` / content preview before every write, post-confirmation non-echo, gate precedence (custom instructions MUST NOT weaken mandatory workflow/verification/decision/commit gates), and explicit end-user-only manual override guidance (`subagents.doc_writer` / `template_path`).
  3. **Step 1 (Inspect State & Route Intent):** Run `$FLOW_CONFIG_CLI show --layers` first (does not fail on missing referenced files) and `$FLOW_CONFIG_CLI validate --all --strict` to detect any missing referenced playbooks. If the user stated a concrete action (Direct-Intent Shortcut), jump straight to Step 2; otherwise render a compact status dashboard (`docs:` table + `subagents:` per-role summary + missing-file warning if any) above a 4-action hub:
     - `(Recommended) Edit subagent role instructions & playbook files (all / implementer / doc_writer / verifier)`
     - `Configure User's Manual docs settings & starter template (docs.* / detect-docs)`
     - `Manage sparse project overrides & reset (openspec/flow-config.yaml)`
     - `Inspect resolved effective config per role (read-only resolve --role)`
  4. **Step 2 (Preview & Confirm)** and **Step 3 (Apply, Validate & Git Discipline)** + **Quick Command Reference** + **Red Flags**.
- **Rationale:** Matches `configure-models` muscle memory, handles both guided and direct-intent invocations in minimal turns, and fits cleanly inside ~95–115 lines.
- **Alternatives considered:**
  - *Minimal 2-action hub (subagents vs. docs)*: Rejected because sparse project reset/cleanup and read-only `resolve --role` inspection are frequent workflows worth explicit first-class visibility.

### Decision 2: Atomic playbook write ordering, conventional default paths, and missing-file recovery (D-002)
- **Choice:**
  - **Authoring & write order:** When creating or editing a Markdown playbook file referenced in `subagents.<role>.files`, enforce `flow_config.py`'s exact layer-aware path rules (repo-relative for project; global config dir or `~/` for global; reject `..`, `.`, `\`, leading `/` in project, and escaping symlinks). Render the full Markdown content preview **and** the `$FLOW_CONFIG_CLI set --global|--project subagents.<role>.files <path> --append --dry-run` output in one turn above a confirmation picker (`(Recommended) Apply this change` / `Cancel without writing`). Upon confirmation, write the Markdown file **first**, then run `$FLOW_CONFIG_CLI set ... --append` (without `--dry-run`), then run `$FLOW_CONFIG_CLI validate --all --strict`.
  - **Conventional default paths:** When the user asks to create a playbook without naming a path, suggest `openspec/instructions/<role>.md` (project) or `~/.config/openspec-flow/instructions/<role>.md` (global), while accepting any user-chosen safe path.
  - **Recovery flows:**
    - *Invalid active YAML:* Surface exact `file:line` diagnostic and offer safe picker recovery (`Reset global flow-config to defaults`, `Delete broken project override`, or `Stop while I fix the file manually`).
    - *Missing referenced instruction file(s):* Use `show --layers` to display the missing path(s) and offer (`Create missing playbook file(s) with preview`, `Remove stale file reference(s) via set --remove`, or `Stop while I fix manually`).
  - **Git discipline:** After any write touching `openspec/flow-config.yaml`, `template_path`, or project `subagents.*.files`, report `git status --short`, leave them `uncommitted by default`, and `Never run git add or git commit` unless the user explicitly asks and approves.
- **Rationale:** Writing the confirmed Markdown file before `flow_config.py set ... --append` ensures `validate --all --strict` passes atomically on the first run; explicit recovery paths eliminate dead-ends when a playbook is moved or deleted.
- **Alternatives considered:**
  - *Require user to provide an exact path every time*: Rejected as unnecessary friction for common project/global playbook setups.

### Decision 3: 5 `configure-flow` Effectiveness-First anchor groups (38 total checks) and 2-phase decomposition (D-003)
- **Choice:**
  - Add `_CONFIGURE_FLOW_ANCHORS` with 5 anchor groups to `tests/token_benchmark.py` and register `"configure-flow"` in `evaluate_effectiveness_invariants()` (raising total checks across all 5 skills from `33` to `38`):
    1. `flow_config_cli_and_hard_stop`: `flow_config.py`/`$FLOW_CONFIG_CLI`, subcommands (`show --layers`, `resolve`, `init`, `set`, `unset`, `reset`, `validate`, `detect-docs`), `HARD STOP`, and malformed/invalid YAML diagnostic + never hand-editing YAML to bypass CLI.
    2. `dry_run_preview_and_interactive_prompting`: mandatory `--dry-run` preview, native interactive picker tools (`ask_question`..`request_user_input`), `plain-text fallback`, and post-confirmation non-echo (`_NO_REPRINT_RE`).
    3. `subagent_roles_playbooks_and_gate_precedence`: canonical roles (`all`, `implementer`, `doc_writer`, `verifier`), Markdown playbook creation/editing + path-safety rules (`openspec/instructions/`), gate precedence (cannot weaken mandatory gates), and end-user-only manual override guidance (`doc_writer` / `template_path`).
    4. `sparse_project_overrides_and_reset`: `~/.config/openspec-flow/flow-config.yaml`, `openspec/flow-config.yaml`, `unset --project`, `reset --project`.
    5. `docs_templates_and_git_discipline`: `docs.*` / `detect-docs`, `uncommitted by default`, and `Never run git add or git commit`.
  - **Atomic Phase Decomposition** (carrying `<wave-prefix>` = `epic-6-configure-flow-wave-1` verbatim):
    1. **`epic-6-configure-flow-wave-1-phase-1-skill-and-cross-links`**: Create `skills/configure-flow/SKILL.md` and `skills/configure-flow/agents/openai.yaml`; add concise `configure-flow` cross-link to `skills/apply-flow/SKILL.md` (Flow Config Policy); update `README.md`, `agent-plugin.json`, and `docs/manual/flow-config.md`; sync `wave-execution-autonomy`; verify existing unit tests (`skills/apply-flow/scripts`, `skills/plan-roadmap/scripts`, and `tests/test_token_benchmark.py` excluding final 5-skill baseline refresh).
    2. **`epic-6-configure-flow-wave-1-phase-2-benchmarks-and-plugin-sync`**: Add `_CONFIGURE_FLOW_ANCHORS` (5 groups, 33 → 38 checks) in `tests/token_benchmark.py`; update `tests/test_token_benchmark.py` total-check assertions, add strip-mutation regression entries covering every `configure-flow` anchor pattern, and add `test_configure_flow_anchors_pass`; refresh `docs/benchmarks/token-baseline.json`; sync `token-footprint-benchmarking`; run `scripts/sync_plugin.py --root .`, `scripts/validate_plugin.py --root . --strict`, `scripts/package_codex.py --root . --check`, `tests/token_benchmark.py --check`, and all `unittest` suites.
- **Rationale:** Mirrors `epic-3-configure-models-wave-2` cleanly, isolating skill/documentation authoring from 5-skill benchmark hardening and multi-harness manifest synchronization.
- **Alternatives considered:**
  - *Single combined phase*: Rejected to keep reviewable phase scopes small and preserve clean separation between skill authoring and benchmark/manifest calibration.

## Risks / Trade-offs

- **Surface 1 token jump in Phase 1 before Phase 2 baseline refresh** → `tests/token_benchmark.py --check` will naturally flag Surface 1 growth after Phase 1 adds the 5th skill until Phase 2 adds `_CONFIGURE_FLOW_ANCHORS` and runs `--write-baseline docs/benchmarks/token-baseline.json`. Phase 1 verifies all existing 33 anchors and unit tests stay green (note: `test_surface_1_skills_and_references` and existing tests do not fail on a new skill file, and Phase 2 adds explicit `"skills/configure-flow/SKILL.md"` + `38`-check assertions and refreshes the baseline).
- **Brief cross-link edit in `skills/apply-flow/SKILL.md`** → Must preserve every regex in `flow_config_and_user_manual` and `subagent_role_instructions_and_manual_guardrails` (verified by Phase 1 running `python3 -m unittest discover -s tests -p 'test_*.py' -v`).

## Open Questions

None. All Wave 1 open questions are settled above and recorded in `decisions/D-001` through `D-003`.
