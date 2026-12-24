# Tasks

## 1. Layer Provenance and `show --layers`

- [x] 1.1 Extend `EffectivePolicy` and `load_effective_policy` in `skills/apply-wave/scripts/model_policy.py` to track per-field `provenance` (`default`, `global`, `project`) and parsed `global_layer`/`project_layer` dicts across all tracked keys, and add `--layers` support to `show` (text and `--json`) while keeping default `show` output backward-compatible

## 2. Policy `diff` and Dry-Run Simulation

- [x] 2.1 Implement the read-only `diff [--available <csv>] [--allow-orchestrator] [--json]` subcommand in `skills/apply-wave/scripts/model_policy.py` reporting all keys differing from built-in defaults across `default`, `global`, `project`, and `effective` layers alongside live-enum vs. abstract-tier fallback resolution simulations for all six bands

## 3. Unit Tests and Full Repository Verification

- [x] 3.1 Add comprehensive unit tests in `skills/apply-wave/scripts/test_model_policy.py` covering `EffectivePolicy.provenance`, `show --layers` (text & JSON), `diff` (unconfigured, global preset, sparse project override, live-enum vs. fallback simulation, non-mutation, invalid-policy error), and backward compatibility of legacy `show`, then verify `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s tests -p 'test_*.py' -v`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, and `python3 tests/token_benchmark.py --check` all exit 0
