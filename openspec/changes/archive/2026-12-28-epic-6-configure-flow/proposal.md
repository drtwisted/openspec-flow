# Proposal

## Why

While `openspec-flow` already ships layered `flow-config.yaml` configuration (`~/.config/openspec-flow/flow-config.yaml` + optional sparse `openspec/flow-config.yaml`) and a complete zero-dependency Python 3 `flow_config.py` CLI covering both `docs:` (User's Manual sync and `detect-docs` starter templates) and `subagents:` (additive inline instructions and referenced Markdown files for `all`, `implementer`, `doc_writer`, and `verifier`), users currently have to memorize CLI flags or hand-edit strict 2-space YAML to manage these settings. Introducing a dedicated `configure-flow` skill—parallel to `configure-models`—gives users a safe, interactive, multi-harness wizard to inspect, configure, preview, validate, and manage `flow-config.yaml` and referenced instruction playbooks without fighting YAML syntax or breaking strict path/validation invariants.

## What Changes

Organize the interactive flow-configuration initiative as a 3-tier, just-in-time OpenSpec cascade (`epic-6-configure-flow` -> 1 Wave -> atomic Phases):

- **In-Scope:**
  - **Wave 1 (`epic-6-configure-flow-wave-1-configure-flow-skill`):** Add the new `skills/configure-flow/` skill (`SKILL.md` + `agents/openai.yaml`) wrapping the existing sibling `skills/apply-flow/scripts/flow_config.py` CLI unchanged. Cover the full `flow-config.yaml` surface (`docs:` User's Manual settings, `detect-docs` starter template detection/writing, and `subagents:` role instructions and Markdown playbook files across `all`, `implementer`, `doc_writer`, and `verifier`). Support creating and editing referenced instruction Markdown files (`subagents.*.files`) with content preview, explicit confirmation, and strict path-safety boundaries. Enforce mandatory `--dry-run` preview before every `flow_config.py` write, `validate --all --strict` after mutations, interactive native picker with plain-text fallback, post-confirmation non-echo, gate-precedence guidance, and leaving `openspec/flow-config.yaml`, `template_path`, and project `subagents.*.files` uncommitted by default. Cross-link `configure-flow` from `skills/apply-flow/SKILL.md` (Flow Config Policy), `README.md`, `agent-plugin.json`, and `docs/manual/flow-config.md`, add 5-skill Effectiveness-First anchors and strip-mutation tests in `tests/token_benchmark.py` / `tests/test_token_benchmark.py`, refresh `docs/benchmarks/token-baseline.json`, and sync/validate all multi-harness plugin manifests and Codex packaging.
- **Deferred (with Explicit Extension Seams):**
  - Additional `flow_config.py` CLI subcommands such as `diff` or named `docs:` presets (reusing the existing `flow_config.py` CLI leaves a clean seam to add them later without changing `configure-flow`'s core workflow).
  - Custom/open subagent role names beyond the canonical set (`all`, `implementer`, `doc_writer`, `verifier`) and per-role replace-vs-append merge modes (already deferred with clean seams in `epic-5-subagent-instructions`).
- **Dropped:**
  - Modifying `skills/apply-flow/scripts/flow_config.py` or moving it out of `skills/apply-flow/scripts/` (existing CLI already covers `show --layers`, `resolve --role`, `init`, `set --append/--remove`, `unset`, `reset`, `--dry-run`, `validate --strict`, and `detect-docs`; moving breaks sibling discovery and existing installs).
  - Prompt-only raw YAML editing that bypasses `flow_config.py` validation or skips `--dry-run` previews.
  - Auto-committing `openspec/flow-config.yaml`, `template_path`, or project `subagents.*.files` (conflicts with `apply-flow` Step 5's denylist).
  - Adding third-party Python dependencies or non-standard keys inside `openspec/config.yaml`.
- **Deferred Technical Decisions (delegated to Wave 1):**
  - Exact `skills/configure-flow/SKILL.md` dashboard layout, hub menu options, direct-intent shortcuts, Markdown playbook creation/editing preview flow, and invalid-YAML / missing-file recovery prompts -> **Wave 1**.
  - Exact `apply-flow` Flow Config Policy cross-link wording, `tests/token_benchmark.py` Effectiveness-First anchor group design for `configure-flow`, strip-mutation test matrix, and 5-skill baseline refresh -> **Wave 1**.

### 3-Tier Wave-to-Phase Cascade Summary

1. **Tier 1 (this epic):** `epic-6-configure-flow` defines cross-cutting interactive flow-configuration contracts, scope partitions, and scaffolds 1 proposal-only Wave handoff (`epic-6-configure-flow-wave-1-configure-flow-skill`).
2. **Tier 2 (`plan-waves`):** Wave 1 is investigated just-in-time against the live codebase and decomposed into atomic `epic-6-configure-flow-wave-1-phase-<P>-<phase-slug>` proposal-only handoffs.
3. **Tier 3 (`apply-flow`):** Each Phase is planned just-in-time (`isPlanningComplete: false`), implemented, independently verified, archived, and committed.

## Capabilities

### New Capabilities

- `interactive-flow-configuration`: Cross-cutting contract for interactive global and per-project `flow-config.yaml` management (`docs:` settings, `detect-docs` starter templates, and `subagents:` role instructions and referenced Markdown playbook files) via the `configure-flow` skill, wrapping the sibling `flow_config.py` CLI with mandatory previews, strict validation, path safety, gate precedence, git discipline, and the `epic-6-configure-flow` 1-wave cascade.

### Modified Capabilities

<!-- Downstream Wave 1 will introduce concrete delta specs on existing capabilities (`wave-execution-autonomy` for the `apply-flow` cross-link and `token-footprint-benchmarking` for the 5-skill Effectiveness-First anchors and baseline refresh) once Wave 1 settles its detailed contracts. -->

## Impact

- **Planning artifacts (Tier 1):** `openspec/changes/epic-6-configure-flow/` and 1 proposal-only wave handoff (`openspec/changes/epic-6-configure-flow-wave-1-configure-flow-skill/`).
- **Downstream implementation targets (Wave 1):** `skills/configure-flow/SKILL.md`, `skills/configure-flow/agents/openai.yaml`, `skills/apply-flow/SKILL.md`, `README.md`, `agent-plugin.json`, `docs/manual/flow-config.md`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, `openspec/specs/{interactive-flow-configuration,wave-execution-autonomy,token-footprint-benchmarking}/spec.md`, and synced multi-harness plugin manifests (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`).
