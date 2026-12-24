# Tasks

## 1. Built-In Presets and Canonical YAML Serializer

- [x] 1.1 Add `PRESETS` (`economy`, `balanced`, `quality`), `PRESET_ORDER`, `PRESET_DESCRIPTIONS`, and canonical full/sparse `render_policy_yaml()` in `skills/apply-wave/scripts/model_policy.py` (keeping `render_default_yaml()` compatible) and verify every preset round-trips cleanly through `parse_policy_yaml` and `validate_merged_policy`
- [x] 1.2 Add `presets [--available <csv>] [--allow-orchestrator]` subcommand and extend `init` with `--preset <name>` and `--dry-run` in `skills/apply-wave/scripts/model_policy.py`, verifying text and `--json` outputs plus non-mutating `--dry-run` behavior

## 2. Structured Per-Field Mutations, Unset, and Reset

- [x] 2.1 Implement dotted key-path parsing, typed value validation, list `--append`/`--remove` with sparse lower-layer seeding, and pre-write layer + merged strict validation in `skills/apply-wave/scripts/model_policy.py`
- [x] 2.2 Implement `set`, `unset` (leaf + section-level with empty parent pruning and auto-deletion of empty sparse files), and `reset` (`--project` delete, `--global` preset rewrite or `--delete`) with `--dry-run` and `--json` support in `skills/apply-wave/scripts/model_policy.py`

## 3. Unit Tests and Regression Verification

- [x] 3.1 Add comprehensive unit tests in `skills/apply-wave/scripts/test_model_policy.py` covering `presets`, `init --preset`/`--dry-run`, `set` (scalars, lists, `--append`/`--remove`, sparse project creation, verifier-floor rejection), `unset` (leaf, section, empty-file auto-delete, no-op), `reset` (`--project`, `--global`, `--preset`, `--delete`, `--dry-run`), and backward compatibility, then verify `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_model_policy.py' -v` passes cleanly
