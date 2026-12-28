# subagent-role-instructions Specification

## Purpose

Defines the cross-cutting contract for optional layered additional instructions targeting canonical spawned subagent roles in `flow-config.yaml`, default end-user-experience-only User's Manual guardrails across Step 2, starter templates, and Step 3 verification, and the 2-wave cascade for `epic-5-subagent-instructions`.

## Requirements

## ADDED Requirements

### Requirement: Layered Canonical Subagent Role Instructions in Flow-Config
`flow-config.yaml` (`~/.config/openspec-flow/flow-config.yaml` global default and sparse `openspec/flow-config.yaml` project override) and `skills/apply-flow/scripts/flow_config.py` SHALL support optional additional instructions for canonical subagent roles (`all`, `implementer`, `doc_writer`, `verifier`) using Python 3 standard library modules only, rejecting unknown role keys during strict validation.

#### Scenario: Sparse project config adds role instructions without altering docs settings
- **WHEN** `openspec/flow-config.yaml` configures optional instructions for `verifier` while omitting `docs:` and other roles
- **THEN** `flow_config.py` validates strictly, preserves global/default `docs:` values, and resolves the `verifier` instructions alongside empty defaults for unconfigured roles

#### Scenario: Unknown subagent role key fails strict validation before mutation or dispatch
- **WHEN** a `flow-config.yaml` file or `flow_config.py` command targets an unrecognized role key such as `reviewer`
- **THEN** `flow_config.py` exits non-zero with a `file:line` or actionable diagnostic listing valid canonical roles (`all`, `implementer`, `doc_writer`, `verifier`)

### Requirement: Inline Text, Optional File References, and Additive Layer Composition
Role instruction entries SHALL support both inline text and optional file references, and effective instruction resolution for a spawned role SHALL compose layers additively in deterministic order: global `all`, project `all`, global `<role>`, then project `<role>`.

#### Scenario: Project role instructions append after global role and shared instructions
- **WHEN** global `flow-config.yaml` defines `all` and `implementer` instructions and project `openspec/flow-config.yaml` defines additional `implementer` instructions
- **THEN** resolving instructions for `implementer` preserves all global instructions and appends project instructions in deterministic layer order without wiping global guardrails

#### Scenario: Referenced instruction file resolves safely while path traversal is rejected
- **WHEN** a role instruction references a valid instruction file path vs. an unsafe traversal path (such as `../outside.md`)
- **THEN** `flow_config.py` accepts and exposes the valid file reference for dispatch while rejecting unsafe path traversal during strict validation

### Requirement: Apply-Flow Subagent Role Instruction Injection
`skills/apply-flow/SKILL.md` SHALL resolve effective role instructions via `flow_config.py` and pass applicable additional instructions to every spawned subagent role—Step 1 `implementer`, Step 2 `doc_writer`, Step 3 `verifier`, and Step 3 fix-retry `implementer`—without violating path-referenced context boundaries or weakening mandatory workflow safety gates.

#### Scenario: Spawned subagent receives resolved shared and role-specific instructions
- **WHEN** `apply-flow` dispatches a Step 1 implementer, Step 2 doc writer, or Step 3 verifier in a workspace with configured role instructions
- **THEN** the orchestrator passes the resolved `all` + role-specific additional instructions (inline entries and/or concrete file paths) to that subagent while keeping all mandatory verification, decision-tracking, and commit gates intact

#### Scenario: Unconfigured role instructions incur zero extra user prompts
- **WHEN** neither global nor project `flow-config.yaml` defines additional instructions for a spawned role
- **THEN** `apply-flow` dispatches the subagent normally without pausing for user input or injecting boilerplate

### Requirement: Default End-User-Only User's Manual Guardrails Across Writer, Template, and Verifier
By default, User's Manual generation and verification SHALL focus strictly on the end-user experience and SHALL NOT include internal implementation details (internal modules, function/class names, private helpers, code architecture, or internal file paths), enforced across Step 2 `doc_writer` dispatch, `flow_config.py detect-docs` starter templates, and Step 3 `verifier` `Manual:` audits unless explicitly overridden by project `template_path` or `doc_writer` instructions.

#### Scenario: Step 2 writer and starter template default to end-user experience only
- **WHEN** `flow_config.py detect-docs` generates a starter template or `apply-flow` Step 2 dispatches `doc_writer` under default settings
- **THEN** both the starter template and Step 2 writer instructions explicitly direct documenting end-user workflows, behavior, configuration, and troubleshooting while excluding internal implementation details

#### Scenario: Step 3 verifier flags leaked implementation details unless overridden
- **WHEN** Step 3 independent verification audits updated User's Manual pages that expose internal code architecture, private function names, or internal file paths without an explicit project `template_path` or `doc_writer` override
- **THEN** the verifier reports a structured `[GAP-k]` failure under `Manual:` and returns `VERDICT: FAIL` until the manual is rewritten for end users

### Requirement: Two-Wave Cascade Convention for Epic-5 Subagent Instructions
All child work under `epic-5-subagent-instructions` SHALL follow the 3-tier just-in-time OpenSpec cascade across two dependency-ordered Tier 2 waves (`epic-5-subagent-instructions-wave-1-flow-config-and-template` and `epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails`), each decomposed just-in-time into proposal-only Tier 3 phases carrying `<wave-prefix>-phase-<P>-<phase-slug>` verbatim.

#### Scenario: Tier 1 scaffolds two proposal-only wave handoffs
- **WHEN** Tier 1 completes planning for `epic-5-subagent-instructions`
- **THEN** Waves 1 and 2 exist under `openspec/changes/epic-5-subagent-instructions-wave-<W>-<wave-slug>/` containing only `.openspec.yaml` and `proposal.md` (`isPlanningComplete: false`), with zero `*-phase-*` directories created prematurely

#### Scenario: Wave 1 schema and template contracts settle before Wave 2 skill integration
- **WHEN** Tier 2 planning proceeds across `epic-5-subagent-instructions`
- **THEN** Wave 1 (`epic-5-subagent-instructions-wave-1-flow-config-and-template`) settles `flow-config.yaml` schema, `flow_config.py` CLI/tests, and starter-template guidance before Wave 2 integrates them into `apply-flow`, benchmarks, and multi-harness plugin manifests
