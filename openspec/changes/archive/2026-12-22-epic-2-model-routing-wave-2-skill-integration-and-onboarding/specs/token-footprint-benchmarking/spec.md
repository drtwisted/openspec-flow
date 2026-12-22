## ADDED Requirements

### Requirement: Configurable Model-Routing Structural Invariants and Baseline Refresh
`tests/token_benchmark.py` and `tests/test_token_benchmark.py` SHALL verify mandatory configurable model-routing anchors in `skills/apply-wave/SKILL.md` (policy CLI integration, first-run onboarding preview/confirm, live-enum + abstract-tier fallback, cost-ceiling confirmation stop, strict verifier floor, and 1-fail logic-gap retry step-up), fail `--check` when any anchor is stripped, and refresh `docs/benchmarks/token-baseline.json` once Wave 2 skill updates land cleanly.

#### Scenario: Stripping model-routing or ceiling-stop anchors fails token benchmark check
- **WHEN** a test strips the `model_policy.py` policy anchor, cost-ceiling confirmation stop, first-run onboarding gate, or abstract-tier fallback rule from `skills/apply-wave/SKILL.md`
- **THEN** `python3 tests/token_benchmark.py --check` exits non-zero and names the missing anchor even if Surface 1 token count decreases

#### Scenario: Refreshed baseline and full plugin checks pass after Wave 2 integration
- **WHEN** Wave 2 completes skill updates, anchor/strip-test updates, and baseline refresh
- **THEN** `python3 tests/token_benchmark.py --check`, `python3 -m unittest discover -s tests -v`, `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check` all exit 0 with zero warnings
