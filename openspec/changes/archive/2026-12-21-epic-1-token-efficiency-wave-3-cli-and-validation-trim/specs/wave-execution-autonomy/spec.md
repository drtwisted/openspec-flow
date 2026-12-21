# Spec Delta

## ADDED Requirements

### Requirement: Unchanged-State Validation and CLI Output Pruning
Both `apply-wave` and `plan-waves` SHALL prune provably redundant unchanged-state validation calls and verbose JSON status/list dumps while retaining every mandatory safety boundary (post-mutation spec validation, independent Step 2 strict decision validation, Step 3 post-archive `--all --strict` / `--specs --strict` / `--archived`, and Tier validation).

#### Scenario: Post-write decision additions validate in-process instead of spawning extra subprocesses
- **WHEN** `apply-wave` (Step 0 or Step 4) or `plan-waves` (post-approval Commit Plan) records a decision where no other decision files changed
- **THEN** the workflow uses `decisions.py add ... --validate` in one invocation rather than running a separate follow-up `decisions.py validate --strict` subprocess

#### Scenario: Plain OpenSpec status/list and conditional spec validation avoid unchanged-state churn
- **WHEN** `apply-wave` or `plan-waves` checks artifact status, lists active changes/child handoffs, or runs post-planning validation with no `openspec/specs/` mutations
- **THEN** the workflow uses concise plain `openspec status` and `openspec list` (avoiding per-child `openspec status --json` loops), skips provably redundant duplicate validates (such as `--change` right before `--all --strict`, pre-`sync` validate, or unchanged Step 1 `openspec validate`), and runs `openspec validate --specs --strict --report findings` only after spec syncs
