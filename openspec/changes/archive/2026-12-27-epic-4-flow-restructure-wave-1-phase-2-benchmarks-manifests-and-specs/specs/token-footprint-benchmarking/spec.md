# Spec Delta

## ADDED Requirements

### Requirement: Zero Stale Apply-Wave Reference Regression Guard
`tests/test_token_benchmark.py` SHALL include a regression test asserting that zero stale `apply-wave` references remain across active `skills/`, `scripts/`, `README.md`, `agent-plugin.json`, and synced multi-harness manifests (`.claude-plugin/`, `.codex-plugin/`, `.antigravity-plugin/`, `.opencode/`), while ignoring historical records under `openspec/changes/archive/` and `openspec/decisions/`.

#### Scenario: Regression test catches accidental stale apply-wave paths
- **WHEN** `python3 -m unittest discover -s tests -v` runs on the repository after Wave 1
- **THEN** the stale-reference regression test scans active skills, scripts, docs, and manifests, verifies zero occurrences of `apply-wave`, and fails with file paths and line numbers if any stale reference is introduced

## MODIFIED Requirements

### Requirement: Effectiveness-First Structural Anchor Verification
In `--check` mode (and reported in all modes), the harness SHALL verify mandatory workflow safety and clarity anchors in `skills/apply-flow/SKILL.md` and `skills/plan-waves/SKILL.md` and fail `--check` with a non-zero exit code whenever any anchor is missing.

#### Scenario: Intact skills pass all effectiveness anchors
- **WHEN** both `skills/apply-flow/SKILL.md` and `skills/plan-waves/SKILL.md` preserve their mandatory gate and contract anchors
- **THEN** the effectiveness invariant report marks all checks as PASS

#### Scenario: Removing a mandatory gate fails check mode
- **WHEN** `--check` runs against a repository root where a mandatory anchor (such as Explore-First Gate, Model Tier Policy, independent Step 2 `VERDICT: PASS`/`FAIL`, Step 3 `decisions.py sync`, Step 4 simple-footprint denylist or no-reprint rule, broken-CLI hard stop, or 3-tier Naming Contract) was removed from a skill
- **THEN** `--check` exits non-zero and names every missing anchor

### Requirement: Effectiveness-First Structural Invariant Checks
In check mode, the benchmark tool SHALL verify that required workflow safety and clarity anchors remain present in `skills/apply-flow/SKILL.md` and `skills/plan-waves/SKILL.md` so skill compaction cannot pass token checks by stripping mandatory gates.

#### Scenario: Stripping a mandatory gate fails check mode even when size drops
- **WHEN** a skill file removes a mandatory anchor such as the Explore-First Gate, Model Tier Policy, independent Step 2 `VERDICT: PASS`/`FAIL`, Step 3 `decisions.py sync`, Step 4 simple-footprint denylist or no-reprint rule, broken-CLI hard stop, or 3-tier Naming Contract
- **THEN** check mode fails with a non-zero exit code and identifies every missing invariant anchor

#### Scenario: Complete safety anchors pass invariant verification
- **WHEN** both `skills/apply-flow/SKILL.md` and `skills/plan-waves/SKILL.md` retain all required safety and clarity anchors
- **THEN** the effectiveness invariant check reports PASS for all anchors

### Requirement: Surface 3 Verifier Asymmetry and Wave 4 Structural Invariants
The `tests/token_benchmark.py` harness SHALL model Wave 4's compact plain-key `VERDICT: PASS` and structured `[GAP-k]` `VERDICT: FAIL` verifier payloads, report an additive `pass_to_fail_ratio` (`<= 0.55`) in `surface_3_subagents`, and enforce Effectiveness-First structural anchors verifying path-referenced handoffs, asymmetric PASS/FAIL verifier contracts, and mandatory full-suite re-verification in `skills/apply-flow/SKILL.md`.

#### Scenario: Surface 3 simulated verifier fixtures demonstrate compact PASS vs. structured FAIL asymmetry
- **WHEN** `python3 tests/token_benchmark.py --json` evaluates `surface_3_subagents`
- **THEN** the simulated `VERDICT: PASS` payload contains plain `Key:` lines with no Markdown table (`| --- |`), the simulated `VERDICT: FAIL` payload omits PASS-row tables and includes structured `[GAP-1]` and `[GAP-2]` pipe items, `simulated_pass_payload.est_tokens < simulated_fail_payload.est_tokens`, and `pass_to_fail_ratio <= 0.55`

#### Scenario: Stripping Wave 4 handoff or verifier invariants fails check mode
- **WHEN** `python3 tests/token_benchmark.py --check` runs against a skill file missing the path-referenced context boundary, 5-field return contract, `[GAP-k]` asymmetric verifier contract, or mandatory full-suite (non-delta-only) re-verification rule
- **THEN** `--check` exits non-zero and identifies the missing Wave 4 effectiveness invariant anchor

#### Scenario: Final full-epic baseline and audit summarize Wave 1 through Wave 4 outcomes
- **WHEN** Wave 4 Phase 2 refreshes `docs/benchmarks/token-baseline.json` and updates `docs/benchmarks/token-audit.md`
- **THEN** `python3 tests/token_benchmark.py --check` passes cleanly with zero warnings against the committed baseline, `docs/benchmarks/token-audit.md` documents exact Wave 3 -> Wave 4 and cumulative Wave 1 -> Wave 4 4-surface metrics while preserving historical sections intact, and multi-harness plugin validation and Codex packaging pass without bundling `docs/`

### Requirement: Configurable Model-Routing Structural Invariants and Baseline Refresh
`tests/token_benchmark.py` and `tests/test_token_benchmark.py` SHALL verify mandatory configurable model-routing anchors in `skills/apply-flow/SKILL.md` (policy CLI integration, first-run onboarding preview/confirm, live-enum + abstract-tier fallback, cost-ceiling confirmation stop, strict verifier floor, and 1-fail logic-gap retry step-up), fail `--check` when any anchor is stripped, and refresh `docs/benchmarks/token-baseline.json` once skill updates land cleanly.

#### Scenario: Stripping model-routing or ceiling-stop anchors fails token benchmark check
- **WHEN** a test strips the `model_policy.py` policy anchor, cost-ceiling confirmation stop, first-run onboarding gate, or abstract-tier fallback rule from `skills/apply-flow/SKILL.md`
- **THEN** `python3 tests/token_benchmark.py --check` exits non-zero and names the missing anchor even if Surface 1 token count decreases

#### Scenario: Refreshed baseline and full plugin checks pass after Wave 2 integration
- **WHEN** skill updates, anchor/strip-test updates, and baseline refresh complete
- **THEN** `python3 tests/token_benchmark.py --check`, `python3 -m unittest discover -s tests -v`, `python3 -m unittest discover -s skills/apply-flow/scripts -p 'test_*.py' -v`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` all exit 0 with zero warnings
