# Design

## Context

See `proposal.md` for motivation, quantitative baseline footprint (`skills/apply-wave/SKILL.md` at 304 lines / 31.6 KB; `skills/plan-waves/SKILL.md` at 333 lines / 31.2 KB; `decisions.py` at 1,661 lines / 61.5 KB), and scope partitioning.

`openspec-flow` is distributed as a portable multi-harness plugin (`agent-plugin.json`) targeting Claude Code, OpenCode (V1/V2), Codex, and Antigravity. All bundled scripts (`decisions.py`, plugin sync/validation/packaging tools) run on Python 3 stdlib only, and all changes must continue passing `scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, `scripts/package_codex.py --check`, and `skills/apply-wave/scripts/test_decisions.py`.

Existing durable specs (`openspec/specs/wave-execution-autonomy/spec.md`, `openspec/specs/openspec-decision-tracking/spec.md`, `openspec/specs/wave-naming-convention/spec.md`) codify strict safety gates and auditability invariants that cannot be weakened.

## Goals / Non-Goals

**Goals:**
- Establish reproducible, repo-local token-footprint measurement and regression benchmarks before altering skill prompts, CLI outputs, or subagent contracts.
- Eliminate wasteful token burn across four concrete surfaces: (1) duplicated skill prompt prose and remaining cross-turn gate echoes, (2) redundant CLI/validation loops and verbose decision digests, (3) bloated Step 1/Step 2 subagent handoff and passing-verifier payloads, and (4) unmeasured footprint drift over time.
- Uphold the **Effectiveness-First Guardrail** across every wave: never sacrifice workflow effectiveness, execution efficiency, agent comprehension, gate safety, or first-pass accuracy for the mere sake of reducing raw token counts.

**Non-Goals:**
- Building a live LLM billing proxy, external telemetry service, or third-party tokenizer dependency.
- Modifying OpenSpec CLI internals (`openspec` binary itself) or adding harness-specific API flags outside portable Agent Skills files.
- Weakening Explore-First Gates, independent higher-tier Step 2 verification, strict decision validation, or Step 4 non-simple Commit Plan approvals.

## Architecture & System Boundaries

```text
+-------------------------------------------------------------------------+
|                    OPENSPEC-FLOW TOKEN EFFICIENCY MAP                   |
+-------------------------------------------------------------------------+
|                                                                         |
|  [Wave 1: Baseline & Benchmarks]                                        |
|    - Static audit of SKILL.md, CLI churn, subagent payloads, gates      |
|    - Stdlib benchmark / budget check script + baseline metrics JSON     |
|          |                                      |                       |
|          v                                      v                       |
|  [Wave 2: Skill Prompt Compaction]      [Wave 3: CLI & Validation Trim] |
|    - Deduplicate apply-wave &             - Prune redundant unchanged-  |
|      plan-waves SKILL.md                    state validate/read loops   |
|    - Evaluate references/*.md split       - Add compact/budgeted output |
|    - Audit remaining gate echoes            modes in decisions.py       |
|          |                                      |                       |
|          +------------------+-------------------+                       |
|                             v                                           |
|             [Wave 4: Handoff & Verifier Slim]                           |
|               - Compact Step 1 dispatch prompts & file-passing          |
|               - Concise Step 2 PASS vs detailed FAIL audit contract     |
|               - Retry-loop context hygiene (zero loss of audit rigor)   |
|                                                                         |
+-------------------------------------------------------------------------+
  Invariant Envelope across ALL Waves:
  * Effectiveness-First: NEVER sacrifice efficiency/quality for raw tokens
  * Multi-harness portability: Claude Code | OpenCode | Codex | Antigravity
  * Zero external Python deps (stdlib only) + strict plugin/unittest checks
```

## Decisions

1. **4-Wave Dependency-Ordered Decomposition (`D-001`)**
   - *Choice:* Execute as `epic-1-token-efficiency` with 4 waves: `wave-1-baseline-and-benchmarks` -> (`wave-2-skill-prompt-compaction` || `wave-3-cli-and-validation-trim`) -> `wave-4-handoff-and-verifier-slim`.
   - *Rationale:* Wave 1 produces objective measurements and a repeatable benchmark script first so Waves 2–4 optimize high-leverage sources based on data rather than guesses, and verify no regressions. Waves 2 and 3 can be investigated and executed independently once Wave 1's baseline is settled; Wave 4 integrates final subagent/verifier contracts cleanly on top of compacted skills and CLI outputs.
   - *Alternatives Considered:* A 3-wave split folding the benchmark harness into Wave 2/3 (rejected because it conflates measurement infrastructure with prompt/CLI edits and delays baseline visibility).

2. **Effectiveness-First Guardrail (`D-005`)**
   - *Choice:* Treat workflow effectiveness and end-to-end execution efficiency as strict upper-priority invariants over raw token minimization across all waves.
   - *Rationale:* Token cuts that trigger ambiguity, extra clarifying turns, failed Step 2 verifications, or weaker compliance actually *increase* total token burn and degrade user outcomes. Every wave design must explicitly evaluate comprehension, round-trip count, and gate fidelity alongside byte/token reduction.
   - *Alternatives Considered:* Setting aggressive raw byte/line reduction targets regardless of clarity or retry risk (explicitly rejected per user directive).

3. **Defer Progressive Disclosure (`references/*.md`) Split to Wave 2 (`D-002`)**
   - *Choice:* Keep on-demand `skills/<name>/references/*.md` progressive disclosure as an allowed option for Wave 2 rather than mandating or banning it upfront.
   - *Rationale:* Wave 1 will first quantify how much bloat comes from pure intra-file and cross-file prose duplication versus legitimately cold-path material (e.g., Commit Plan templates, fallback procedures). Wave 2 can then decide with hard data whether single-file compaction suffices or if splitting cold references yields net efficiency gains without hurting tool-call overhead (reading extra reference files costs turns/tool calls).
   - *Alternatives Considered:* Mandating `references/` split upfront (risks adding extra file-read round-trips that hurt execution efficiency); banning `references/` upfront (prematurely closes off a standard Agent Skills optimization).

4. **Repo-Local Reproducible Benchmarks with Optional Transcript Ingestion (`D-003`)**
   - *Choice:* Ground Wave 1's audit and benchmark suite in deterministic repo-local static analysis (skill sizes, section breakdowns, command invocation counts per lifecycle) and synthetic/local `decisions.py` output benchmarks, while supporting optional user-provided transcript paths.
   - *Rationale:* Ensures every contributor and CI run can reproduce baseline numbers and detect footprint regressions without relying on private local transcripts.
   - *Alternatives Considered:* Requiring an external session transcript corpus as a hard prerequisite (fragile and non-reproducible across environments).

5. **Supersede Untracked `investigate-workflow-token-burn` Without Touching It (`D-004`)**
   - *Choice:* Document `epic-1-token-efficiency` as superseding `openspec/changes/investigate-workflow-token-burn/` while keeping that pre-existing untracked directory completely untouched and excluded from Tier 1 commits.
   - *Rationale:* Respects dirty-tree isolation in `plan-waves` and avoids unexpectedly mutating or committing pre-existing untracked files.
   - *Alternatives Considered:* Deleting or staging `investigate-workflow-token-burn/` during Tier 1 (violates dirty-tree isolation).

6. **Cross-Cutting `workflow-token-efficiency` Epic Capability Boundary (`D-006`)**
   - *Choice:* Capture Tier 1 epic invariants and cascade contracts in a new `workflow-token-efficiency` spec capability, leaving `wave-execution-autonomy` and `openspec-decision-tracking` unmodified until Waves 2–4 finalize concrete behavioral deltas.
   - *Rationale:* Prevents speculative edits to active runtime specs before Wave 1's audit confirms exact requirement changes.
   - *Alternatives Considered:* Editing existing runtime specs during Tier 1 (premature before measurement).

## Wave Decomposition

| Wave | Change Directory | Depends On | Primary Output |
|------|------------------|------------|----------------|
| **Wave 1** | `epic-1-token-efficiency-wave-1-baseline-and-benchmarks` | None | Quantitative audit of all 4 token-burn surfaces + stdlib benchmark/regression harness + baseline metrics report |
| **Wave 2** | `epic-1-token-efficiency-wave-2-skill-prompt-compaction` | Wave 1 | Compacted, deduplicated `apply-wave` & `plan-waves` skills (with `references/` decision settled) + clean interactive gate audit |
| **Wave 3** | `epic-1-token-efficiency-wave-3-cli-and-validation-trim` | Wave 1 | Deduplicated unchanged-state validation rules + compact/budgeted `decisions.py` output modes + unit tests |
| **Wave 4** | `epic-1-token-efficiency-wave-4-handoff-and-verifier-slim` | Wave 2, Wave 3 | Streamlined Step 1 dispatch & Step 2 PASS/FAIL verifier contracts + retry-loop context hygiene |

## Risks / Trade-offs

- **Over-compression causing agent drift or extra retries** -> Mitigated by the Effectiveness-First Guardrail (`D-005`): every prompt/contract slimming wave must preserve explicit trigger criteria, hard-stop lists, and concrete command contracts, and verify compliance rather than chasing raw byte minimization.
- **Progressive disclosure (`references/*.md`) adding extra file-read round-trips** -> Mitigated by deferring the split decision to Wave 2 (`D-002`) and only extracting genuinely cold-path material (e.g., rare failure/fallback or template blocks) if net round-trip + token efficiency improves.
- **Pruning validations creating blind spots in decision or spec integrity** -> Mitigated in Wave 3 by only eliminating validations that are provably redundant when zero decision/spec files mutated since the prior strict pass, while keeping Step 2 independent verification and post-mutation strict checks mandatory.
- **Multi-harness drift across Claude Code, OpenCode, Codex, and Antigravity** -> Mitigated by running `sync_plugin.py`, `validate_plugin.py --strict`, and `package_codex.py --check` in every wave that modifies `skills/`.

## Open Questions (Deferred to Specific Waves)

- **Deferred to Wave 1:** Which token estimator (e.g., deterministic char/word heuristic vs. calibrated BPE-approximation) and which specific structural metrics best predict real-world run cost without external dependencies? What regression thresholds should trigger benchmark warnings vs. failures?
- **Deferred to Wave 2:** After removing pure intra-file and cross-skill duplication, does moving cold-path material to `skills/<name>/references/*.md` yield a net win across all 4 harnesses without increasing tool-call round-trips? Which remaining interactive gates (Step 0, Pre-Step 1, `plan-waves` Tier 1/2) still exhibit redundant cross-turn output?
- **Deferred to Wave 3:** Which of the up-to-5 `decisions.py validate --strict` and repeated `openspec validate` invocations per phase are true safety invariants vs. redundant unchanged-state re-checks? What CLI flags and threshold defaults should govern compact `decisions.py summary` / `list` output?
- **Deferred to Wave 4:** What is the minimal Step 2 `VERDICT: PASS` response schema that remains 100% auditable and verifiable while trimming boilerplate, versus full diagnostics on `VERDICT: FAIL`? How should Step 1 dispatch prompts pass context paths without redundant copy-pasting or forcing duplicate reads?
