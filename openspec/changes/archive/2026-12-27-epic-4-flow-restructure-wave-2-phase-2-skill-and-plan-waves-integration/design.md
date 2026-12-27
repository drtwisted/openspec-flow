# Design: Wave 2 Phase 2 — `plan-roadmap` Skill, `plan-waves` Hooks & Release Wiring

## Context

See `proposal.md` — Why, and parent Wave 2 `openspec/changes/epic-4-flow-restructure-wave-2-plan-roadmap/design.md` (decisions D1–D5).

Phase 1 delivered and verified `skills/plan-roadmap/scripts/roadmap.py` and `test_roadmap.py`. Phase 2 adds the portable Tier 0 skill (`skills/plan-roadmap/SKILL.md`, `skills/plan-roadmap/agents/openai.yaml`), wires optional silent-no-op roadmap link/complete hooks into `skills/plan-waves/SKILL.md`, and updates `README.md`, `agent-plugin.json`, `scripts/release.py`, `.github/workflows/release.yml`, and `tests/test_release.py`. Phase 3 will immediately follow with 4-skill token benchmarks and multi-harness manifest syncing.

## Goals / Non-Goals

**Goals:**
- Author a concise, single-file `skills/plan-roadmap/SKILL.md` (+ `agents/openai.yaml`) that satisfies all Wave 2 spec requirements and prepares clean structural anchors for Phase 3 (Explore-First Gate + non-echo, `roadmap.py` CLI + broken-CLI hard stop, Parking Lot & `--force --reason` active-item guard, `decisions.py --general` tracking, edits restricted to `openspec/`, mandatory Commit Plan approval + non-echo, native interactive prompting with plain-text fallback).
- Add concise, silent-no-op `roadmap.py` link/complete integration to `skills/plan-waves/SKILL.md` without breaking any existing `plan-waves` Effectiveness-First anchors or Surface 4 non-echo gates.
- Update `README.md`, `agent-plugin.json`, `scripts/release.py`, `.github/workflows/release.yml`, and `tests/test_release.py` so `skills/plan-roadmap/scripts` unit tests run automatically in release checks and CI.

**Non-Goals:**
- Modifying `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, `docs/benchmarks/token-baseline.json`, or running `scripts/sync_plugin.py` (handled in Phase 3).

## Decisions

### D1. Compact Single-File `skills/plan-roadmap/SKILL.md` Delegating Mechanics to `roadmap.py`
- **Choice:** Keep `skills/plan-roadmap/SKILL.md` concise (~120–160 lines, comparable to `configure-models/SKILL.md`), referencing `python3 <skill-dir>/scripts/roadmap.py` for all YAML mutations, deterministic `ROADMAP.md` rendering, and strict validation, and `python3 <apply-flow-skill-dir>/scripts/decisions.py add --general ... --validate` for strategic Tier 0 decisions.
- **Rationale:** Minimizes Surface 1 token overhead while keeping every safety gate explicit and anchorable for Phase 3's benchmark checks.

### D2. Conditional `plan-waves` Roadmap Hooks With Zero Overhead When Absent
- **Choice:** Add a concise optional Roadmap Integration bullet in `skills/plan-waves/SKILL.md` Tier 1 (if `openspec/roadmap/roadmap.yaml` exists and the epic promotes an `RE-*` item, run `roadmap.py epic link <RE-ID> --change <epic>` + `roadmap.py validate --strict`) and Tier 2 epic archival (if `openspec/roadmap/roadmap.yaml` exists, run `roadmap.py epic complete --change <epic>` + `roadmap.py validate --strict`; silent no-op if absent or unlinked).
- **Rationale:** Preserves 100% backward compatibility and zero noise for projects without a roadmap while keeping linked roadmaps automatically synchronized.

### D3. Wire `skills/plan-roadmap/scripts` Into Release & CI Unit Test Discovery
- **Choice:** Add `_run_unittest_suite(root, "skills/plan-roadmap/scripts")` in `scripts/release.py`, add `python3 -m unittest discover -s skills/plan-roadmap/scripts -p 'test_*.py' -v` in `.github/workflows/release.yml`, and update `tests/test_release.py` fixture + workflow assertions accordingly.
- **Rationale:** Ensures `test_roadmap.py` runs as a first-class gate in both local releases and GitHub Actions CI.

## Risks / Trade-offs

- **Token delta in `skills/plan-waves/SKILL.md`** -> Mitigation: Keep the optional roadmap hooks to 2–3 concise lines so `plan-waves` stays well within compact Surface 1 budgets before Phase 3 refreshes the 4-skill baseline.
