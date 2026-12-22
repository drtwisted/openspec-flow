# subagent-model-routing Specification

## Purpose

Defines the cross-cutting contract for layered custom YAML subagent model/effort policy, signal-grounded complexity bands with cost-ceiling autonomy, first-run onboarding, deterministic live-enum resolution with abstract-tier fallback, strict Step 2 verifier floor, smart retry escalation, and the `epic-2-model-routing` 3-tier cascade convention.

## Requirements

### Requirement: Signal-Grounded Capability Bands with Cost-Ceiling Autonomy
Subagent model and effort selection SHALL map each implementation track to a signal-grounded capability band (`mechanical`, `routine`, `complex`, or `ceiling`) to optimize first-pass completion. The orchestrator SHALL auto-dispatch tracks within `mechanical`, `routine`, and `complex` while recording the selection via `decisions.py`, and SHALL stop for explicit user confirmation before dispatching any track that crosses into `ceiling`.

#### Scenario: Complex implementation track auto-dispatches to higher-tier reasoning model
- **WHEN** a Step 1 track exhibits multi-file coupling, subtle state/concurrency invariants, or complex edge cases within settled contracts and no overlapping parallel files
- **THEN** the orchestrator classifies the track as `complex`, resolves its configured reasoning model and effort (such as `Gemini Neon (Medium)` or `Gemini Neon (High)`), records an `unattended` dispatch decision, and dispatches without pausing

#### Scenario: Ceiling-tier model jump pauses for explicit user confirmation
- **WHEN** a track or high-risk audit requests a `ceiling`-band model or effort (such as `Gemini Neon (XHigh)` or `Gemini Carbon`) not previously requested by the user
- **THEN** the orchestrator MUST stop, present the Execution Plan with rationale in the message body, and wait for explicit user confirmation via the native picker (or plain-text fallback), recording the outcome as an `attended` decision

### Requirement: Layered Custom Model-Policy YAML Configuration
Model-routing bands, ordered exact-model preference chains, fallback tiers, verifier floor, and cost ceiling SHALL be governed by a layered, human-editable YAML configuration consisting of a user-global default (`~/.config/openspec-flow/model-policy.yaml`) and an optional project override (`openspec/model-policy.yaml`).

#### Scenario: Project override takes precedence over user-global defaults
- **WHEN** both `~/.config/openspec-flow/model-policy.yaml` and `openspec/model-policy.yaml` exist in the workspace
- **THEN** project-level overrides layer over the user-global defaults deterministically while preserving unspecified global defaults and remaining editable at any time

#### Scenario: Global default applies without dirtying target repositories
- **WHEN** `~/.config/openspec-flow/model-policy.yaml` exists and no `openspec/model-policy.yaml` exists in the repository
- **THEN** the workflow resolves all bands from the user-global YAML without creating untracked files inside the repository

### Requirement: First-Run Interactive Policy Onboarding
On the first implementation launch where neither a global nor a project model-policy YAML exists, the workflow SHALL inspect the live available models/tiers, present a clear preview of the resulting routing table, cost ceiling, and editable file path, and confirm via the native picker (or plain-text fallback) before writing the YAML config. Subsequent launches SHALL read the config silently without re-prompting.

#### Scenario: First launch previews routing flow and saves editable YAML upon confirmation
- **WHEN** `apply-wave` starts and no active model-policy YAML exists
- **THEN** the workflow renders the resolved routing flow and target config path in the message body, confirms via the native picker (allowing inline adjustments via `Other`), writes the YAML config, records an `attended` decision, and proceeds into normal execution

#### Scenario: Subsequent launch reads existing policy silently
- **WHEN** `apply-wave` starts and an active valid model-policy YAML already exists
- **THEN** the workflow loads and resolves the policy without pausing for onboarding

### Requirement: Deterministic Live-Enum Resolution with Abstract-Tier Fallback
Given a target band and the live subagent model enum exposed by the active harness (or `/swarm` model catalog), resolution SHALL pick the first enabled exact `Model (Effort)` entry from the band's ordered preference chain, exclude `Orchestrator (*)` variants for leaf subagents unless explicitly requested, and automatically fall back to the band's abstract tier (`flash_lite`, `flash`, `pro`, `inherit`, or harness equivalent) when exact entries are unavailable.

#### Scenario: Live enum exposes exact Gemini models with graceful model degradation
- **WHEN** the live `invoke_subagent` `Model` enum exposes exact Gemini picker entries and a band prefers `Gemini Helium (High)` then `Gemini Hydrogen (High)`
- **THEN** resolution returns `Gemini Helium (High)` when enabled, or `Gemini Hydrogen (High)` when `Helium` is unavailable, and never selects `Orchestrator (*)` for leaf subagents unless user-requested

#### Scenario: Non-eligible account or alternate harness degrades cleanly to abstract tiers
- **WHEN** the harness does not expose exact Gemini model+effort entries (such as Workspace/Enterprise accounts, partner main models, Claude Code, OpenCode, or Codex)
- **THEN** resolution automatically returns the band's configured abstract fallback tier (`flash_lite`, `flash`, `pro`, or `inherit`) without failing or halting the workflow

### Requirement: Strict Step 2 Verifier Floor and Smart Retry Step-Up
Independent Step 2 verification SHALL enforce a strict flagship floor (`Gemini Neon (High)` or fallback `inherit`/`pro` minimum) and SHALL NOT scale down on trivial phases; ceiling upgrades (`XHigh`/`Carbon`) require confirmation. On Step 2 `VERDICT: FAIL`, fix retries SHALL step up one band immediately after the first failed attempt for logic, spec, or design gaps while retaining up to two attempts on the same band only for simple mechanical misses.

#### Scenario: Step 2 verification preserves flagship floor across all phase sizes
- **WHEN** Step 2 dispatches a fresh independent verifier for any phase (including mechanical or documentation phases)
- **THEN** the verifier resolves at or above the configured flagship floor (`Gemini Neon (High)` / `inherit` / `pro`)

#### Scenario: Logic or contract verification gap steps up immediately on retry
- **WHEN** Step 2 returns `VERDICT: FAIL` with a logic, spec, or architectural `[GAP-k]` on a lower-band implementer
- **THEN** the next fix attempt steps up one capability band immediately (stopping for confirmation if that step crosses into `ceiling`) instead of repeating the same lower band twice

### Requirement: Zero-Dependency Stdlib Policy CLI and Multi-Harness Portability
All bundled policy parsing, seeding, resolution, and strict validation tooling (`skills/apply-wave/scripts/model_policy.py`) SHALL use Python 3 standard library modules only, remain portable across Antigravity, Claude Code, OpenCode, and Codex, and pass repository plugin validation and token-efficiency invariants.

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
- **THEN** it scaffolds atomic proposal-only phases named `epic-2-model-routing-wave-<W>-phase-<P>-<phase-slug>` carrying the full `epic-2-model-routing-wave-<W>` prefix verbatim and resolves every wave open question before execution via `apply-wave`
