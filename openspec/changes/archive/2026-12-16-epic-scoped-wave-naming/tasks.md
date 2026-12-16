# Tasks

## 1. Baseline Skill Pressure Tests (RED — `writing-skills`)

- [x] 1.1 Run fresh-context baseline subagent pressure scenarios against the unmodified `skills/plan-waves/SKILL.md` and `skills/apply-wave/SKILL.md` covering (a) planning a second epic when an archived `epic-1-*` or legacy `wave-3-*` exists, (b) decomposing an epic-scoped wave `epic-2-billing-v2-wave-1-schema` into phases under length pressure, and (c) continuing an in-flight legacy `wave-4-runtime` wave; verify verbatim failure modes and rationalizations are documented before any skill edits.

## 2. Epic-Scoped Naming Contract in `plan-waves` (GREEN)

- [x] 2.1 Update `skills/plan-waves/SKILL.md` frontmatter `description` (third-person, `< 500` chars, trigger-only SDO matching `epic-<E>-...-wave-<W>-*` and legacy `wave-<W>-*`), add a standalone positive **Naming Contract** section with the 3-tier grammar and two-epic example, and update the Workflow Loop, Entry Point table, Tier 1/Tier 2 steps, Rationalizations table, and Red Flags to enforce global `epic-<E>-<short-name>`, per-epic `epic-<E>-<short-name>-wave-<W>-<wave-slug>`, and parent-derived `<wave-prefix>-phase-<P>-<phase-slug>` naming; verify all stale global-wave-counter directives are removed via `grep -n "continue globally\|v2-wave-1" skills/plan-waves/SKILL.md` returning no matches.
- [x] 2.2 Run fresh-context subagent GREEN tests against the updated `skills/plan-waves/SKILL.md` (all three baseline pressure scenarios plus 5+ wording convergence reps on the highest-drift scenario) and verify 100% compliance with `epic-<E>-<short-name>`, per-epic `wave-1` resets, full phase prefix retention, and legacy `<wave-prefix>` preservation.

## 3. Sibling Alignment in `apply-wave` and Decision CLI Regression Test (GREEN)

- [x] 3.1 Synchronize `skills/apply-wave/SKILL.md` frontmatter `description`, Overview, and Step 0 phase/parent-wave resolution to use `<wave-prefix>-phase-<P>-<phase-slug>` where `<wave-prefix>` is `epic-<E>-<short-name>-wave-<W>` (or legacy `wave-<W>` for existing unprefixed waves), and run fresh-context subagent checks confirming both epic-scoped (`epic-2-do-stuff-wave-1-phase-1-setup`) and legacy (`wave-4-phase-1-setup`) phases resolve their parent wave cleanly.
- [x] 3.2 Add a regression test in `skills/apply-wave/scripts/test_decisions.py` exercising `epic-1-do-stuff-wave-1-phase-1-setup` across decision `add`, `list`, `validate --strict`, simulated archive (`YYYY-MM-DD-epic-1-do-stuff-wave-1-phase-1-setup`), and `sync`, and verify `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v` exits `0`.

## 4. Loophole Refactor & Multi-Harness Plugin Verification (REFACTOR)

- [x] 4.1 Review all GREEN subagent transcripts for any new rationalizations or wording drift, tighten `skills/plan-waves/SKILL.md` and `skills/apply-wave/SKILL.md` (closing any loopholes without adding nuance clauses), and re-run affected subagent scenarios until zero loopholes remain.
- [x] 4.2 Run full plugin synchronization, strict validation, Codex packaging check, and unit tests (`python3 scripts/sync_plugin.py --root .`, `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, and `openspec validate epic-scoped-wave-naming --strict`) and verify every command exits `0`.

## Workflow follow-up

- Sync specs and archive `epic-scoped-wave-naming` once all tasks pass verification.
- Review and commit the completed change.
