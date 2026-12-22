# Design: Epic 2 — Configurable Subagent Model Routing

## Context

`openspec-flow` packages two multi-harness skills (`plan-waves` and `apply-wave`) plus a zero-dependency Python 3 stdlib utility (`skills/apply-wave/scripts/decisions.py`) targeting Antigravity, Claude Code, OpenCode, and Codex. Historically, `apply-wave` assumed `invoke_subagent` accepted only four abstract tier enums (`inherit`, `flash_lite`, `flash`, `pro`), hardcoded a static `Neon High` / `Hydrogen High & Mid` split, required a Pre-Step 1 HARD STOP for any model override, and escalated only after two failed verification/fix loops.

With `agy 1.6.2+`, eligible personal Gemini sessions expose exact `Model (Effort)` entries (such as `Gemini Helium (Medium|High)`, `Gemini Hydrogen (Medium|High)`, `Gemini Neon (Medium|High|XHigh)`, `Gemini Carbon (Low|Medium|High)`, and `Orchestrator (*)`) directly in `invoke_subagent`'s `Model` enum alongside the four abstract tiers. This epic introduces a layered, user-editable YAML policy and a stdlib-only Python resolver CLI so `apply-wave` optimizes for **first-pass completion** across live picker models while degrading cleanly on Workspace/Enterprise accounts, partner main models, `/swarm`, and non-Antigravity harnesses.

## Goals / Non-Goals

**Goals:**
- Optimize end-to-end cost and turnaround by matching subagent model + thinking effort to objective task complexity up front, minimizing verify -> fix -> re-verify loops.
- Provide a human-editable, layered YAML policy (`~/.config/openspec-flow/model-policy.yaml` global default + optional `openspec/model-policy.yaml` project override) initialized via a one-time first-run interactive onboarding preview.
- Deliver deterministic live-enum resolution and automatic abstract-tier fallback via a zero-dependency Python 3 stdlib CLI (`skills/apply-wave/scripts/model_policy.py`) mirroring `decisions.py`.
- Enforce a strict Step 2 flagship verifier floor (`Neon High` / `inherit` / `pro` minimum) and immediate 1-fail step-up escalation on logic/spec/design gaps.
- Preserve single-file skill compaction, Effectiveness-First token-efficiency guardrails, and full multi-harness plugin validation.

**Non-Goals:**
- Introducing third-party Python dependencies (e.g., PyYAML) or non-standard keys inside `openspec/config.yaml`.
- Weakening Step 2 independent verification rigor on trivial phases.
- Auto-selecting `Orchestrator (Neon)` or `Orchestrator (Carbon)` for leaf subagent implementers/verifiers without explicit user request.
- Building automated billing/telemetry feedback loops or dynamic model ranking in this epic.

## Decisions

### D1. Signal-Grounded Capability Bands with Cost-Ceiling Autonomy
- **Choice:** Classify each Step 1 implementation track into `mechanical`, `routine`, `complex`, or `ceiling` using objective task signals. Auto-dispatch `mechanical`, `routine`, and `complex` (recording the choice via `decisions.py`); trigger a Pre-Step 1 HARD STOP for explicit user confirmation whenever a track crosses into `ceiling` (`Neon XHigh` / `Carbon`) or when parallel tracks overlap.
- **Rationale:** Paying slightly more up front for a `complex` track avoids expensive `Neon High` verification + fix + full re-verification loops, while the cost ceiling guards quota against runaway `XHigh`/`Carbon` invocations.
- **Alternatives Considered:**
  - *Confirm every upward bump above `flash`:* Adds human-turn friction to every non-trivial phase.
  - *Full unconstrained autonomy including `XHigh`/`Carbon`:* Unacceptable quota-burn risk on marginal tasks.

### D2. Strict Step 2 Verifier Floor and Smart Retry Step-Up
- **Choice:** Anchor Step 2 independent verification at a strict flagship floor (`Gemini Neon (High)` -> fallback `inherit`/`pro` minimum; `XHigh`/`Carbon` requires confirmation). On Step 2 `VERDICT: FAIL`, step up one band immediately after 1 failed attempt for logic, spec, or design `[GAP-k]` items, reserving 2 attempts on the same band strictly for trivial mechanical misses.
- **Rationale:** Preserves the Effectiveness-First verification safety net while stopping futile repeated low-tier fix attempts on subtle bugs.
- **Alternatives Considered:**
  - *Scale Step 2 down on trivial phases:* Risks under-powered verification on misclassified phases.
  - *Keep flat 2-fail escalation for all gaps:* Wastes an extra fix + full-suite verification cycle on clear logic gaps.

### D3. Layered YAML Configuration Scope (`~/.config/openspec-flow/model-policy.yaml` + `openspec/model-policy.yaml`)
- **Choice:** Store user-global defaults at `~/.config/openspec-flow/model-policy.yaml` and support an optional project-level override at `openspec/model-policy.yaml`.
- **Rationale:** Keeps personal `/model` preferences portable across repositories without dirtying git history, while allowing security-critical or budget-constrained repos to commit explicit overrides inside `openspec/` without touching schema-checked `openspec/config.yaml`.
- **Alternatives Considered:**
  - *Project-scoped only:* Forces repetitive setup per repo and mixes personal `/model` availability into shared git repos.
  - *User-global only:* Prevents teams/repos from enforcing shared risk ceilings or policy overrides.
  - *Embedding inside `openspec/config.yaml`:* Risks breaking strict OpenSpec config validation with custom keys.

### D4. One-Time First-Run Interactive Onboarding
- **Choice:** When `apply-wave` runs and neither global nor project policy YAML exists, inspect live available models/tiers, render a clear preview of the routing table, cost ceiling, and editable file path, and confirm via native picker (plain-text fallback; built-in `Other` for adjustments) before writing the YAML. Subsequent runs read the YAML silently.
- **Rationale:** Immediately teaches the user how implementation routing will behave going forward and where to edit it anytime, without nagging on later phases.
- **Alternatives Considered:**
  - *Auto-write silently with a notice:* Misses the chance for the user to adjust defaults before first dispatch.

### D5. Bundled Stdlib-Only Python CLI (`skills/apply-wave/scripts/model_policy.py`)
- **Choice:** Ship a zero-dependency Python 3 stdlib CLI (`init`, `show`, `resolve`, `validate`) alongside `decisions.py`, using a strict stdlib YAML subset parser.
- **Rationale:** Keeps `skills/apply-wave/SKILL.md` concise (protecting Surface 1 token budgets), enables deterministic unit-tested live-enum resolution and layered merge semantics, and catches malformed user YAML edits early.
- **Alternatives Considered:**
  - *Prompt-only YAML parsing in `SKILL.md`:* Bloats skill prompt, lacks strict validation, and risks non-deterministic agent interpretation.

### D6. Balanced Approach 1 Default Preference Chain
- **Choice:** Seed default YAML with:
  - `mechanical`: `["Gemini Helium (Medium)", "Gemini Hydrogen (Medium)"]` -> fallback `flash_lite`
  - `routine`: `["Gemini Helium (High)", "Gemini Hydrogen (High)"]` -> fallback `flash`
  - `complex`: `["Gemini Neon (Medium)", "Gemini Neon (High)"]` (using `Neon (High)` for highest-risk/coupled tracks) -> fallback `pro` / `inherit`
  - `verifier` (Step 2 floor): `["Gemini Neon (High)"]` -> fallback `inherit` / `pro`
  - `ceiling` (confirm required): `["Gemini Neon (XHigh)", "Gemini Carbon (High)", "Gemini Carbon (Medium)"]` -> fallback `pro`
  - Explicit leaf exclusion: never auto-select `Orchestrator (*)` for leaf subagents unless requested.
- **Rationale:** Aligns with current Gemini model speed/reasoning/pricing tiers (`Helium` -> `Hydrogen` -> `Neon` -> `Carbon`) while degrading gracefully when `Helium` or exact picker entries are absent.
- **Alternatives Considered:**
  - *Prefer `Hydrogen` ahead of `Helium`:* Leaves faster `Helium` throughput unused when enabled.
  - *Cap Step 1 at `Neon (Medium)`:* Forces extra human confirmation stops on coupled multi-file refactors.

### D7. Two-Wave Dependency-Ordered Decomposition
- **Choice:** Decompose `epic-2-model-routing` into 2 sequential waves:
  1. `epic-2-model-routing-wave-1-policy-config-and-resolver`: YAML schema, layered merge rules, `model_policy.py` CLI (`init`, `show`, `resolve`, `validate`), and unit tests.
  2. `epic-2-model-routing-wave-2-skill-integration-and-onboarding`: `apply-wave` / `plan-waves` skill integration, onboarding gate, Step 4 footprint handling, `wave-execution-autonomy` & `token-footprint-benchmarking` spec deltas, and benchmark anchor/baseline refresh.
- **Rationale:** Wave 2 depends on a verified, tested CLI contract and schema from Wave 1; splitting into two focused waves avoids premature speculation about `SKILL.md` phrasing before CLI flags and outputs are finalized.

## Wave Decomposition

```text
epic-2-model-routing
  |-- Wave 1: epic-2-model-routing-wave-1-policy-config-and-resolver
  |     Scope: YAML schema, layered resolution, model_policy.py CLI, unit tests
  |     Output phases: epic-2-model-routing-wave-1-phase-<P>-<slug>
  |
  v (Depends on Wave 1)
  |-- Wave 2: epic-2-model-routing-wave-2-skill-integration-and-onboarding
        Scope: apply-wave & plan-waves skill updates, first-run onboarding gate,
               wave-execution-autonomy & benchmark spec/test updates, plugin sync
        Output phases: epic-2-model-routing-wave-2-phase-<P>-<slug>
```

## Risks / Trade-offs

- **Stdlib YAML subset ergonomics:** Users editing `model-policy.yaml` by hand might use advanced YAML features (anchors, flow maps, multi-line scalars). **Mitigation:** Wave 1 designs an intentionally clean, well-commented YAML template and clear line-numbered validation diagnostics in `model_policy.py validate --strict`.
- **Skill prompt token growth:** Adding onboarding + band classification + CLI usage could inflate `skills/apply-wave/SKILL.md` Surface 1 tokens. **Mitigation:** Offload schema/default tables and resolution logic to `model_policy.py` and verify budgets with `tests/token_benchmark.py --check` in Wave 2.
- **Live-enum schema drift across harnesses:** Harnesses differ in how they expose model options (`invoke_subagent` enum vs `/swarm` vs Claude Code/OpenCode/Codex). **Mitigation:** Keep `resolve` accepting explicit `--available` lists or empty/absent lists that cleanly return abstract tier fallbacks (`flash_lite`/`flash`/`pro`/`inherit`).
- **Pre-existing `HANDOFF.md` in repo root:** Must remain untouched and excluded from all OpenSpec commits.

## Deferred Open Questions

- **Assigned to Wave 1 (`epic-2-model-routing-wave-1-policy-config-and-resolver`):**
  1. Exact YAML schema structure (e.g., `version`, `bands`, `complex_high_signals` vs sub-bands `complex` / `complex_high`, `verifier`, `ceiling`, `exclude_patterns`, `retry_escalation`) and strict parser rules.
  2. Exact merge semantics when `openspec/model-policy.yaml` partially overrides `~/.config/openspec-flow/model-policy.yaml` (band-level merge vs field-level merge, plus `--global` / `--project` flags on `init` and `show`).
  3. Exact CLI subcommand flags and compact/JSON output formats for `model_policy.py` (`init`, `show`, `resolve`, `validate --strict`) and environment-variable overrides (e.g., `XDG_CONFIG_HOME` / `OPENSPEC_FLOW_CONFIG`) for isolated testing.
- **Assigned to Wave 2 (`epic-2-model-routing-wave-2-skill-integration-and-onboarding`):**
  1. Exact first-run onboarding picker choices (saving global vs project vs one-off defaults without saving) and Step 4 Simple Footprint treatment if the user chooses to write `openspec/model-policy.yaml`.
  2. Exact `skills/apply-wave/SKILL.md` signal-classification rubric, `invoke_subagent` explicit-model authorization wording, and `skills/plan-waves/SKILL.md` Tier 3 diagram updates.
  3. Exact updates to `tests/token_benchmark.py` structural anchors, `tests/test_token_benchmark.py` strip tests, and `docs/benchmarks/token-baseline.json`.
