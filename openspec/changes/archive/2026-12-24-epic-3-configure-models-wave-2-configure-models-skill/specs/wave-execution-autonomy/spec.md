# Spec Delta

## MODIFIED Requirements

### Requirement: First-Run Model-Policy Onboarding, Live-Enum Resolution, and Smart Escalation
`apply-wave` SHALL resolve subagent models via `model_policy.py` against live enums with abstract-tier fallback, run one-time onboarding when unconfigured (cross-linking `configure-models`), fail fast on invalid YAML without redundant Step 2 validation, enforce the strict Step 2 verifier floor, and step up one band after 1 failed Step 2 attempt on logic/spec/design gaps.

#### Scenario: First implementation launch with no policy YAML previews routing flow and confirms save scope
- **WHEN** `apply-wave` runs `model_policy.py show --available "<live-csv>" --json` and `configured` is `false`
- **THEN** the workflow renders the resolved 6-band routing preview, cost ceiling, editable file paths, and a concise pointer to `configure-models` for preset selection or fine-tuning in the message body, invokes the native picker (plain-text fallback; built-in `Other` hint) with `(Recommended) Save user-global policy (~/.config/openspec-flow/model-policy.yaml) and continue`, `Save project policy (openspec/model-policy.yaml) and continue`, and `Use built-in defaults for this run without saving`, initializes the chosen file (if any), records an `attended` decision, and proceeds without reprinting the table

#### Scenario: Subsequent launches resolve silently with live-enum matching and abstract-tier fallback
- **WHEN** an active valid policy YAML already exists on disk
- **THEN** `apply-wave` skips onboarding, treats invoking `apply-wave` as explicit authorization to pass resolved live picker `Model (Effort)` values up to the policy ceiling (never `Orchestrator (*)` for leaf subagents unless requested), automatically falls back to `flash_lite`/`flash`/`pro`/`inherit` when exact entries are absent, enforces the Step 2 `verifier` floor, steps up one band after 1 failure on logic/spec/design gaps (2 on mechanical misses), and runs `model_policy.py validate --all --strict` in Step 2 only if a policy YAML changed in that phase
