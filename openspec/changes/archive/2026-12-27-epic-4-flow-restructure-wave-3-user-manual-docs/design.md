# Design: Wave 3 — `flow-config.yaml` & `apply-flow` User's Manual Step

## Context

See `proposal.md` — Why, and parent epic `openspec/changes/epic-4-flow-restructure/design.md` (decisions D3–D4).

Wave 1 established `skills/apply-flow/` (`decisions.py`, `model_policy.py`), and Wave 2 delivered Tier 0 `skills/plan-roadmap/` (`roadmap.py`). Because `scripts/release.py` and `.github/workflows/release.yml` already discover all `test_*.py` suites in `skills/apply-flow/scripts`, adding `flow_config.py` and `test_flow_config.py` under `skills/apply-flow/scripts/` automatically includes them in release and CI verification.

## Goals / Non-Goals

**Goals:**
- Deliver a self-contained, zero-dependency Python 3 CLI `skills/apply-flow/scripts/flow_config.py` + `test_flow_config.py` implementing layered `flow-config.yaml` (`version: 1`, 6-field `docs:` schema) and deterministic brownfield/greenfield docs discovery (`detect-docs`).
- Cleanly renumber `skills/apply-flow/SKILL.md` to Steps 0–5: insert Step 2 (User's Manual Sync with first-run greenfield/brownfield adoption, `internal-only` pre-classification & auto-skip, and policy-routed `writer_band` subagent), extend Step 3 (Combined Independent Verifier with `Manual:` audit & `internal-only` sanity check), and update Step 4 (Archive & Sync) and Step 5 (Commit Plan Gate denylisting `openspec/flow-config.yaml` and `template_path`, allowing routine `manual_dir` topic pages).
- Synchronize `skills/plan-waves/SKILL.md` Tier 3 diagram, `README.md`, `tests/token_benchmark.py` anchors/strip tests, `docs/benchmarks/token-baseline.json`, and all four multi-harness plugin manifests.

**Non-Goals:**
- Merging `model-policy.yaml` into `flow-config.yaml` in this epic.
- Modifying `skills/configure-models/SKILL.md` (stays model-only).
- Adding native harness shell hooks or a separate second documentation verifier subagent.

## Decisions

### D1. Six-Field `docs:` Schema in Layered `flow-config.yaml`
- **Choice:** Canonical `flow-config.yaml` (`version: 1`) defines:
  ```yaml
  version: 1
  docs:
    capture: ask                        # implicit | ask | off
    manual_dir: docs/manual             # safe relative repo path
    template_path: openspec/docs-template.md
    index_file: INDEX.md                # filename relative to manual_dir
    exclude_internal: true              # boolean
    writer_band: routine                # mechanical | routine | complex | complex_high
  ```
  Precedence: `built-in defaults < ~/.config/openspec-flow/flow-config.yaml < sparse openspec/flow-config.yaml < explicit session override (--override-capture)`.
- **Rationale:** Covers every Step 2 knob cleanly while keeping top-level sections namespaced for future consolidation seams.
- **Alternatives Considered:**
  - *4-field schema hardcoding `INDEX.md` and `routine`:* Less flexible for custom doc sites or high-complexity technical manuals.

### D2. Brownfield Auto-Detection & Greenfield Starter Template in One Picker Turn
- **Choice:** `flow_config.py detect-docs [--write-template <path>] [--json]` scans the repository for existing user-facing docs (`docs/` excluding `docs/benchmarks/`, `documentation/`, `manual/`, `wiki/`, `mkdocs.yml`, `docusaurus.config.*`, `.vitepress`, `book.toml`, `README.md`). If existing manual/guide Markdown pages are found, it classifies as `brownfield`, infers `manual_dir`, `index_file`, and heading conventions; otherwise it classifies as `greenfield` recommending `docs/manual/` + `INDEX.md` + `openspec/docs-template.md` with a 6-section starter (`Overview`, `Usage`, `Configuration`, `Examples`, `Troubleshooting`, `See Also`). Step 2 renders the summary and confirms in a single native picker turn before persisting `openspec/flow-config.yaml` and `template_path`.
- **Rationale:** Smoothly adapts to established documentation trees without mistaking `docs/benchmarks/` for a user manual.
- **Alternatives Considered:**
  - *Always prompt manually from scratch:* Adds avoidable setup friction on brownfield repositories.

### D3. Pre-Classify and Auto-Skip `internal-only` Changes Under `docs.capture: ask`
- **Choice:** In Step 2, whenever `capture` is `implicit` or `ask`, inspect the implemented diff and OpenSpec artifacts first. When `exclude_internal: true` and the change is strictly `internal-only` (internal refactors, test-only changes, benchmark/CI maintenance with zero user-facing CLI/API/UX changes), auto-skip Step 2 silently and record an `unattended` (`actor: agent`, `stage: implementation`) decision citing the rationale. Under `ask`, prompt the user via native picker ONLY when the change is `user-facing` (or ambiguous). Record any explicit session override (`implicit`/`off`) as `attended` (`actor: human`, `stage: implementation`). Step 3's independent verifier sanity-checks every `internal-only` skip.
- **Rationale:** Eliminates prompt fatigue on internal phases while retaining independent verification guardrails against missed user-facing documentation.
- **Alternatives Considered:**
  - *Always prompt under `ask` even for `internal-only` changes:* Interrupts routine test/refactor phases unnecessarily.

### D4. Clean Steps 0–5 Renumbering, Self-Contained `flow_config.py`, Model-Only `configure-models`
- **Choice:** Renumber `skills/apply-flow/SKILL.md` cleanly to Steps 0–5 (Step 0 Resolve/Plan, Step 1 Implement, Step 2 User's Manual Sync, Step 3 Combined Independent Verifier, Step 4 Archive & Sync, Step 5 Commit Plan Gate), keep `skills/apply-flow/scripts/flow_config.py` fully self-contained stdlib Python 3 (zero shared helper imports), and keep `skills/configure-models/SKILL.md` model-only.
- **Rationale:** Clean permanent step numbering across docs/specs/anchors, zero cross-script import fragility, and focused skill boundaries.
- **Alternatives Considered:**
  - *Step 1.5 numbering + shared `_yaml_mini.py`:* Leaves awkward fractional numbering and couples standalone scripts.

### D5. Atomic Phase Decomposition (`epic-4-flow-restructure-wave-3`)
- **Choice:** Split Wave 3 into three sequential, independently verifiable Tier 3 phases carrying `epic-4-flow-restructure-wave-3` verbatim:
  1. `epic-4-flow-restructure-wave-3-phase-1-flow-config-cli-and-tests`: Implement self-contained stdlib `skills/apply-flow/scripts/flow_config.py` (layered YAML engine, 6-field `docs:` schema, `show`/`resolve`/`init`/`set`/`unset`/`reset`/`validate`/`detect-docs`, path-traversal & band validation) and comprehensive tests in `skills/apply-flow/scripts/test_flow_config.py`.
  2. `epic-4-flow-restructure-wave-3-phase-2-apply-flow-user-manual-step`: Update `skills/apply-flow/SKILL.md` to Steps 0–5 (inserting Step 2 User's Manual Sync, Step 3 combined `Manual:` verifier audit, Step 4 Archive/Sync, Step 5 `flow-config.yaml`/template denylist + routine `manual_dir` auto-commit allowance), synchronize `skills/plan-waves/SKILL.md` Tier 3 summary, and update `README.md`.
  3. `epic-4-flow-restructure-wave-3-phase-3-benchmarks-and-plugin-sync`: Update `tests/token_benchmark.py` and `tests/test_token_benchmark.py` for Steps 0–5 and `flow-config`/User's Manual anchors + strip tests, refresh `docs/benchmarks/token-baseline.json`, sync & strictly validate all 4 target manifests (`sync_plugin.py`, `validate_plugin.py --strict`, `package_codex.py --check`), and verify all unit/benchmark suites exit 0.
- **Rationale:** Isolates stdlib CLI & tests, skill workflow renumbering/authoring, and benchmark/manifest verification into clean atomic increments.

## Risks / Trade-offs

- **Surface 1 & Surface 3/4 token benchmark updates for Steps 0–5** -> Mitigation: Keep Step 2 prose compact by delegating config layering, validation, and brownfield detection to `flow_config.py`, then update Surface 3/4 section matchers (`Step 2` -> `Step 3`, `Step 4` -> `Step 5`) and refresh `docs/benchmarks/token-baseline.json` cleanly in Phase 3.
- **Path traversal in custom `manual_dir` / `template_path` / `index_file`** -> Mitigation: `flow_config.py` rejects absolute paths, `..` traversal segments, and empty strings before writing any YAML file, tested explicitly in `test_flow_config.py`.
