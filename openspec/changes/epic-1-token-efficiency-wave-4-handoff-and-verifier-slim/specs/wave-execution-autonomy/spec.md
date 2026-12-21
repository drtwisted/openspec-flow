# Spec Delta

## ADDED Requirements

### Requirement: Path-Referenced Step 1 and Step 2 Dispatch Handoffs
The `apply-wave` orchestrator SHALL pass dynamic execution context inline (phase name, assigned task IDs, exact disjoint file scopes, active CLI fallback notice, current `[GAP-k]` retry list, and non-disk user directives) while referencing on-disk OpenSpec artifacts (`proposal.md`, `design.md`, `tasks.md`, `specs/`, `decisions/`, and parent-wave files) strictly by concrete path without copy-pasting prose.

#### Scenario: Step 1 dispatch prompt avoids duplicating on-disk artifacts
- **WHEN** the orchestrator dispatches one or more lower-tier Step 1 implementer subagents
- **THEN** the prompt supplies dynamic scope and concrete artifact paths rather than pasted spec/design prose, and requires a concise 5-field return report (`Tasks`, `Files`, `Checks`, `Decisions` with `title | choice | why` tuples in parallel mode, and `Blockers`)

#### Scenario: Parallel implementers report micro-decisions without racing on IDs
- **WHEN** multiple parallel Step 1 implementers run concurrently on disjoint file scopes
- **THEN** each implementer reports substantive micro-decisions as `title | choice | why` tuples in its concise return report so the orchestrator records them sequentially via `decisions.py add --validate`

### Requirement: Asymmetric Step 2 Verifier Reporting and Retry Hygiene
Independent higher-tier Step 2 verification SHALL run every verification command and `decisions.py validate --change <phase> --strict` freshly, returning a compact independently auditable plain-key summary on `VERDICT: PASS` (without prose tables or raw stdout) and structured `[GAP-k]` diagnostics on `VERDICT: FAIL` with lean, gap-only retry handoffs and mandatory full-suite fresh re-verification.

#### Scenario: Clean verification emits compact independently auditable PASS proof
- **WHEN** an independent higher-tier Step 2 verifier confirms zero gaps across all tasks, requirements, workspace scope, strict decision validation, and freshly executed verification commands
- **THEN** it emits plain `Key:` lines listing explicit task IDs, requirement coverage count, workspace cleanliness, strict decision validation exit code + completeness, freshly executed checks with exit codes, `Gaps: None`, and final line `VERDICT: PASS` without multi-column Markdown tables or raw stdout

#### Scenario: Failed verification emits actionable [GAP-k] items and lean retry handoffs
- **WHEN** Step 2 detects one or more gaps and returns `VERDICT: FAIL`
- **THEN** it omits redundant PASS-row Markdown tables, emits structured `[GAP-k] <task/req> | <file:line> | <expected vs observed> | <minimal fix hint> | <verify cmd>` items, and the orchestrator passes only the attempt count, current `[GAP-k]` items, affected file paths, and artifact paths to the fix subagent while requiring a fresh independent full-suite Step 2 re-verification on the final working tree
