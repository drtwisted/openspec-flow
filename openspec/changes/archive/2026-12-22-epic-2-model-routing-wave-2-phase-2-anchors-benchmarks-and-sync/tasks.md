# Tasks

## 1. Benchmark Anchors and Strip Tests

- [x] 1.1 Update `_APPLY_WAVE_ANCHORS` in `tests/token_benchmark.py` to enforce `model_policy.py` CLI integration, abstract-tier fallback (`flash_lite`/`flash`/`pro`/`inherit`), `ceiling` (`requires_confirmation: true`) confirmation stop, Step 4 `openspec/model-policy.yaml` denylist, and the new `model_policy_onboarding_and_escalation` anchor (first-run onboarding gate, `~/.config/openspec-flow/model-policy.yaml`, strict verifier floor, 1-fail logic-gap retry step-up)
- [x] 1.2 Update `tests/test_token_benchmark.py` anchor count assertions (if any) and add strip-test mutations verifying that stripping `model_policy.py`, abstract-tier fallback, `ceiling` confirmation, first-run onboarding, or 1-fail `next_band` retry step-up causes `--check` to fail

## 2. Baseline Refresh and Full Verification

- [x] 2.1 Refresh `docs/benchmarks/token-baseline.json` via `python3 tests/token_benchmark.py --write-baseline docs/benchmarks/token-baseline.json` and confirm `python3 tests/token_benchmark.py --check` passes with 21/21 Effectiveness-First invariants and 0 warnings
- [x] 2.2 Run the full verification suite (`python3 -m unittest discover -s tests -v`, `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`) and confirm all exit 0
