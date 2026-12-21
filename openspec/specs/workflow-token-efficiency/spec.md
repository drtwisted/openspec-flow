# workflow-token-efficiency Specification

## Purpose

Defines the cross-cutting effectiveness-first token-efficiency guardrails, multi-harness and zero-dependency system boundaries, baseline-driven optimization discipline, and epic-1 wave-to-phase cascade conventions governing all waves of `epic-1-token-efficiency`.

## Requirements

### Requirement: Effectiveness-First Token Efficiency Guardrail
Every token-efficiency optimization in `openspec-flow` SHALL preserve or improve workflow effectiveness, gate safety, agent comprehension, and end-to-end execution efficiency, and SHALL NOT sacrifice execution efficiency, verification rigor, or accuracy for the mere sake of reducing raw token counts.

#### Scenario: Proposed token cut degrades execution efficiency or safety
- **WHEN** an optimization would reduce prompt or output tokens by weakening a mandatory safety gate (Explore-First, independent Step 2 verification, strict decision validation, or non-simple Step 4 approval), omitting essential context needed to avoid retries, or inducing extra agent round-trips
- **THEN** the optimization MUST be rejected in favor of an approach that preserves or improves both effectiveness and net end-to-end efficiency

#### Scenario: Net-positive token reduction preserves all invariants
- **WHEN** an optimization removes duplicate prose, redundant unchanged-state validations, or verbose boilerplate while retaining clear instructions, strict validation invariants, and zero added retries
- **THEN** the optimization qualifies as valid under the effectiveness-first guardrail

### Requirement: Evidence-Backed Baseline Before Optimization
The initiative SHALL establish a reproducible, repo-local baseline measurement and regression check in Wave 1 before modifying skill prompts, CLI output contracts, or subagent verification payloads in Waves 2 through 4.

#### Scenario: Wave 1 delivers repeatable local benchmarks without requiring private transcripts
- **WHEN** Wave 1 executes its measurement harness against the repository without external session transcripts
- **THEN** it produces deterministic baseline metrics covering skill prompt footprint, CLI output verbosity, and workflow validation/handoff surfaces, while optionally accepting external transcript paths when provided

#### Scenario: Downstream waves verify changes against the baseline harness
- **WHEN** Waves 2, 3, or 4 modify skill files, `decisions.py`, or subagent contracts
- **THEN** each wave measures its before-and-after impact using the Wave 1 benchmark harness and confirms no regressions in plugin validation or decision tracking tests

### Requirement: Multi-Harness Portability and Zero-Dependency Boundaries
All token-efficiency scripts, skill restructurings, and CLI enhancements SHALL remain strictly portable across Claude Code, OpenCode, Codex, and Antigravity and SHALL rely only on the Python 3 standard library for bundled tooling.

#### Scenario: Multi-harness plugin validation passes after skill restructuring
- **WHEN** any wave updates `skills/apply-wave/`, `skills/plan-waves/`, or optional `references/` subdirectories
- **THEN** `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` all pass without introducing harness-specific dependencies

#### Scenario: Bundled scripts remain stdlib-only Python 3
- **WHEN** `skills/apply-wave/scripts/decisions.py` or a repo-local token benchmark script runs in a clean Python 3 environment with no third-party packages installed
- **THEN** the script executes cleanly using standard library modules only and passes its `unittest` suite

### Requirement: Epic-1 Wave and Phase Cascade Naming Contract
All child work under `epic-1-token-efficiency` SHALL follow the 3-tier just-in-time OpenSpec cascade using `epic-1-token-efficiency-wave-<W>-<wave-slug>` for Tier 2 waves (`W = 1..4`) and `epic-1-token-efficiency-wave-<W>-phase-<P>-<phase-slug>` for Tier 3 phases (`P = 1..K` per wave), scaffolding each next tier strictly as proposal-only handoffs.

#### Scenario: Tier 1 scaffolds proposal-only wave handoffs
- **WHEN** Tier 1 completes planning for `epic-1-token-efficiency`
- **THEN** Waves 1 through 4 exist under `openspec/changes/epic-1-token-efficiency-wave-<W>-<wave-slug>/` containing only `.openspec.yaml` and `proposal.md` (`isPlanningComplete: false`), with zero `*-phase-*` directories created prematurely

#### Scenario: Tier 2 decomposes a wave into verbatim-prefixed phase handoffs
- **WHEN** Tier 2 investigates `epic-1-token-efficiency-wave-<W>-<wave-slug>`
- **THEN** it scaffolds atomic proposal-only phases named `epic-1-token-efficiency-wave-<W>-phase-<P>-<phase-slug>` carrying the full `epic-1-token-efficiency-wave-<W>` prefix verbatim and resolves every wave open question before execution via `apply-wave`
