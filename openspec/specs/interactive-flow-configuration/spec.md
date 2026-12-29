# interactive-flow-configuration Specification

## Purpose

Defines the cross-cutting contract for interactive global and per-project `flow-config.yaml` management (`docs:` settings, `detect-docs` starter templates, and `subagents:` role instructions and Markdown playbook files) via the `configure-flow` skill, wrapping the sibling `flow_config.py` CLI with preview, validation, path-safety, gate-precedence, and git-discipline guardrails.

## Requirements

### Requirement: Full Flow-Config Surface Coverage via Sibling CLI
The `configure-flow` skill SHALL wrap the existing sibling `skills/apply-flow/scripts/flow_config.py` CLI unchanged to inspect, configure, preview, validate, and reset the full `flow-config.yaml` surface—both `docs:` User's Manual settings / `detect-docs` starter templates and `subagents:` additive role instructions and files (`all`, `implementer`, `doc_writer`, `verifier`)—across global (`~/.config/openspec-flow/flow-config.yaml`) and sparse project (`openspec/flow-config.yaml`) layers.

#### Scenario: User inspects or edits docs and subagent settings interactively
- **WHEN** a user invokes `configure-flow` to inspect effective settings, change `docs.*` keys, adopt or write a `detect-docs` template, or add/remove `subagents.<role>.{instructions,files}`
- **THEN** `configure-flow` executes the sibling `flow_config.py` CLI (`show --layers`, `resolve --role`, `init`, `set`, `unset`, `reset`, `detect-docs`, `validate --all --strict`) rather than hand-editing YAML directly

#### Scenario: Missing runtime or invalid active YAML triggers immediate hard stop
- **WHEN** `python3` or `flow_config.py` cannot run, or active `flow-config.yaml` fails parsing or validation
- **THEN** `configure-flow` MUST stop immediately, surface exact `file:line` diagnostics where available, and offer safe recovery options without silently bypassing validation

### Requirement: Mandatory Dry-Run Previews, Strict Validation, and Non-Echo Prompting
`configure-flow` SHALL require a preview before every disk write (`--dry-run` for `flow_config.py` mutations and content preview for Markdown playbook files or starter templates), validate all active layers via `flow_config.py validate --all --strict` after applying, use the harness's native interactive picker (with plain-text fallback), and avoid reprinting already-confirmed previews after execution.

#### Scenario: Mutating flow-config requires dry-run preview and confirmation
- **WHEN** a user requests any mutating change (`init`, `set`, `unset`, `reset`, or template write)
- **THEN** `configure-flow` renders the `--dry-run` output (or template preview) above the picker, waits for explicit user confirmation before writing, runs `flow_config.py validate --all --strict` afterward, and emits a concise confirmation without reprinting the preview

### Requirement: Previewed Creation and Editing of Referenced Instruction Markdown Files
`configure-flow` SHALL support creating and editing Markdown playbook files referenced by `subagents.<role>.files` within strict layer-aware path boundaries (repo-relative for project scope; global config directory or `~/` home-relative for global scope), requiring explicit content preview and confirmation before writing and reminding users that custom instructions MUST NOT weaken mandatory `apply-flow` gates.

#### Scenario: Creating a project doc_writer playbook file and registering it in flow-config.yaml
- **WHEN** a user asks `configure-flow` to create a project instruction file such as `openspec/instructions/doc-writer.md` and attach it to `subagents.doc_writer.files`
- **THEN** `configure-flow` verifies the path is safe and repo-relative, previews the Markdown content and `--dry-run` `flow_config.py set --project subagents.doc_writer.files ... --append` change, writes only after explicit confirmation, and verifies `flow_config.py validate --all --strict` exits 0

#### Scenario: Custom instruction authoring enforces gate precedence and end-user manual clarity
- **WHEN** a user authors or edits role instructions via `configure-flow`
- **THEN** `configure-flow` notes that custom instructions augment task guidance only and cannot relax mandatory verification, decision-tracking, or commit gates, and explains that `subagents.doc_writer` instructions (or `template_path`) are the explicit override mechanism for the default end-user-only User's Manual boundary

### Requirement: Non-Intrusive Cross-Linking and Git Discipline
`configure-flow` SHALL remain a separate standalone skill with a concise cross-link from `skills/apply-flow/SKILL.md` (and docs/manifests), leaving `openspec/flow-config.yaml`, `template_path`, and any created or modified project `subagents.*.files` uncommitted by default.

#### Scenario: Project flow-config and instruction file edits stay uncommitted by default
- **WHEN** `configure-flow` creates, edits, or deletes `openspec/flow-config.yaml`, a project `template_path`, or a project `subagents.*.files` playbook
- **THEN** `configure-flow` reports `git status --short` and MUST NOT run `git add` or `git commit` unless the user explicitly requests and approves committing

### Requirement: Epic 6 One-Wave Cascade Convention
`epic-6-configure-flow` SHALL execute as a 3-tier just-in-time OpenSpec cascade with one Tier 2 wave (`epic-6-configure-flow-wave-1-configure-flow-skill`), decomposing in Tier 2 into atomic proposal-only Tier 3 phases carrying the `epic-6-configure-flow-wave-1` prefix verbatim.

#### Scenario: Epic 6 scaffolds a single proposal-only Wave 1 handoff
- **WHEN** Tier 1 planning for `epic-6-configure-flow` completes
- **THEN** `epic-6-configure-flow-wave-1-configure-flow-skill` exists as a proposal-only handoff (`isPlanningComplete: false`) ready for Tier 2 investigation and phase decomposition
