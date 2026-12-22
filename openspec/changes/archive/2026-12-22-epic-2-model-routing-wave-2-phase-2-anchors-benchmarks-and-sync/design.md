# Design: Wave 2 Phase 2 — Benchmark Anchors, Strip Tests & Baseline Refresh

## Context

Phase 1 integrated `model_policy.py`, first-run onboarding, 6-band routing, cost-ceiling confirmation, strict verifier floor, 1-fail logic-gap retry step-up, and Step 4 `openspec/model-policy.yaml` denylist into `skills/apply-wave/SKILL.md`, `skills/plan-waves/SKILL.md`, and `README.md`. Phase 2 hardens `tests/token_benchmark.py` and `tests/test_token_benchmark.py` to enforce the new model-routing invariants, refreshes `docs/benchmarks/token-baseline.json`, and runs the full test and multi-harness plugin validation suite.

## Target Edits

### 1. `tests/token_benchmark.py`
Update `_APPLY_WAVE_ANCHORS` while preserving all existing anchor names and safety checks:
- **`model_tier_policy`:** Keep existing `Model Tier Policy`, `\bHydrogen\b`, `\bflash\b`, `\bNeon\b`, `\b(?:inherit|pro)\b`, and add:
  - `("model_policy.py CLI integration", re.compile(r"(?:model_policy\.py|\$POLICY_CLI)"))`
  - `("abstract-tier fallback rule", re.compile(r"flash_lite[^\n]*flash[^\n]*pro[^\n]*inherit", re.IGNORECASE))`
- **`pre_step_1_overlap_and_tier_stop`:** Keep existing `Pre-Step 1 Execution Plan`, `overlapping files / ambiguous ordering`, `tier overrides?`, `HARD STOP confirmation wait`, and add:
  - `("ceiling confirmation stop trigger", re.compile(r"ceiling[^\n]*requires_confirmation:\s*true", re.IGNORECASE))`
- **Add new anchor `model_policy_onboarding_and_escalation`** (bringing total structural anchors from 20 -> 21):
  - `("first-run onboarding gate", re.compile(r"First-run onboarding gate[^\n]*configured:\s*false", re.IGNORECASE))`
  - `("editable user-global policy path", re.compile(r"~/\.config/openspec-flow/model-policy\.yaml"))`
  - `("strict verifier floor", re.compile(r"strict\s+floor[^\n]*never\s+downgrade|Floor\s*\(never\s+downgraded\)", re.IGNORECASE))`
  - `("1-fail logic-gap retry step-up", re.compile(r"next_band[^\n]*after\s+`?1`?\s+fail", re.IGNORECASE))`
- Also verify `step_4_commit_denylist_and_no_reprint` (add check for `openspec/model-policy.yaml` denylist if helpful, or include it inside `model_policy_onboarding_and_escalation` so stripping `openspec/model-policy.yaml` from Step 4 also fails `--check`!). Adding `("Step 4 project model-policy denylist", re.compile(r"openspec/model-policy\.yaml"))` directly inside `step_4_commit_denylist_and_no_reprint` is super clean and semantically exact!

### 2. `tests/test_token_benchmark.py`
- Update any hardcoded anchor-count assertions (from 20 -> 21) if present.
- Add strip-test mutations in `test_stripping_mandatory_anchors_fails_check_even_when_smaller` covering:
  - Stripping `model_policy.py` / `$POLICY_CLI` -> fails `apply-wave:model_tier_policy`
  - Stripping `flash_lite`/`flash`/`pro`/`inherit` fallback chain -> fails `apply-wave:model_tier_policy`
  - Stripping `ceiling (requires_confirmation: true)` -> fails `apply-wave:pre_step_1_overlap_and_tier_stop`
  - Stripping `First-run onboarding gate` (`configured: false`) -> fails `apply-wave:model_policy_onboarding_and_escalation`
  - Stripping `next_band` 1-fail retry step-up -> fails `apply-wave:model_policy_onboarding_and_escalation`

### 3. `docs/benchmarks/token-baseline.json`
- Regenerate cleanly via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` so all 4 surfaces and all 21 Effectiveness-First invariants pass `python3 tests/token_benchmark.py --check` with 0 warnings and 0 errors.

## Verification Plan
- `python3 tests/token_benchmark.py --check`
- `python3 -m unittest discover -s tests -v`
- `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`
- `python3 scripts/sync_plugin.py --root .`
- `python3 scripts/validate_plugin.py --root . --strict`
- `python3 scripts/package_codex.py --root . --check`
