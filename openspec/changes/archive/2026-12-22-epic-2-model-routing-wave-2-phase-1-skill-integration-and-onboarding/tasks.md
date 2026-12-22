# Tasks

## 1. Skill Integration and Onboarding

- [x] 1.1 Update `skills/apply-wave/SKILL.md` (`Overview`, `Model Tier Policy`, first-run onboarding gate, Step 1 band classification & ceiling stop, Step 2 strict verifier floor & 1-fail logic-gap retry step-up, Step 4 `openspec/model-policy.yaml` denylist, and Rationalizations/Red Flags) keeping all existing non-echo, interactive gate, and explicit `python3` script rules intact
- [x] 1.2 Synchronize the Tier 3 workflow summary in `skills/plan-waves/SKILL.md` with policy-driven model routing and strict verifier floor while preserving all existing `plan-waves` structural invariants

## 2. Documentation and Multi-Harness Verification

- [x] 2.1 Update `README.md` to document the bundled `python3 skills/apply-wave/scripts/model_policy.py` CLI and layered `~/.config/openspec-flow/model-policy.yaml` + optional `openspec/model-policy.yaml` configuration alongside `decisions.py`
- [x] 2.2 Run script unit tests and multi-harness plugin checks (`python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, `python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`) and confirm all exit 0
