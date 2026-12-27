# Spec Delta

## MODIFIED Requirements

### Requirement: Multi-Harness Portability and Zero-Dependency Boundaries
All token-efficiency scripts, skill restructurings, and CLI enhancements SHALL remain strictly portable across Claude Code, OpenCode, Codex, and Antigravity and SHALL rely only on the Python 3 standard library for bundled tooling.

#### Scenario: Multi-harness plugin validation passes after skill restructuring
- **WHEN** any wave updates `skills/apply-flow/`, `skills/plan-waves/`, or optional `references/` subdirectories
- **THEN** `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` all pass without introducing harness-specific dependencies

#### Scenario: Bundled scripts remain stdlib-only Python 3
- **WHEN** `skills/apply-flow/scripts/decisions.py` or a repo-local token benchmark script runs in a clean Python 3 environment with no third-party packages installed
- **THEN** the script executes cleanly using standard library modules only and passes its `unittest` suite

### Requirement: Epic-1 Wave and Phase Cascade Naming Contract
All child work under `epic-1-token-efficiency` SHALL follow the 3-tier just-in-time OpenSpec cascade using `epic-1-token-efficiency-wave-<W>-<wave-slug>` for Tier 2 waves (`W = 1..4`) and `epic-1-token-efficiency-wave-<W>-phase-<P>-<phase-slug>` for Tier 3 phases (`P = 1..K` per wave), scaffolding each next tier strictly as proposal-only handoffs.

#### Scenario: Tier 1 scaffolds proposal-only wave handoffs
- **WHEN** Tier 1 completes planning for `epic-1-token-efficiency`
- **THEN** Waves 1 through 4 exist under `openspec/changes/epic-1-token-efficiency-wave-<W>-<wave-slug>/` containing only `.openspec.yaml` and `proposal.md` (`isPlanningComplete: false`), with zero `*-phase-*` directories created prematurely

#### Scenario: Tier 2 decomposes a wave into verbatim-prefixed phase handoffs
- **WHEN** Tier 2 investigates `epic-1-token-efficiency-wave-<W>-<wave-slug>`
- **THEN** it scaffolds atomic proposal-only phases named `epic-1-token-efficiency-wave-<W>-phase-<P>-<phase-slug>` carrying the full `epic-1-token-efficiency-wave-<W>` prefix verbatim and resolves every wave open question before execution via `apply-flow`
