# Tasks

## 1. Wave Investigation Handoff Scaffolding

- [x] 1.1 Scaffold all 4 proposal-only Tier 2 wave handoffs (`epic-1-token-efficiency-wave-1-baseline-and-benchmarks` through `epic-1-token-efficiency-wave-4-handoff-and-verifier-slim`) containing only `.openspec.yaml` and `proposal.md`, and verify all 4 appear in `openspec list --json` with `isPlanningComplete: false`

## 2. Wave Investigations and Phase Decomposition

- [ ] 2.1 Investigate `epic-1-token-efficiency-wave-1-baseline-and-benchmarks` via `plan-waves` Tier 2 (quantitative 4-surface token-burn audit + reproducible stdlib benchmark/regression harness), scaffold atomic `epic-1-token-efficiency-wave-1-phase-<P>-<phase-slug>` proposal-only handoffs, and verify `openspec validate epic-1-token-efficiency-wave-1-baseline-and-benchmarks --strict` and `decisions.py validate --change epic-1-token-efficiency-wave-1-baseline-and-benchmarks --strict` pass
- [ ] 2.2 Investigate `epic-1-token-efficiency-wave-2-skill-prompt-compaction` via `plan-waves` Tier 2 (skill prompt deduplication, `references/` progressive disclosure evaluation, and remaining interactive gate echo audit under the Effectiveness-First Guardrail), scaffold atomic `epic-1-token-efficiency-wave-2-phase-<P>-<phase-slug>` proposal-only handoffs, and verify `openspec validate epic-1-token-efficiency-wave-2-skill-prompt-compaction --strict` and `decisions.py validate --change epic-1-token-efficiency-wave-2-skill-prompt-compaction --strict` pass
- [ ] 2.3 Investigate `epic-1-token-efficiency-wave-3-cli-and-validation-trim` via `plan-waves` Tier 2 (redundant unchanged-state validation pruning and compact/budgeted `decisions.py` summary/list output modes), scaffold atomic `epic-1-token-efficiency-wave-3-phase-<P>-<phase-slug>` proposal-only handoffs, and verify `openspec validate epic-1-token-efficiency-wave-3-cli-and-validation-trim --strict` and `decisions.py validate --change epic-1-token-efficiency-wave-3-cli-and-validation-trim --strict` pass
- [ ] 2.4 Investigate `epic-1-token-efficiency-wave-4-handoff-and-verifier-slim` via `plan-waves` Tier 2 (Step 1 dispatch prompt compactness, Step 2 PASS-vs-FAIL verifier audit contract, and retry-loop context hygiene), scaffold atomic `epic-1-token-efficiency-wave-4-phase-<P>-<phase-slug>` proposal-only handoffs, and verify `openspec validate epic-1-token-efficiency-wave-4-handoff-and-verifier-slim --strict` and `decisions.py validate --change epic-1-token-efficiency-wave-4-handoff-and-verifier-slim --strict` pass

## Workflow follow-up

- Execute generated wave phases sequentially (or per wave dependency order) via `apply-wave`.
- Once all four wave investigations (`2.1`–`2.4`) are complete, validate `epic-1-token-efficiency` strictly, sync `workflow-token-efficiency` to `openspec/specs/`, archive `epic-1-token-efficiency`, and run `python3 skills/apply-wave/scripts/decisions.py sync --change epic-1-token-efficiency`.
