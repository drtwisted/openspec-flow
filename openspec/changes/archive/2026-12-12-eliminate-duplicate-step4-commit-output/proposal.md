# Proposal

## Why

When `apply-wave` pauses at the Step 4 Commit Plan Gate for a non-simple change, it prints the full formatted Commit Plan and runs `decisions.py summary --change <phase> --mode unattended --markdown` to present the unattended decisions digest before asking for user approval. After the user approves, Step 4.4 unconditionally runs `decisions.py summary` and prints both the full Commit Plan and the identical unattended decisions digest a second time, wasting output tokens and cluttering the terminal with redundant text.

## What Changes

- Split Step 4 post-commit handoff behavior in `skills/apply-wave/SKILL.md` by gate branch:
  - **Auto-commit (unattended) branch:** Continue running `decisions.py summary --change <phase> --mode unattended --markdown` and printing the executed Commit Plan (with commit SHAs) alongside the unattended decisions digest once, since the user has not seen either yet.
  - **Post-approval (hard-stop) branch:** Do **not** re-run `decisions.py summary` and do **not** reprint the already-presented Commit Plan or unattended decisions digest; output only a concise commit confirmation (executed commit SHAs and subjects, clean `git status` confirmation, and a brief delta note only if the user requested plan adjustments).
- Update the Step 4 overview diagram in `skills/apply-wave/SKILL.md` and the mirrored Tier 3 workflow diagram in `skills/plan-waves/SKILL.md` so the auto-commit vs. post-approval output paths are distinct.
- Add an explicit post-approval guardrail in `skills/plan-waves/SKILL.md` (Tier 1 & Tier 2 Validation, Commit Plan & Handoff) instructing agents to report only concise executed commit SHAs/subjects and clean working tree status without reprinting the approved Commit Plan.
- Add a corresponding rationalization/anti-pattern guardrail in `skills/apply-wave/SKILL.md` so agents do not re-echo approved Commit Plans or unattended digests out of habit.

## Capabilities

### New Capabilities

### Modified Capabilities

- `wave-execution-autonomy`: Refine Step 4 post-approval handoff output and sibling `plan-waves` post-approval commit confirmation requirements so approved Commit Plans and unattended decision digests are never reprinted after user approval while preserving full post-commit reporting for unattended auto-commits.

## Impact

- `skills/apply-wave/SKILL.md` (Overview diagram, Step 4.3/4.4 instructions, Rationalizations to Reject)
- `skills/plan-waves/SKILL.md` (Tier 3 workflow diagram, Tier 1/2 post-approval commit handoff)
- `openspec/specs/wave-execution-autonomy/spec.md` (delta synced on archive)
- Multi-harness plugin sync/validation checks (`scripts/sync_plugin.py`, `scripts/validate_plugin.py`, `scripts/package_codex.py`)
