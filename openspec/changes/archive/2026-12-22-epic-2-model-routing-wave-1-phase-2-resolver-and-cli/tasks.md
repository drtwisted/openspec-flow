# Tasks

## 1. Live-Enum Resolution Engine and CLI Subcommands

- [x] 1.1 Implement `parse_available_models`, `is_model_excluded`, and `resolve_band` in `skills/apply-wave/scripts/model_policy.py` handling ordered exact-match preference chains, `exclude_patterns` filtering (bypassing Orchestrator exclusions only when `allow_orchestrator=True`), abstract-tier fallback, `requires_confirmation`, retry `next_band`, and error reporting on invalid bands or invalid active configs
- [x] 1.2 Add `resolve --band <name> [--available <csv>] [--allow-orchestrator]` and `show [--available <csv>] [--allow-orchestrator]` CLI subcommands (compact text + `--json`, common `--openspec-dir`) in `skills/apply-wave/scripts/model_policy.py` and verify via CLI invocations

## 2. Test Coverage and Multi-Harness Verification

- [x] 2.1 Expand `skills/apply-wave/scripts/test_model_policy.py` with unit and subprocess CLI tests for exact live-enum resolution, `Helium -> Hydrogen -> fallback` degradation, `Orchestrator (*)` exclusion and `--allow-orchestrator` override, retry `next_band` chain across all 6 bands, unconfigured vs configured `show` text/`--json` output, invalid band/config error exits, and layered project override resolution
- [x] 2.2 Run full script test suite and multi-harness plugin validation checks (`python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, and `python3 scripts/package_codex.py --root . --check`) and confirm all exit 0 with zero drift
