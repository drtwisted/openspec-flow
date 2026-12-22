# Tasks

## 1. Schema, Parser, and Validation Core

- [x] 1.1 Create `skills/apply-wave/scripts/model_policy.py` with the built-in 6-band default policy (`mechanical`, `routine`, `complex`, `complex_high`, `verifier`, `ceiling`), `render_default_yaml()`, and the strict stdlib YAML subset parser with `file:line` diagnostics rejecting tabs, anchors/aliases, duplicate/unknown keys, malformed lists/scalars, and invalid regexes; verify `render_default_yaml()` round-trips cleanly against `DEFAULT_POLICY`
- [x] 1.2 Implement strict schema & verifier-floor validation (`validate_policy_layer`, `validate_merged_policy`) plus layered config path discovery (`OPENSPEC_FLOW_POLICY_PATH`, `XDG_CONFIG_HOME`, `~/.config/openspec-flow/model-policy.yaml`, and `openspec/model-policy.yaml`) and per-field band merging (`load_effective_policy`) in `skills/apply-wave/scripts/model_policy.py`

## 2. CLI Subcommands and Unit Tests

- [x] 2.1 Implement the `init [--global | --project] [--force]` and `validate [--path <file> | --all] [--strict]` CLI subcommands (with `--openspec-dir` and `--json`) in `skills/apply-wave/scripts/model_policy.py` and verify executable behavior via CLI help and temp-dir invocations
- [x] 2.2 Create `skills/apply-wave/scripts/test_model_policy.py` covering default schema/YAML round-trip, strict parser error diagnostics (`file:line` for tabs, anchors, duplicate/unknown keys, bad types, bad regex), verifier-floor rejection, per-field layered merge precedence, env-var path isolation, and `init`/`validate` CLI subprocess tests; verify with `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`
