# Design

## Context

See `proposal.md` for motivation and `specs/wave-naming-convention/spec.md` for normative behavior.

Currently:
- `skills/plan-waves/SKILL.md` enforces a global wave counter (`wave-<W>-<slug>` -> `wave-<W>-phase-<P>-<slug>`) across all epics via Tier 1 Step 1, Workflow Loop, Entry Point table, Tier 1/2 templates, Rationalizations, Red Flags, and its YAML frontmatter `description`.
- `skills/apply-wave/SKILL.md` mirrors `wave-<W>-phase-<P>-<slug>` and `wave-<W>-<slug>` in its frontmatter `description`, Overview, and Step 0 parent-wave resolution.
- `skills/apply-wave/scripts/decisions.py` is already naming-agnostic (`SAFE_NAME_RE = ^[A-Za-z0-9][A-Za-z0-9._-]*$` and `ARCHIVE_DIR_RE = ^\d{4}-\d{2}-\d{2}-(.+)$`), so no production script changes are required.
- Editing existing skills MUST follow the `writing-skills` TDD workflow (RED baseline subagent tests -> GREEN minimal skill edits + wording micro-tests -> REFACTOR to close loopholes) before finalizing and running plugin sync/validation.

## Goals / Non-Goals

**Goals:**
- Shift the global sequential counter from waves to epics (`epic-<E>-<short-name>`) while resetting wave numbers per epic (`epic-<E>-<short-name>-wave-<W>-<wave-slug>`) and phase numbers per wave (`<wave-prefix>-phase-<P>-<phase-slug>`).
- Keep in-flight legacy unprefixed `wave-<W>-*` and `wave-<W>-phase-<P>-*` changes working cleanly without introducing vague exemption clauses into skill prose.
- Structure skill prose using `writing-skills` guidance forms that match each baseline failure mode (positive naming contract for output shape; rationalization table + red flags for discipline failures; observable predicate for legacy conditional).
- Verify skill edits empirically via fresh-context subagent baseline (RED) and post-edit (GREEN/REFACTOR) scenarios and keep multi-harness plugin validation green.

**Non-Goals:**
- Renaming or migrating already-archived changes in `openspec/changes/archive/` or `openspec/decisions/`.
- Adding automated regex enforcement inside `decisions.py` (change naming is a workflow convention enforced by `plan-waves` / `apply-wave`, while `decisions.py` remains intentionally schema- and naming-agnostic).
- Changing Tier 1/2/3 execution gates, decision tracking schemas, or Step 4 commit rules.

## Decisions

### 1. Literal `epic-<E>-<short-name>` prefix carried verbatim through all 3 tiers
- **Choice:** Use literal hyphenated `epic-<E>-<short-name>` (where `<E>` increments globally across active and archived changes, `<short-name>` is concise 2–3 kebab-case words without `wave-` or `phase-`), and carry the exact epic folder name verbatim into Tier 2 (`epic-<E>-<short-name>-wave-<W>-<wave-slug>`) and Tier 3 (`epic-<E>-<short-name>-wave-<W>-phase-<P>-<phase-slug>`).
- **Rationale:** Preserves chronological ordering of epics globally (`epic-1`, `epic-2`, ...), guarantees zero collisions across epics for waves and phases, groups every epic's full subtree together alphabetically in `openspec/changes/`, `openspec/decisions/`, and `openspec list`, and eliminates mapping ambiguity between epic and child directories.
- **Alternatives considered:**
  - *Free unnumbered `<epic-slug>` (e.g., `auth-overhaul-wave-1-oauth`):* Loses global chronological ordering of epics and was rejected in favor of explicit `epic-<E>-<short-name>`.
  - *Short alias prefix for Tier 3 phases (e.g., `epic-1-wave-1-phase-1-...` dropping `<short-name>`):* Saves a few characters but splits Tier 3 folders away from their epic/wave in directory listings and invites agent abbreviation drift. Guiding Tier 1 to keep `<short-name>` concise (2–3 words) solves path length without breaking prefix continuity.

### 2. Observable-predicate parent derivation for legacy `wave-<W>-*` compatibility
- **Choice:** In Tier 1 (`plan-waves`), ALWAYS scaffold `epic-<E>-<short-name>` and `epic-<E>-<short-name>-wave-<W>-<wave-slug>` (starting at `W = 1` for new epics, or `max_W + 1` when extending an existing epic). In Tier 2 (`plan-waves`) and Tier 3 (`apply-wave`), define `<wave-prefix>` by an observable predicate on the existing parent wave directory: strip the trailing `-<wave-slug>` to obtain `epic-<E>-<short-name>-wave-<W>` (or `wave-<W>` if the existing parent wave has no `epic-<E>-` prefix), and name/resolve phases as `<wave-prefix>-phase-<P>-<phase-slug>`.
- **Rationale:** Per `writing-skills`, nuance/exemption clauses ("unless legacy") reopen negotiation and weaken compliance, whereas a conditional keyed to an observable predicate (the existing parent wave directory name) cleanly isolates legacy continuation to Tier 2/3 without creating any loophole in Tier 1.
- **Alternatives considered:**
  - *Clean break dropping all mention of unprefixed `wave-<W>-*`:* Shorter prose, but breaks repositories mid-flight on existing waves or forces manual renaming of active OpenSpec changes.

### 3. Positive Naming Contract + targeted bulletproofing (`writing-skills` form matching)
- **Choice:** Add a concise, standalone **Naming Contract** block in `skills/plan-waves/SKILL.md` showing the exact 3-tier grammar and a concrete two-epic example (`epic-1-do-stuff` / `epic-2-do-stuff`), update all Tier 1/2/diagram/entry-point references to match, and pair it with targeted Rationalizations and Red Flags rows for the concrete discipline failures (continuing wave numbers globally from another epic; dropping `epic-<E>-<short-name>-` from Tier 3 phases; colliding with an existing `epic-<E>-*` number). Update both skills' YAML frontmatter `description` fields for Skill Discovery Optimization (SDO) so they match `epic-<E>-...-wave-<W>-*` / `epic-<E>-...-wave-<W>-phase-<P>-*` and legacy `wave-<W>-*` triggers without summarizing workflow steps.
- **Rationale:** Per `writing-skills`, wrong-shaped output failures respond best to a positive contract/recipe rather than prohibition lists, while pressure-driven shortcuts respond to explicit rationalization counters and red flags.

### 4. `writing-skills` RED-GREEN-REFACTOR verification plan
- **Choice:** Before editing `skills/plan-waves/SKILL.md` or `skills/apply-wave/SKILL.md`, run fresh-context subagent baseline tests (RED) covering:
  1. Planning a second epic when an archived epic (`epic-1-*` or legacy `wave-3-*`) already exists (tests global-epic increment + per-epic `wave-1` reset).
  2. Decomposing an epic-scoped wave (`epic-2-billing-v2-wave-1-schema`) into phases under path-length/conciseness pressure (tests preserving full `epic-2-billing-v2-wave-1-phase-<P>-*` prefix).
  3. Continuing an in-flight legacy `wave-4-runtime` wave in Tier 2 / `apply-wave` Step 0 (tests parent `<wave-prefix>` preservation).
  After authoring minimal edits (GREEN), run wording convergence micro-tests (5+ fresh-context samples on the highest-drift scenario) and re-run all pressure scenarios, iterating (REFACTOR) until outputs converge cleanly with zero loopholes.
- **Rationale:** Follows the `writing-skills` Iron Law ("no skill edit without a failing baseline test first") and empirically confirms that wording binds across fresh agent contexts.

## Risks / Trade-offs

- **Long change directory names** -> Mitigation: Explicitly state in the Naming Contract that `<short-name>` should stay concise (2–3 kebab-case words, e.g., `epic-1-auth-flow`), and add a unit test in `skills/apply-wave/scripts/test_decisions.py` confirming `decisions.py` handles epic-prefixed phase paths cleanly across CRUD, archive, and sync.
- **Agent ambiguity parsing `<wave-slug>` when `<short-name>` contains `wave-` or `phase-`** -> Mitigation: State clearly in the Naming Contract that `<short-name>` never contains `wave-` or `phase-` segments, making `-wave-<W>-` and `-phase-<P>-` unambiguous structural delimiters.
- **SDO frontmatter description bloat** -> Mitigation: Keep both skills' frontmatter `description` fields concise (<500 chars), third-person, and strictly trigger-focused ("Use when...") with zero workflow summaries.

## Migration Plan

1. Execute `writing-skills` RED baseline scenarios against current `skills/plan-waves/SKILL.md` and `skills/apply-wave/SKILL.md` and record verbatim failure patterns.
2. Apply minimal GREEN updates to `skills/plan-waves/SKILL.md` and `skills/apply-wave/SKILL.md`, plus the `decisions.py` naming regression test in `skills/apply-wave/scripts/test_decisions.py`.
3. Re-run subagent pressure scenarios and 5+ rep wording micro-tests; REFACTOR any observed rationalization loopholes until convergence.
4. Run plugin maintenance checks (`scripts/sync_plugin.py --root .`, `scripts/validate_plugin.py --root . --strict`, `scripts/package_codex.py --root . --check`, and `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`).
5. No rollback migration is needed for target repositories because legacy `wave-<W>-*` waves remain supported by the Tier 2/3 parent-prefix predicate.
