# Design

## Context

See `proposal.md` for motivation and scope. Currently, `skills/apply-wave/SKILL.md` converges both Step 4 Commit Gate branches—auto-commit (unattended) and hard-stop (user-approved)—into a single unconditional Step 4.4 post-commit output instruction that runs `decisions.py summary --change <phase> --mode unattended --markdown` and prints both the full executed Commit Plan and the unattended decisions digest. Both `skills/apply-wave/SKILL.md` (Overview diagram) and `skills/plan-waves/SKILL.md` (Tier 3 workflow diagram) also depict that shared tail after the branch bracket, and `plan-waves` Tier 1/2 post-approval leaves output verbosity unspecified.

## Goals / Non-Goals

**Goals:**
- Ensure every Commit Plan and unattended decisions digest is printed at most once per phase wrap-up:
  - Auto-commit branch prints them once after executing commits (with commit SHAs).
  - Hard-stop branch prints them once before asking for approval, and outputs only a concise commit confirmation after approval and execution.
- Keep `skills/plan-waves/SKILL.md` synchronized with `apply-wave`'s Step 4 diagram and apply the same no-reprint post-approval guardrail to Tier 1/2 planning commits.
- Preserve strict decision tracking, validation, and local-only commit safety invariants unchanged.

**Non-Goals:**
- Changing the Step 4 simple-vs-non-simple auto-commit eligibility rules or denylist.
- Modifying `decisions.py` CLI behavior or Markdown summary format (deferred to `investigate-workflow-token-burn`).
- Auditing other workflow gates for token efficiency (deferred to `investigate-workflow-token-burn`).

## Decisions

### Decision 1: Split Step 4.4 post-commit reporting explicitly by gate branch
- **Choice:** Keep commit execution and clean-tree verification (`git status --short`, `git log --oneline -n <count>`) shared in Step 4.4, then branch the final user-facing output explicitly:
  - **If auto-committed (unattended):** Run `$DECISIONS_CLI summary --change <phase> --mode unattended --markdown` and print the executed Commit Plan (including commit SHAs) alongside the unattended decisions digest.
  - **If user-approved after HARD STOP:** Do **not** re-run `$DECISIONS_CLI summary` and do **not** reprint the approved Commit Plan or unattended decisions digest. Output only a concise confirmation: the executed commits (short SHA + subject), clean `git status` confirmation, and a brief delta note only if the user requested plan adjustments.
- **Why:** Recording user approval adds an `attended` decision (`--mode attended --actor human`), so the `--mode unattended` digest cannot have changed between pre-approval and post-approval. Splitting the reporting instruction directly eliminates both a redundant tool call and a large duplicate assistant output.
- **Alternatives considered:**
  - *Omit the unattended digest before approval and only show it after approval:* Rejected—users reviewing a non-simple Commit Plan need visibility into unattended decisions made earlier in the phase *before* approving commits.
  - *Rely on general "be concise" prose without explicit branching:* Rejected—models follow literal step checklists; an explicit branch plus a `Rationalizations to Reject` entry prevents accidental echoing.

### Decision 2: Fold matching no-reprint guardrail into `plan-waves` Tier 1/2 post-approval
- **Choice:** Update `skills/plan-waves/SKILL.md` both in its Tier 3 diagram (mirroring `apply-wave` Step 4's split output) and in Tier 1/2 Validation, Commit Plan & Handoff step 3 to state explicitly that post-approval output reports only executed commit SHAs/subjects, clean working tree status, and any adjustment delta without reprinting the approved Commit Plan.
- **Why:** Tier 1/2 planning commits always stop for user approval of the formatted Commit Plan; adding the explicit guardrail prevents the same habitual reprinting pattern there at near-zero complexity cost.
- **Alternatives considered:**
  - *Defer Tier 1/2 guardrail to `investigate-workflow-token-burn`:* Rejected—we already touch `skills/plan-waves/SKILL.md` to sync the Tier 3 diagram, so folding the matching one-sentence guardrail in now keeps commit handoff rules consistent across both skills.

## Risks / Trade-offs

- **Risk:** User requests a substantial Commit Plan adjustment during Step 4 approval, and a terse SHA-only reply hides how files moved. → **Mitigation:** Explicitly allow a brief delta note describing only what changed when the user requested adjustments, without reprinting unchanged commits or the unattended digest.
- **Risk:** Multi-harness plugin packaging drift if `skills/` edits are not synced/validated. → **Mitigation:** Include plugin sync, strict plugin validation, and Codex packaging check tasks in `tasks.md`.
