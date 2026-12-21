# Proposal

## Why

Multi-subagent phase runs (`apply-wave` Steps 1 and 2) multiply token burn whenever the orchestrator copies large spec/design excerpts into dispatch prompts, subagents redundantly reload the entire phase and parent-wave corpus, or Step 2 verifiers emit full per-task and per-requirement audit tables and verbose command logs even on clean `VERDICT: PASS` runs. Wave 4 streamlines Step 1 dispatch handoffs, Step 2 PASS-vs-FAIL verifier response contracts, and retry-loop context hygiene while preserving fresh, independent higher-tier verification and upholding the Effectiveness-First Guardrail (zero missed gaps, zero extra retries caused by under-specified handoffs).

## What Changes

Investigate and decompose Wave 4 (`epic-1-token-efficiency-wave-4-handoff-and-verifier-slim`) to deliver:

- **Compact Step 1 dispatch contract:** Define crisp, path-referenced Step 1 implementer dispatch prompts (avoiding verbatim copying of specs/design already on disk, scoping parallel tracks cleanly, and clarifying concise implementer return reports including reported micro-decisions).
- **Asymmetric Step 2 verifier reporting contract (concise `PASS` vs. detailed `FAIL`):** Preserve full fresh independent execution of every verification command, strict `decisions.py validate --change <phase> --strict`, and completeness auditing, while allowing compact structured proof on clean `VERDICT: PASS` runs and reserving full diagnostic/gap detail for `VERDICT: FAIL` runs.
- **Retry-loop & escalation context hygiene:** Define concise gap-focused handoffs when Step 2 returns `VERDICT: FAIL` so fix subagents and re-verification runs do not accumulate bloated multi-attempt logs while still ensuring full-suite re-verification on the final state.
- **End-to-end benchmark & invariant audit:** Run Wave 1's benchmark harness, `scripts/validate_plugin.py --strict`, `scripts/package_codex.py --check`, and `test_decisions.py` to confirm full-epic token-efficiency gains with zero loss of execution efficiency or verification rigor.
- **Handoff Output:** Atomic proposal-only Tier 3 phase handoffs named `epic-1-token-efficiency-wave-4-phase-<P>-<phase-slug>`.

## Capabilities

### New Capabilities

<!-- None expected; changes refine existing autonomy and verification contracts. -->

### Modified Capabilities

- `wave-execution-autonomy`: Refine Step 1 dispatch handoff compactness, Step 2 passing-vs-failing verifier response contracts, and retry-loop context hygiene while keeping independent higher-tier verification and full-suite re-verification mandatory.

## Impact

- **Parent epic:** `openspec/changes/epic-1-token-efficiency/`
- **Depends on:** `epic-1-token-efficiency-wave-2-skill-prompt-compaction`, `epic-1-token-efficiency-wave-3-cli-and-validation-trim`
- **Consumed by:** Final epic verification and ongoing `openspec-flow` wave runs
- **Open Questions to Investigate:**
  1. What is the minimal `VERDICT: PASS` Step 2 verifier report format that remains independently auditable (proving every task, requirement, decision check, and command actually ran and passed) without repeating verbose tables or raw stdout?
  2. When Step 2 returns `VERDICT: FAIL`, what exact gap schema gives the Step 1 fix subagent maximum first-pass fix efficiency (avoiding a second retry) with minimal wasted prose?
  3. How much context should the orchestrator pass inline in Step 1 and Step 2 prompts versus by file path so subagents neither receive duplicated context nor waste turns hunting for files?
  4. In parallel Step 1 execution, what concise return schema lets implementers report completed tasks, verification exit codes, and micro-decisions back to the orchestrator cleanly?
