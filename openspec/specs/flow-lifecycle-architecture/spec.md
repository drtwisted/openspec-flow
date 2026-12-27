# flow-lifecycle-architecture Specification

## Purpose

Defines the cross-cutting 4-tier OpenSpec Flow lifecycle architecture spanning Tier 0 roadmap planning (`plan-roadmap`), Tier 1-2 epic/wave decomposition (`plan-waves`), universal autonomous change execution (`apply-flow`), layered `flow-config.yaml` governance, and User's Manual documentation capture across all supported harnesses.

## Requirements

### Requirement: Clean Rename and Generalization of apply-flow
The plugin SHALL cleanly rename `skills/apply-wave/` to `skills/apply-flow/` without retaining a deprecated `apply-wave` alias, relocate bundled execution CLIs under `skills/apply-flow/scripts/`, and support executing both wave phase changes (`<wave-prefix>-phase-<P>-*`) and standalone OpenSpec changes with conditional parent-wave tracking.

#### Scenario: Standalone OpenSpec change executes without a parent wave
- **WHEN** `apply-flow` executes a standalone OpenSpec change that has no parent wave directory
- **THEN** Step 0 inspects change status and runs the Explore-First Gate directly, Step 4 syncs specs, archives the change, and syncs decisions without requiring or updating a parent wave, and Step 5 omits wave-phase chaining

#### Scenario: Wave phase change preserves full parent-wave lifecycle
- **WHEN** `apply-flow` executes a change matching `<wave-prefix>-phase-<P>-<phase-slug>`
- **THEN** Step 0 resolves the parent wave and verifies prerequisite checkboxes, Step 4 ticks the phase and archives the parent wave on its final phase, and Step 5 offers next-phase chaining when an unblocked sibling phase exists

#### Scenario: Sibling skills and manifests reference apply-flow exclusively
- **WHEN** multi-harness sync, strict plugin validation, Codex packaging checks, and token benchmark verification run after Wave 1
- **THEN** all generated manifests, sibling skill CLI lookups (`plan-waves`, `configure-models`), documentation, and benchmark anchors reference `skills/apply-flow/` with zero broken `apply-wave` paths

### Requirement: Deterministic Tier 0 Roadmap Management with RE-Prefixed Epics
The `plan-roadmap` skill SHALL manage product roadmaps via a zero-dependency Python 3 CLI (`skills/plan-roadmap/scripts/roadmap.py`) backed by canonical `openspec/roadmap/roadmap.yaml` and auto-rendered `openspec/roadmap/ROADMAP.md`, using `M-*` IDs for milestones and `RE-*` IDs for roadmap epics distinct from OpenSpec `epic-<E>-<short-name>` changes.

#### Scenario: Milestones and RE-epics enforce deterministic state machines and Parking Lot transitions
- **WHEN** a user parks or unparks a milestone (`planned`, `active`, `done`, `parked`) or roadmap epic (`untouched`, `active`, `done`, `parked`) via `roadmap.py`
- **THEN** `roadmap.py` updates `openspec/roadmap/roadmap.yaml` atomically, records Parking Lot provenance (`reason`, `from_milestone`, `parked_at`), allows unparking milestones into `planned` or `active` states, and regenerates `openspec/roadmap/ROADMAP.md` deterministically

#### Scenario: Strict roadmap validation checks interlinks, dependencies, and rendered freshness
- **WHEN** `roadmap.py validate --strict` runs on a repository roadmap
- **THEN** it validates unique `M-*`/`RE-*` IDs, milestone-vs-epic status consistency, acyclic dependency references, live links between `active`/`done` `RE-*` entries and `openspec/changes/` or `openspec/changes/archive/`, and exact freshness of `openspec/roadmap/ROADMAP.md`

#### Scenario: plan-waves synchronizes promoted and completed roadmap epics
- **WHEN** `plan-waves` promotes an `RE-*` backlog entry into Tier 1 `epic-<E>-<short-name>` or archives that epic upon completion
- **THEN** the workflow updates the corresponding `RE-*` entry via `roadmap.py` to `active` with its `change: epic-<E>-<short-name>` link on creation and to `done` upon epic archival

### Requirement: Layered Flow Configuration Precedence and Git Discipline
Workflow configuration SHALL reside in layered `flow-config.yaml` files (`~/.config/openspec-flow/flow-config.yaml` global default and sparse `openspec/flow-config.yaml` project override) managed by a sibling zero-dependency `skills/apply-flow/scripts/flow_config.py` CLI using the same merge, validation, and Step 5 Commit Plan denylist rules as `model-policy.yaml`.

#### Scenario: Docs capture setting resolves with global, project, and session precedence
- **WHEN** `apply-flow` resolves `docs.capture` for a change
- **THEN** resolution follows `built-in default (ask) < global (~/.config/openspec-flow/flow-config.yaml) < sparse project (openspec/flow-config.yaml) < explicit session override`, working identically whether or not a project has an initialized roadmap

#### Scenario: Project flow-config and doc template require explicit Commit Plan approval
- **WHEN** a change creates or modifies `openspec/flow-config.yaml` or the configured project documentation template
- **THEN** `apply-flow` Step 5 treats those paths as Commit Plan denylist items requiring explicit user approval before committing

### Requirement: User's Manual Workflow Step, Template Adoption, and Combined Verification
`apply-flow` SHALL insert a User's Manual synchronization step (Step 2) between implementation (Step 1) and independent verification (Step 3) supporting `implicit`, `ask`, and `off` capture modes, per-topic configurable `manual_dir`, internal-only skip filtering, first-run greenfield/brownfield template adoption, and unified verification by the single independent Step 3 verifier.

#### Scenario: User-facing change updates per-topic manual and is verified by Step 3
- **WHEN** `docs.capture` is active (`implicit`, or confirmed under `ask`) and a change introduces or modifies user-facing behavior
- **THEN** Step 2 updates the affected per-topic pages under the configured `manual_dir` following the project template via a policy-routed doc-writer pass, and the combined Step 3 independent verifier audits both implementation/specs/decisions and User's Manual accuracy before issuing `VERDICT: PASS`

#### Scenario: Internal-only change skips manual updates with verifier sanity check
- **WHEN** a change is strictly internal (e.g., internal refactor, test-only, or benchmark maintenance with no user-facing behavior change)
- **THEN** Step 2 records a concise `internal-only` skip rationale without modifying `manual_dir`, and the Step 3 verifier confirms that no user-facing surface went undocumented

#### Scenario: First-run adoption captures existing project docs layout or scaffolds greenfield template
- **WHEN** `apply-flow` runs Step 2 in a repository with no persisted `openspec/flow-config.yaml` docs template
- **THEN** the workflow inspects for existing documentation (proposing an inferred layout and template in brownfield repos, or a default per-topic `docs/manual/` starter template in greenfield repos), confirms the layout with the user via native picker, and saves the agreed template and `openspec/flow-config.yaml` for subsequent runs

### Requirement: Three-Wave Epic Cascade Convention for Flow Restructure
`epic-4-flow-restructure` SHALL organize execution as three sequential/dependency-ordered Tier 2 waves (`epic-4-flow-restructure-wave-1-apply-flow`, `epic-4-flow-restructure-wave-2-plan-roadmap`, `epic-4-flow-restructure-wave-3-user-manual-docs`), each decomposed just-in-time into atomic `epic-4-flow-restructure-wave-<W>-phase-<P>-<phase-slug>` handoffs while keeping all bundled scripts pure Python 3 stdlib and preserving multi-harness plugin validation.

#### Scenario: Wave 1 establishes apply-flow before Waves 2 and 3 build on it
- **WHEN** Tier 2 planning proceeds across `epic-4-flow-restructure`
- **THEN** Wave 1 (`epic-4-flow-restructure-wave-1-apply-flow`) completes first so `skills/apply-flow/scripts/` and updated specs/benchmarks are settled before Wave 2 (`plan-roadmap`) and Wave 3 (`user-manual-docs`) integrate with them
