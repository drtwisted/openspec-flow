# Design

## Context

`epic-4-flow-restructure` (Wave 3) introduced `flow-config.yaml` and `skills/apply-flow/scripts/flow_config.py` for Step 2 User's Manual synchronization, and `epic-5-subagent-instructions` extended `flow_config.py` and `skills/apply-flow/SKILL.md` with additive per-role `subagents.<role>.{instructions, files}` (`all`, `implementer`, `doc_writer`, `verifier`) and end-user-only manual guardrails.

Unlike `epic-3-configure-models` (which first had to expand `model_policy.py` with mutation and layer-inspection commands), `flow_config.py` already ships `show --layers`, `resolve [--override-capture ...] [--role ...]`, `init`, `set [--append|--remove]`, `unset`, `reset [--delete]`, `--dry-run`, `validate --all --strict`, and `detect-docs [--write-template]`. What is missing is a dedicated interactive skill—parallel to `skills/configure-models/`—so users can inspect and manage `flow-config.yaml` and referenced Markdown instruction files safely without memorizing CLI syntax or risking malformed 2-space YAML. See `proposal.md` for full motivation.

## Goals / Non-Goals

**Goals:**
- Provide a compact, portable, multi-harness `skills/configure-flow/` skill (`SKILL.md` + `agents/openai.yaml`) governing the full `flow-config.yaml` surface (`docs:` + `detect-docs` + `subagents:`).
- Wrap the existing sibling `skills/apply-flow/scripts/flow_config.py` CLI unchanged, preserving zero-dependency stdlib portability and exact `file:line` validation diagnostics.
- Enable end-to-end management of referenced Markdown playbook files (`subagents.<role>.files`) with content previews, explicit confirmation, and strict path-safety boundaries.
- Enforce `configure-models`-grade safety guardrails: hard stops on broken runtime or invalid YAML, mandatory `--dry-run` previews, `validate --all --strict` after every write, post-confirmation non-echo, gate-precedence guidance, and no-auto-commit git discipline.
- Cross-link `configure-flow` cleanly in `skills/apply-flow/SKILL.md`, `README.md`, `agent-plugin.json`, and `docs/manual/flow-config.md`, and lock all invariants with 5-skill `tests/token_benchmark.py` Effectiveness-First anchors, strip-mutation tests, refreshed baseline, and synced multi-harness manifests.

**Non-Goals:**
- Adding new subcommands (e.g., `diff` or presets) to `skills/apply-flow/scripts/flow_config.py` (deferred; existing CLI surface is already sufficient).
- Moving `flow_config.py` out of `skills/apply-flow/scripts/`.
- Splitting `skills/configure-flow/SKILL.md` into `references/*.md` files or adding runtime cost to `apply-flow` outside a single concise pointer.
- Relaxing any `apply-flow` safety gate or auto-committing project config/instruction files.

## Decisions

### Decision 1: Govern the full `flow-config.yaml` surface in `configure-flow` (D-001)
- **Choice:** `configure-flow` manages both `docs:` (User's Manual capture mode, `manual_dir`, `template_path`, `index_file`, `exclude_internal`, `writer_band`, and `detect-docs` template detection/writing) and `subagents:` (inline instructions and referenced playbook files for `all`, `implementer`, `doc_writer`, `verifier`) across global and sparse project layers.
- **Rationale:** Establishes a clean 1:1 pairing (`configure-models` ↔ `model-policy.yaml`, `configure-flow` ↔ `flow-config.yaml`) and avoids fragmenting User's Manual and subagent-instruction management into separate skills.
- **Alternatives considered:**
  - *Manage `subagents.*` only*: Rejected because `docs:` and `subagents:` live in the same `flow-config.yaml` file and interact closely (e.g., `subagents.doc_writer` overriding the default end-user-only manual boundary).

### Decision 2: Support previewed creation and editing of referenced instruction Markdown files (D-002)
- **Choice:** `configure-flow` may create or edit Markdown playbook files referenced in `subagents.<role>.files` (such as `openspec/instructions/doc-writer.md` for project scope or `~/.config/openspec-flow/instructions/common.md` for global scope), subject to strict layer-aware path safety, mandatory content preview + user confirmation before writing, post-write `flow_config.py validate --all --strict`, and leaving project files uncommitted by default.
- **Rationale:** `flow_config.py validate --strict` and `resolve` require every referenced file to exist as a regular file on disk; allowing previewed file creation/editing lets users complete file-backed instruction setup in one guided turn rather than dropping out to create files manually.
- **Alternatives considered:**
  - *Manage YAML pointers only*: Rejected because users would hit missing-file validation failures unless they manually authored files first.

### Decision 3: Single-wave epic reusing `flow_config.py` unchanged (D-003)
- **Choice:** Structure `epic-6-configure-flow` as a 1-wave epic (`epic-6-configure-flow-wave-1-configure-flow-skill`), keeping `skills/apply-flow/scripts/flow_config.py` unchanged and delegating Wave 1 phase decomposition (skill + cross-links/docs, then 5-skill benchmarks/baseline + plugin sync) to Tier 2.
- **Rationale:** `flow_config.py` already provides every needed read, mutation, `--dry-run`, attribution (`show --layers`, `resolve --role`), template (`detect-docs`), and strict validation command, so a separate CLI wave would add ceremony without functional value.
- **Alternatives considered:**
  - *2-wave epic adding `flow_config.py diff` or presets first*: Rejected for now because `show --layers` already prints per-field provenance and `[layer/role]` attribution; `diff`/presets remain clean future seams.

### Decision 4: Mirror `configure-models` architecture, cross-links, and git discipline (D-004)
- **Choice:** Discover `flow_config.py` in sibling `skills/apply-flow/scripts/` (matching `configure-models` -> `model_policy.py` and `plan-waves` -> `decisions.py`), add a concise pointer to `configure-flow` inside `skills/apply-flow/SKILL.md` (Flow Config Policy), update `README.md`, `agent-plugin.json`, and `docs/manual/flow-config.md`, leave `openspec/flow-config.yaml`, `template_path`, and project `subagents.*.files` uncommitted by default, and add dedicated `configure-flow` Effectiveness-First anchors in `tests/token_benchmark.py`.
- **Rationale:** Keeps all 5 skills (`apply-flow`, `plan-waves`, `plan-roadmap`, `configure-models`, `configure-flow`) consistent in UX, token discipline, multi-harness packaging, and benchmark enforcement.

## Wave Decomposition

```text
epic-6-configure-flow
  |
  +--> Wave 1: epic-6-configure-flow-wave-1-configure-flow-skill
         Owns: skills/configure-flow/{SKILL.md,agents/openai.yaml}, concise apply-flow
               Flow Config Policy pointer, README.md + agent-plugin.json + docs/manual/flow-config.md
               updates, 5-skill tests/token_benchmark.py Effectiveness-First anchors &
               strip-mutation tests, docs/benchmarks/token-baseline.json refresh, multi-harness
               manifest sync/validation/Codex packaging, and delta specs on
               wave-execution-autonomy and token-footprint-benchmarking.
         Handoff: epic-6-configure-flow-wave-1-phase-<P>-<phase-slug>
```

## Risks / Trade-offs

- **Surface 1 token footprint increase from adding a 5th skill:** Adding `skills/configure-flow/SKILL.md` and a brief pointer in `skills/apply-flow/SKILL.md` will grow Surface 1 total tokens until Wave 1 refreshes `docs/benchmarks/token-baseline.json`. → Keep `configure-flow/SKILL.md` as compact as `configure-models/SKILL.md` (~90–115 lines), keep the `apply-flow` pointer to a single clause, and refresh `token-baseline.json` deliberately in Wave 1's benchmark phase.
- **Accidental unsafe file writes when creating Markdown playbooks:** Allowing `configure-flow` to write Markdown files introduces path-safety risk if relative/global bounds are missed. → Explicitly enforce `flow_config.py`'s exact layer-aware path rules (repo-relative for project, global config dir or `~/` for global; no `..`, backslashes, or symlinks escaping base dir), always preview file contents + `--dry-run` config update before writing, and run `flow_config.py validate --all --strict` immediately afterward.
- **Missing-file recovery loop:** If an existing `flow-config.yaml` references a deleted instruction file, `resolve` and `validate --strict` fail while `show --layers` still succeeds. → Wave 1 will define a clear status-inspection and recovery workflow using `show --layers` first so users can either recreate the missing file or remove the stale pointer via `set --remove` / `unset`.

## Open Questions (Deferred to Tier 2 Wave 1)

1. **Dashboard, Hub Menu & Direct-Intent UX:** What exact status-first dashboard layout and 3–4 hub actions (e.g., edit `subagents:` role instructions/files, configure `docs:` manual settings & `detect-docs` template, manage sparse project overrides/reset, inspect effective additive resolution via `resolve --role`) best mirror `configure-models` while staying concise?
2. **Markdown Playbook Authoring & Ordering:** When creating a new instruction Markdown file and attaching it to `subagents.<role>.files`, should `configure-flow` write the confirmed Markdown file before executing `flow_config.py set ... --append` (so `validate --strict` passes atomically on the first run) and suggest a conventional default directory such as `openspec/instructions/<role>.md` (project) / `~/.config/openspec-flow/instructions/<role>.md` (global)?
3. **5-Skill Benchmark Anchors & Phase Split:** Which exact Effectiveness-First anchor groups for `configure-flow` should be added to `tests/token_benchmark.py` (analogous to `configure-models`'s 5 groups), and how should Wave 1 split cleanly into atomic Tier 3 phases?
