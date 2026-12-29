# Proposal

## Why

`openspec-flow` already ships a full zero-dependency Python 3 `skills/apply-flow/scripts/flow_config.py` CLI covering both `docs:` (User's Manual synchronization and `detect-docs` starter templates) and `subagents:` (additive inline instructions and referenced Markdown files across `all`, `implementer`, `doc_writer`, and `verifier`), plus `apply-flow` Steps 1–3 integration and Step 5 denylist enforcement. However, users still have to memorize `flow_config.py` subcommands/flags or hand-edit strict 2-space YAML to manage `flow-config.yaml` and referenced playbook files. Adding the dedicated `configure-flow` skill—parallel to `configure-models`—makes managing User's Manual settings and per-role subagent instructions safe, guided, and portable across all four plugin harnesses.

## What Changes

- Create the new `skills/configure-flow/` skill (`SKILL.md` + `agents/openai.yaml`) wrapping sibling `skills/apply-flow/scripts/flow_config.py` unchanged:
  - Status-first inspection (`show --layers`, `resolve --role <role>`) and direct-intent shortcuts.
  - Full `flow-config.yaml` coverage: `docs:` settings (`capture`, `manual_dir`, `template_path`, `index_file`, `exclude_internal`, `writer_band`), `detect-docs` starter template detection/writing, and `subagents:` (`all`, `implementer`, `doc_writer`, `verifier`) inline instructions and referenced files across global (`~/.config/openspec-flow/flow-config.yaml`) and sparse project (`openspec/flow-config.yaml`) layers.
  - Previewed creation and editing of referenced Markdown instruction playbooks (`subagents.*.files`) within strict layer-aware path-safety boundaries, enforcing gate-precedence clarity and explaining the end-user-only manual override seam.
  - Mandatory `--dry-run` / content previews, interactive native picker prompting with plain-text fallback, post-confirmation non-echo, `validate --all --strict` post-write verification, invalid-YAML / missing-file recovery, and leaving project config/template/instruction files uncommitted by default.
- Cross-link `configure-flow` concisely from `skills/apply-flow/SKILL.md` (Flow Config Policy), update `README.md`, `agent-plugin.json`, and `docs/manual/flow-config.md`.
- Add Effectiveness-First structural anchors for `configure-flow` (5-skill layout) and strip-mutation regression tests in `tests/token_benchmark.py` and `tests/test_token_benchmark.py`, refresh `docs/benchmarks/token-baseline.json`, and run multi-harness plugin sync, strict validation, Codex packaging check, and all `unittest` suites.
- **Handoff Output:** Decompose into atomic proposal-only Tier 3 phases named `epic-6-configure-flow-wave-1-phase-<P>-<phase-slug>`.

## Capabilities

### New Capabilities

<!-- None; fulfills cross-cutting `interactive-flow-configuration` capability and introduces deltas on existing capabilities below. -->

### Modified Capabilities

- `wave-execution-autonomy`: Add concise cross-link pointer to `configure-flow` inside `skills/apply-flow/SKILL.md` Flow Config Policy without adding runtime overhead.
- `token-footprint-benchmarking`: Add Effectiveness-First structural anchors and strip-mutation tests for `skills/configure-flow/SKILL.md` (5-skill layout) and refresh `docs/benchmarks/token-baseline.json`.

## Impact

- **Parent Epic:** `openspec/changes/epic-6-configure-flow/`
- **Depends on:** None (reuses existing `skills/apply-flow/scripts/flow_config.py` CLI settled in Epic 4 Wave 3 and Epic 5)
- **Consumed by:** All `openspec-flow` users across Claude Code, OpenCode, Codex, and Antigravity
- **Target files (downstream phases):** `skills/configure-flow/SKILL.md`, `skills/configure-flow/agents/openai.yaml`, `skills/apply-flow/SKILL.md`, `README.md`, `agent-plugin.json`, `docs/manual/flow-config.md`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, `openspec/specs/{wave-execution-autonomy,token-footprint-benchmarking}/spec.md`, and synced multi-harness plugin manifests (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`).

### Open Questions to Investigate

1. **Dashboard, Hub Menu & Direct-Intent UX:** What exact status-first dashboard layout and 3–4 hub menu options (mirroring `configure-models`) cover `subagents:` role instructions/files, `docs:` manual settings & `detect-docs` template, sparse project overrides/reset, and read-only `resolve --role` inspection cleanly within ~90–115 lines?
2. **Markdown Playbook Authoring, Default Paths & Missing-File Recovery:** When creating/editing a referenced Markdown playbook file, what exact preview-and-write ordering (write confirmed file before `flow_config.py set ... --append` so `validate --strict` passes atomically), suggested default paths (`openspec/instructions/<role>.md` vs. `~/.config/openspec-flow/instructions/<role>.md`), and missing-file recovery flow (using `show --layers` to recreate or prune stale references) should `configure-flow` enforce?
3. **5-Skill Benchmark Anchors & Atomic Phase Split:** Which exact Effectiveness-First anchor groups for `configure-flow` should be added to `tests/token_benchmark.py` (and corresponding strip-mutation tests in `tests/test_token_benchmark.py`), and how should Wave 1 split cleanly into atomic Tier 3 phases (e.g., Phase 1 skill + cross-links/docs, Phase 2 5-skill benchmarks + plugin sync)?
