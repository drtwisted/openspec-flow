# Tasks

## 1. Split Step 4 Post-Commit Reporting in `apply-wave`

- [x] 1.1 Update Step 4.4 in `skills/apply-wave/SKILL.md` so post-commit reporting branches explicitly: auto-commit runs `$DECISIONS_CLI summary --change <phase> --mode unattended --markdown` and prints the executed Commit Plan (with commit SHAs) alongside the unattended digest, while post-approval after a HARD STOP skips re-running `decisions.py summary` and outputs only concise commit confirmation (executed SHAs and subjects, clean `git status`, and a brief delta note only if the user requested adjustments); verify by inspecting Step 4.3–4.4 in `skills/apply-wave/SKILL.md` against `specs/wave-execution-autonomy/spec.md`.
- [x] 1.2 Update the Step 4 overview diagram and add a matching `Rationalizations to Reject` entry in `skills/apply-wave/SKILL.md` forbidding reprinting an already-approved Commit Plan or unattended digest after user approval; verify the diagram distinguishes auto-commit vs. post-approval output cleanly.

## 2. Synchronize `plan-waves` Diagram and Tier 1/2 Guardrail

- [x] 2.1 Update the Tier 3 workflow diagram in `skills/plan-waves/SKILL.md` to mirror `apply-wave`'s split Step 4 post-commit output; verify both diagrams align on auto-commit vs. post-approval handoff behavior.
- [x] 2.2 Add an explicit post-approval guardrail to Tier 1/2 `Validation, Commit Plan & Handoff` step 3 in `skills/plan-waves/SKILL.md` instructing agents to output only concise commit confirmation (executed commit SHAs and subjects, clean working tree status, and any adjustment delta) without reprinting the already-approved Commit Plan; verify by reviewing step 3 against `specs/wave-execution-autonomy/spec.md`.

## 3. Plugin Sync & Verification

- [x] 3.1 Run repository plugin sync, validation, packaging, unit test, and OpenSpec strict validation checks (`python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, and `openspec validate eliminate-duplicate-step4-commit-output --strict`) and verify every command exits `0`.

## Workflow follow-up

- Implement this change outside explore mode via `openspec-apply-change` (or `openspec instructions apply --change eliminate-duplicate-step4-commit-output --json`), then sync specs and archive the change once verified.
