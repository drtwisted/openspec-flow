# Proposal

## Why

Multi-subagent `apply-wave` runs still burn avoidable tokens when orchestrators copy on-disk spec/design prose into Step 1/Step 2 prompts (~5.9K est_tokens vs. ~286 est_tokens path-referenced), implementers emit freeform prose summaries, or Step 2 verifiers print full per-task Markdown tables even on clean `VERDICT: PASS` runs (~615–781 est_tokens vs. ~171–219 est_tokens). Phase 1 updates `skills/apply-wave/SKILL.md` Steps 1 and 2 with crisp path-referenced handoff, 5-field implementer return, asymmetric `PASS`/`FAIL` verifier, and lean retry-loop contracts—verified directly against the unmodified post-Wave-3 benchmark harness and tests.

## What Changes

- `skills/apply-wave/SKILL.md` (Steps 1 & 2, keeping Step 1 item `2.` starting with `2. **Dispatch` and keeping `contract_total_est_tokens <= +2%` of post-Wave-3 baseline):
  - **Inline vs. concrete-path context boundary:** Pass `<phase>`, assigned task IDs, exact disjoint file-scope paths, active `openspec` CLI fallback notice, current `[GAP-k]` items (retries), and non-disk user directives inline; pass `openspec/changes/<phase>/{proposal.md,design.md,tasks.md,specs/}` (plus `decisions/` for Step 2) and parent-wave `design.md`/`tasks.md` strictly by path without copy-pasting prose.
  - **Concise 5-field Step 1 implementer return schema:** Require `Tasks`, `Files`, `Checks` (`<cmd> -> exit 0`), `Decisions` (recorded `D-NNN` IDs in single mode; `- <title> | <choice> | <why>` tuples in parallel mode for sequential orchestrator recording via `$DECISIONS_CLI add ... --validate`), and `Blockers`.
  - **Asymmetric Step 2 verifier reporting contract:**
    - `VERDICT: PASS`: Plain `Key:` lines (`Tasks` with explicit comma-separated IDs, `Specs` count, `Workspace` cleanliness, `Decisions` with `decisions.py validate --change <phase> --strict` exit 0 + completeness, `Checks` with exact cmds + exit codes, `Gaps: None`, `VERDICT: PASS`) — no Markdown prose tables or raw stdout.
    - `VERDICT: FAIL`: Omit PASS-row tables; emit structured `[GAP-k] <task/req> | <file:line> | <expected vs observed> | <minimal fix hint> | <verify cmd>` lines ending in `VERDICT: FAIL`.
  - **Lean retry-loop context hygiene:** Pass only attempt count (`attempt 1 of 2`, escalating to higher tier after 2 failures on the same gap), current `[GAP-k]` bullets, affected files, and artifact paths to fix subagents (zero accumulated prior attempt logs), while keeping fresh independent **full-suite** re-verification mandatory on the final working tree.
- Sync `wave-execution-autonomy` spec delta codifying the Step 1/Step 2 handoff and asymmetric verifier contracts.

## Capabilities

### New Capabilities

<!-- None. -->

### Modified Capabilities

- `wave-execution-autonomy`: Codifies path-referenced Step 1/Step 2 dispatch handoffs, 5-field Step 1 implementer return schemas, asymmetric Step 2 PASS/FAIL verifier reporting, and lean retry-loop context hygiene with mandatory full-suite re-verification.

## Impact

- **Parent wave:** `openspec/changes/epic-1-token-efficiency-wave-4-handoff-and-verifier-slim/`
- **Depends on:** `epic-1-token-efficiency-wave-2-skill-prompt-compaction` and `epic-1-token-efficiency-wave-3-cli-and-validation-trim` applied
- **Consumed by:** `epic-1-token-efficiency-wave-4-phase-2-benchmark-hardening-and-epic-audit`
- **Files touched at apply time:** `skills/apply-wave/SKILL.md` (and synced `openspec/specs/wave-execution-autonomy/spec.md`)
