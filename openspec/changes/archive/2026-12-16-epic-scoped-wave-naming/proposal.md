# Proposal

## Why

Currently `plan-waves` forces wave numbers to increment globally across all epics (`wave-1-*`, `wave-2-*`, ..., `wave-N-*`), which scatters an epic's waves across unrelated initiatives in `openspec/changes/` and `openspec/decisions/` and breaks natural per-epic numbering. Moving the global sequential counter up to the epic tier (`epic-<E>-<short-name>`) and resetting wave numbers per epic (`epic-<E>-<short-name>-wave-<W>-<wave-slug>`) groups each epic's entire 3-tier cascade together while preserving global uniqueness and backwards compatibility with legacy in-flight waves.

## What Changes

- **Epic-scoped 3-tier naming convention** in `plan-waves` and `apply-wave`:
  - **Tier 1 (Epic):** `epic-<E>-<short-name>`, where `<E>` increments globally (`1, 2, 3, ...`) across active and archived changes and `<short-name>` is a concise kebab-case slug containing neither `wave-` nor `phase-`.
  - **Tier 2 (Wave):** `epic-<E>-<short-name>-wave-<W>-<wave-slug>`, where `<W>` resets to `1` for every new epic (or continues from `max_W + 1` when adding follow-up waves to an existing epic).
  - **Tier 3 (Phase):** `<wave-prefix>-phase-<P>-<phase-slug>`, where `<wave-prefix>` is derived directly from the parent wave (`epic-<E>-<short-name>-wave-<W>` for new epics, or legacy `wave-<W>` when continuing an existing unprefixed wave) and `<P>` resets to `1` per wave.
- **Skill authoring & discovery updates (`writing-skills` TDD discipline):**
  - Replace global-wave-numbering instructions in `skills/plan-waves/SKILL.md` with an explicit positive Naming Contract, concrete two-epic example, updated Workflow Loop/Entry Point/Tier 1/Tier 2 instructions, frontmatter discovery trigger, rationalization counters, and red flags.
  - Synchronize `skills/apply-wave/SKILL.md` frontmatter discovery trigger, Overview, and Step 0 phase/parent-wave resolution with the new naming grammar and legacy `<wave-prefix>` predicate.
  - Verify wording convergence and compliance using `writing-skills` RED-GREEN-REFACTOR subagent pressure scenarios and wording micro-tests before finalizing.
- **Regression test coverage:** Add a regression test in `skills/apply-wave/scripts/test_decisions.py` confirming `epic-<E>-<short-name>-wave-<W>-phase-<P>-<slug>` change names work cleanly across decision CRUD, archive sync, and strict validation.

## Capabilities

### New Capabilities
- `wave-naming-convention`: Defines the 3-tier epic-scoped OpenSpec change naming contract (`epic-<E>-<short-name>`, `epic-<E>-<short-name>-wave-<W>-<wave-slug>`, `<wave-prefix>-phase-<P>-<phase-slug>`), global epic counter resolution, per-epic wave numbering, and observable-predicate compatibility with legacy unprefixed `wave-<W>-*` changes.

### Modified Capabilities
- `wave-execution-autonomy`: Extend `Sibling Skill Synchronization` so `plan-waves` and `apply-wave` stay synchronized on the epic-scoped naming grammar, skill discovery triggers, and parent-wave prefix derivation.

## Impact

- Affected skills: `skills/plan-waves/SKILL.md`, `skills/apply-wave/SKILL.md`
- Affected tests: `skills/apply-wave/scripts/test_decisions.py` (regression coverage; `skills/apply-wave/scripts/decisions.py` requires no production code changes)
- Packaging/validation: Run `scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, `scripts/package_codex.py --check`, and Python `unittest` after implementation
- No breaking impact on in-flight legacy `wave-<W>-*` / `wave-<W>-phase-<P>-*` changes because Tier 2 and Tier 3 derive `<wave-prefix>` from the existing parent wave
