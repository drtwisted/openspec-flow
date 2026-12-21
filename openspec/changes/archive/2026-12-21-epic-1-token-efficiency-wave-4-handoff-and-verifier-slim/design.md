# Design

## Context

See `proposal.md` for Wave 4 motivation, `docs/benchmarks/token-audit.md` and `docs/benchmarks/token-baseline.json` for Surface 3 baseline metrics (`contract_total_est_tokens: 1,913` = Step 1 `1,122` + Step 2 `791`; simulated `PASS: 255 est_tokens` vs. `FAIL: 333 est_tokens`, ratio `76.6%`), and Wave 2/Wave 3 `design.md` for upstream `SKILL.md` compaction and validation trims.

Key Wave 4 investigation findings:
- Plain `Key:` lines enumerating explicit task IDs cut realistic 5-task and 10-task `VERDICT: PASS` reports by **~72%** (`615 -> 171` and `781 -> 219 est_tokens`) and cut the simulated PASS fixture by **-45.5%** (`255 -> 139 est_tokens`) with ~10x lower per-task token slope than Markdown tables while preserving 100% independent auditability.
- Dropping redundant PASS-row Markdown tables on `VERDICT: FAIL` and using structured `[GAP-k]` pipe items cuts simulated FAIL slightly (`333 -> 322 est_tokens`, `-3.3%`) while boosting first-pass fix signal and lowering the `PASS/FAIL` asymmetry ratio from `76.6%` to **`43.2%`**.
- Passing concrete artifact paths instead of pasting `proposal.md + design.md + spec.md` inline saves **-95.2%** (`5,916 -> 286 est_tokens`) per dispatched subagent with zero search turns.
- Benchmark coupling verified in `tests/token_benchmark.py`:
  - `analyze_surface_4_gates` slices `Pre-Step 1` up to `^\s*2\.\s+\*\*Dispatch\b` -> Step 1 item `2.` MUST keep starting with `2. **Dispatch`, and Wave 2's Pre-Step 1 no-reprint rule MUST remain inside item `1.`.
  - `_tracked_surface_totals` gates `surface_3_subagents.contract_total_est_tokens` at `+2%` warn / `+5%` fail -> tightening Step 1 (`~967`) + Step 2 (`~810`) keeps `contract_total_est_tokens` at `~1,777 est_tokens` (**-7.1%** vs. Wave 1).
  - `tests/test_token_benchmark.py:L98` checks the exact anchor count string, and `L161-171` currently only checks `> 0` without enforcing PASS-vs-FAIL asymmetry.

## Goals / Non-Goals

**Goals:**
- Standardize the inline vs. concrete-path context boundary for Step 1 and Step 2 prompts in `skills/apply-wave/SKILL.md`.
- Standardize the concise 5-field Step 1 implementer return schema (`130` single / `159` parallel `est_tokens`) preserving parallel micro-decision tuple hygiene.
- Replace verbose Step 2 prose tables with the asymmetric `VERDICT: PASS` (compact auditable proof) vs. `VERDICT: FAIL` (`[GAP-k]` structured gap list + lean retry handoff) contract while keeping fresh independent full-suite verification mandatory.
- Upgrade `tests/token_benchmark.py` simulated PASS/FAIL payloads (+ `pass_to_fail_ratio`) and Wave 4 invariants, add asymmetry & negative mutation tests in `tests/test_token_benchmark.py`, and finalize the epic's `docs/benchmarks/token-baseline.json` + full-epic (Wave 1 -> Wave 4) before/after audit in `docs/benchmarks/token-audit.md`.

**Non-Goals:**
- Weakening independent higher-tier Step 2 verification, skipping fresh command execution, or switching re-verification to delta-only checks.
- Modifying `skills/plan-waves/SKILL.md` (its Tier 3 diagram does not enumerate Step 1/Step 2 response schemas) or `skills/apply-wave/scripts/decisions.py`.

## Decisions

1. **Minimal Independently Auditable Plain-Key `VERDICT: PASS` Schema (`D-001`)**
   - *Choice:* Require plain `Key:` lines (`Tasks: <N>/<N> PASS (<explicit comma-separated IDs>)`, `Specs: <M>/<M> requirements PASS`, `Workspace: git status/diff clean (planned scope only)`, `Decisions: \`decisions.py validate --change <phase> --strict\` -> exit 0 (<K>/<K> valid; <completeness>)`, `Checks:` bullet list of `<cmd> -> exit 0`, `Gaps: None`, `VERDICT: PASS`) with no multi-column Markdown prose tables and no raw stdout.
   - *Rationale:* Saves ~72% on realistic 5–10 task PASS reports (~45.5% on the simulated fixture) while proving every task ID, requirement count, workspace check, strict decision validation, and freshly executed verification command.
   - *Alternatives Considered:* Summarizing tasks as ranges (`1.1–2.2`) without explicit IDs (risks skipping an unchecked task silently); retaining full per-task Markdown tables on PASS (wastes ~440–560 est_tokens per passing run).

2. **Structured `[GAP-k]` `VERDICT: FAIL` Schema & Lean Retry-Loop Hygiene (`D-002`)**
   - *Choice:* On `VERDICT: FAIL`, omit PASS-row Markdown tables, report `Tasks:`/`Specs:` PASS vs. FAIL counts/IDs, `Decisions:`, failing/passing `Checks:`, and structured `[GAP-k] <task/req> | <file:line> | <expected vs observed> | <minimal fix hint> | <verify cmd>` lines ending in `VERDICT: FAIL`. On retry, pass only attempt number (`attempt 1 of 2`, escalating to higher tier after 2 failures on the same gap), current `[GAP-k]` bullets, affected file paths, and artifact paths (zero accumulated prior attempt logs), while keeping fresh independent **full-suite** re-verification mandatory on the final working tree.
   - *Rationale:* Maximizes first-pass fix efficiency under `D-005` while keeping FAIL payloads lean (`322 est_tokens`, `PASS/FAIL = 43.2%`) and preventing context snowballing across retries.
   - *Alternatives Considered:* Delta-only re-verification after fixes (explicitly rejected: can miss regressions introduced by fixes); pasting full prior attempt logs into retry prompts (bloats context without improving fix accuracy).

3. **Inline vs. Concrete-Path Context Boundary (`D-003`)**
   - *Choice:* Pass `<phase>`, assigned task IDs, exact disjoint file-scope paths, active `openspec` CLI fallback notice (if triggered), current `[GAP-k]` items (retries), and non-disk user directives inline; pass `openspec/changes/<phase>/{proposal.md,design.md,tasks.md,specs/}` (plus `decisions/` for Step 2) and parent-wave `design.md` / `tasks.md` strictly by concrete path without copy-pasting prose. Keep Step 1 item `2.` starting with `2. **Dispatch` and keep combined Step 1 + Step 2 `contract_total_est_tokens <= +2%` of baseline.
   - *Rationale:* Eliminates ~95% dispatch prompt duplication (`5,916 -> 286 est_tokens`) with zero file-hunting turns while preserving Wave 2/Wave 3 edits and `token_benchmark.py` surface extraction.
   - *Alternatives Considered:* Copying spec/design summaries inline into dispatch prompts (doubles context cost across parallel implementers and risks stale summaries).

4. **Concise 5-Field Step 1 Implementer Return Schema (`D-004`)**
   - *Choice:* Require every Step 1 implementer (single or parallel) to return: `Tasks`, `Files`, `Checks` (`<cmd> -> exit 0`), `Decisions` (recorded `D-NNN` IDs in single mode, or bulleted `- <title> | <choice> | <why>` tuples in parallel mode for sequential orchestrator recording via `$DECISIONS_CLI add ... --validate`), and `Blockers`.
   - *Rationale:* Bounds implementer returns to ~130–159 est_tokens while eliminating parallel `D-NNN` race conditions and redundant narrative prose.
   - *Alternatives Considered:* Freeform implementer summaries (inconsistent decision handoffs and verbose passing logs).

5. **Atomic Phase Decomposition (`D-005`)**
   - *Choice:* Derive `<wave-prefix>` verbatim as `epic-1-token-efficiency-wave-4` and split Wave 4 into two cohesive Tier 3 phases:
     1. `epic-1-token-efficiency-wave-4-phase-1-handoff-and-verifier-contracts` *(Depends on: Wave 2 and Wave 3 applied)*: Update `skills/apply-wave/SKILL.md` Steps 1 & 2 with the inline-vs-path boundary, 5-field Step 1 return schema, asymmetric PASS/FAIL Step 2 contracts, and lean retry-loop hygiene; sync `wave-execution-autonomy` spec delta; verify against the unmodified post-Wave-3 benchmark harness and full plugin/test suite.
     2. `epic-1-token-efficiency-wave-4-phase-2-benchmark-hardening-and-epic-audit` *(Depends on: Phase 1)*: Upgrade `tests/token_benchmark.py` simulated PASS (`~139 tok`) and FAIL (`~322 tok`) fixtures (plus additive `pass_to_fail_ratio`) and Wave 4 structural anchors; add asymmetry & negative mutation tests in `tests/test_token_benchmark.py`; refresh `docs/benchmarks/token-baseline.json` via `--write-baseline`; and append Wave 4 + the final full-epic (Wave 1 -> Wave 4) 4-surface before/after audit to `docs/benchmarks/token-audit.md`.
   - *Rationale:* Verifies `SKILL.md` edits stay within budget against the unmodified post-Wave-3 harness first, then upgrades fixtures/invariants and closes out the full-epic benchmark audit cleanly.
   - *Alternatives Considered:* Combining `SKILL.md` edits and simulated-fixture/baseline refreshes in a single phase (obscures whether skill edits stayed within budget before fixture changes).

## Risks / Trade-offs

- **Adding schema templates to `apply-wave/SKILL.md` Step 1/Step 2 pushing `contract_total_est_tokens` above `+2%`** -> Mitigated by using crisp, single-line schema bullets (verified prototype: `1,777` vs. `1,913 est_tokens`, `-7.1%`) and gating Phase 1 against the unmodified post-Wave-3 `--check` harness.
- **Changing Step 1 item `2.` heading breaking `analyze_surface_4_gates`** -> Mitigated by preserving `2. **Dispatch` and keeping Wave 2's Pre-Step 1 no-reprint rule inside item `1.`.
