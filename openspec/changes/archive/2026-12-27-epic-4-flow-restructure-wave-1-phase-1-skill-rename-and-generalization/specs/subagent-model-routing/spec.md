# Spec Delta

## MODIFIED Requirements

### Requirement: First-Run Interactive Policy Onboarding
On the first implementation launch where neither a global nor a project model-policy YAML exists, the workflow SHALL inspect the live available models/tiers, present a clear preview of the resulting routing table, cost ceiling, and editable file path, and confirm via the native picker (or plain-text fallback) before writing the YAML config. Subsequent launches SHALL read the config silently without re-prompting.

#### Scenario: First launch previews routing flow and saves editable YAML upon confirmation
- **WHEN** `apply-flow` starts and no active model-policy YAML exists
- **THEN** the workflow renders the resolved routing flow and target config path in the message body, confirms via the native picker (allowing inline adjustments via `Other`), writes the YAML config, records an `attended` decision, and proceeds into normal execution

#### Scenario: Subsequent launch reads existing policy silently
- **WHEN** `apply-flow` starts and an active valid model-policy YAML already exists
- **THEN** the workflow loads and resolves the policy without pausing for onboarding

### Requirement: Zero-Dependency Stdlib Policy CLI and Multi-Harness Portability
All bundled policy parsing, seeding, resolution, and strict validation tooling (`skills/apply-flow/scripts/model_policy.py`) SHALL use Python 3 standard library modules only, remain portable across Antigravity, Claude Code, OpenCode, and Codex, and pass repository plugin validation and token-efficiency invariants.

#### Scenario: Policy CLI operates cleanly with Python 3 standard library only
- **WHEN** `model_policy.py` (`init`, `show`, `resolve`, `validate --strict`) runs in a clean Python 3 environment without third-party packages such as PyYAML
- **THEN** all commands execute cleanly, enforce strict schema validation on malformed YAML, and pass the bundled `unittest` suite alongside `sync_plugin.py`, `validate_plugin.py --strict`, `package_codex.py --check`, and `tests/token_benchmark.py --check`

### Requirement: Epic-2 Wave and Phase Cascade Naming Contract
All child work under `epic-2-model-routing` SHALL follow the 3-tier just-in-time OpenSpec cascade using `epic-2-model-routing-wave-<W>-<wave-slug>` for Tier 2 waves (`W = 1..2`) and `epic-2-model-routing-wave-<W>-phase-<P>-<phase-slug>` for Tier 3 phases (`P = 1..K` per wave), scaffolding each next tier strictly as proposal-only handoffs.

#### Scenario: Tier 1 scaffolds proposal-only wave handoffs
- **WHEN** Tier 1 completes planning for `epic-2-model-routing`
- **THEN** Waves 1 and 2 exist under `openspec/changes/epic-2-model-routing-wave-<W>-<wave-slug>/` containing only `.openspec.yaml` and `proposal.md` (`isPlanningComplete: false`), with zero `*-phase-*` directories created prematurely

#### Scenario: Tier 2 decomposes a wave into verbatim-prefixed phase handoffs
- **WHEN** Tier 2 investigates `epic-2-model-routing-wave-<W>-<wave-slug>`
- **THEN** it scaffolds atomic proposal-only phases named `epic-2-model-routing-wave-<W>-phase-<P>-<phase-slug>` carrying the full `epic-2-model-routing-wave-<W>` prefix verbatim and resolves every wave open question before execution via `apply-flow`
