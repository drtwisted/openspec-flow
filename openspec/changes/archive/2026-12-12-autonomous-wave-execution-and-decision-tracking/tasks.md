# Tasks

## 1. Portable Decision Tracking Utility (`decisions.py`)

- [x] 1.1 Implement zero-dependency Python 3 CLI `skills/executing-wave-phases/scripts/decisions.py` with automatic `openspec/` root discovery (`--openspec-dir` override), multi-scope path resolution (`--change`, `--session`, `--general`, including post-archive fallback to `openspec/decisions/<change>/`), strict flat-frontmatter Markdown serialization (`D-NNN-<slug>.md`), atomic `INDEX.md` generation, and full CRUD subcommands (`add`, `get`, `list`, `update`, `delete`) with `--supersedes` status updates and `--json` output; add stdlib unit tests in `skills/executing-wave-phases/scripts/test_decisions.py` covering CRUD, filtering, superseding, and error cases, and verify with `python3 -m unittest discover -s skills/executing-wave-phases/scripts -p "test_*.py" -v`
- [x] 1.2 Implement `validate` (`--strict`, checking filename/ID match, enums, `mode`/`actor` consistency, required `## Choice`/`## Why` sections, `supersedes` target integrity, duplicate IDs, and `INDEX.md` freshness), `promote` (`--from-session` to `--to-change` or `--to-general` with sequential ID re-allocation and optional `--keep-session`), `sync` (`--change` from active or archived `YYYY-MM-DD-<change>` change dirs into `openspec/decisions/<change>/` with strict pre-sync validation and idempotent merge), and `summary` (`--markdown` and `--json`, filterable by `--mode unattended`) in `skills/executing-wave-phases/scripts/decisions.py`; extend `test_decisions.py` to test every validation failure mode, session promotion, active & archived sync, post-archive Step 4 append, and summary digest output, verifying with `python3 -m unittest discover -s skills/executing-wave-phases/scripts -p "test_*.py" -v`

## 2. Seed and Update `executing-wave-phases` Skill

- [x] 2.1 Seed `skills/executing-wave-phases/SKILL.md` from the baseline `executing-wave-phases` skill (preserving all existing model-tier, verification, and archive invariants while generalizing repository-specific examples to be ecosystem-agnostic) and add objective auto-proceed rules and hard-stop escalation triggers for Step 0 (Explore Gate), Pre-Step 1 (Hybrid Execution Plan), unreadable `openspec-*` skill CLI fallback, and Step 4 (simple local-only Commit Plan vs. mandatory stop on manifests/lockfiles, CI, packaging, agent/repo config, non-archive deletions, or dirty trees); verify every gate, rationalization row, and red flag is internally consistent and matches `specs/wave-execution-autonomy/spec.md`
- [x] 2.2 Integrate mandatory `decisions.py` recording for all `attended` (`human` / `joint`) and `unattended` (`agent`) decisions across Steps 0–4 of `skills/executing-wave-phases/SKILL.md` (including session promotion when prior explore decisions exist, Step 2 verifier execution of `decisions.py validate --change <phase> --strict`, Step 3 `decisions.py sync --change <phase>`, Step 4 pre-commit decision recording + `summary --mode unattended` digest output, and stopping if `decisions.py` cannot run); verify documented CLI invocations match `python3 skills/executing-wave-phases/scripts/decisions.py --help`

## 3. Seed and Synchronize `planning-epic-waves` Skill

- [x] 3.1 Seed `skills/planning-epic-waves/SKILL.md` from the baseline `planning-epic-waves` skill (generalized to be project-agnostic) and update its Tier 3 ASCII workflow diagram to match the updated `executing-wave-phases` autonomy and decision gates, while updating Tier 1/Tier 2 explore, planning, and archive workflows to record human and planning decisions via `skills/executing-wave-phases/scripts/decisions.py` (`--session`, `promote`, `sync`, and `validate --strict`); verify consistency between both skills and `specs/wave-execution-autonomy/spec.md`

## 4. End-to-End Integration Verification

- [x] 4.1 Verify OpenSpec interoperability by exercising `decisions.py` against this change's own decisions and confirming `openspec validate autonomous-wave-execution-and-decision-tracking --strict` exits `0` with `decisions/` present inside a change directory, `python3 -m unittest discover -s skills/executing-wave-phases/scripts -p "test_*.py" -v` passes with zero errors, and `python3 skills/executing-wave-phases/scripts/decisions.py validate --all --strict` exits `0`

## Workflow follow-up

- Open `/Users/shyguy/playground/openspec-flow` and run `openspec-apply-change autonomous-wave-execution-and-decision-tracking` outside explore mode to implement Tasks 1.1–4.1.
- Record this change's exploration/planning human decisions and implementation decisions via `decisions.py`, sync specs and decisions on archive (`openspec archive autonomous-wave-execution-and-decision-tracking`), and commit after review.
