# Design: Epic 4 — OpenSpec Flow Skill Restructure, Roadmap Planning & User's Manual Capture

## Context

See `proposal.md` — Why.

`openspec-flow` (`v0.2.1`) currently ships three multi-harness skills (`plan-waves`, `apply-wave`, `configure-models`) with zero-dependency Python 3 CLIs bundled in `skills/apply-wave/scripts/` (`decisions.py`, `model_policy.py`) and strict token-footprint/structural-anchor regression gates in `tests/token_benchmark.py`.

Repository constraints shaping this design:
- **Zero third-party Python dependencies:** All YAML parsing/serialization, roadmap state/graph validation, and flow-config layering must remain pure Python 3 stdlib (sharing or mirroring the minimal YAML engine in `model_policy.py`).
- **Multi-harness portability:** All four skills under `skills/` (`plan-roadmap`, `plan-waves`, `apply-flow`, `configure-models`) must remain harness-agnostic and pass `scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, and `scripts/package_codex.py --check` across `claude-code`, `opencode`, `codex`, and `antigravity`.
- **Single-file skill token efficiency:** Keep each `SKILL.md` concise by delegating deterministic YAML parsing, rendering, validation, and config layering to bundled Python CLIs, updating `tests/token_benchmark.py` anchors and `docs/benchmarks/token-baseline.json` deliberately per wave.
- **OpenSpec `config.yaml` isolation:** Never inject custom keys into `openspec/config.yaml` (owned by OpenSpec CLI); keep plugin-specific settings in sibling files under `openspec/` (`openspec/model-policy.yaml`, `openspec/flow-config.yaml`, `openspec/roadmap/`).

## Goals / Non-Goals

**Goals:**
- Generalize and cleanly rename `apply-wave` to `apply-flow` as the universal autonomous apply workflow for both wave phases and standalone OpenSpec changes.
- Deliver a Tier 0 `plan-roadmap` skill backed by a deterministic `roadmap.py` CLI (`openspec/roadmap/roadmap.yaml` + auto-rendered `ROADMAP.md`) with `M-*` milestones, `RE-*` roadmap epics, formal Parking Lot lifecycle, strict interlink/dependency validation, and `plan-waves` integration.
- Deliver a layered `flow-config.yaml` configuration system (`flow_config.py`, sibling to `model-policy.yaml`) and portable User's Manual workflow step (Step 2) inside `apply-flow` with greenfield/brownfield first-run template adoption, internal-only filtering, combined Step 3 independent verification, and Step 5 commit-footprint rules.

**Non-Goals:**
- Merging `model-policy.yaml` into `flow-config.yaml` during this epic (reserved as a future consolidation seam via namespaced sections in `flow-config.yaml`).
- Keeping a deprecated `apply-wave` shim or alias skill.
- Introducing native harness shell hooks (`PostToolUse` / `Stop`) or a separate second verifier subagent for documentation in this epic.
- Adding external Python dependencies or mutating `openspec/config.yaml`.

## Decisions

### D1. Clean Rename and Generalization: `apply-wave` -> `apply-flow`
- **Choice:** Cleanly rename `skills/apply-wave/` to `skills/apply-flow/` (relocating `decisions.py` and `model_policy.py` to `skills/apply-flow/scripts/`) without keeping a deprecated `apply-wave` alias, and make parent-wave resolution/ticking/archiving/chaining conditional on `<wave-prefix>-phase-<P>-*` changes.
- **Rationale:** Ties to the `openspec-flow` brand, remains distinct from plain `apply` and built-in `openspec-apply-change` across flat-namespace harnesses, reflects how users already run standalone changes through the skill, and avoids duplicating skill-discovery tokens.
- **Alternatives Considered:**
  - *Rename to plain `apply`:* Too generic across flat-namespace harnesses (`codex`, `antigravity`).
  - *Keep a deprecated `apply-wave` shim:* Doubles Surface 1 discovery footprint and introduces trigger ambiguity.

### D2. Deterministic Roadmap Storage (`roadmap.yaml` + Rendered `ROADMAP.md`) with `RE-*` IDs
- **Choice:** Add `skills/plan-roadmap/` + `skills/plan-roadmap/scripts/roadmap.py` managing canonical `openspec/roadmap/roadmap.yaml` and deterministically auto-rendered `openspec/roadmap/ROADMAP.md`. Use `M-*` for milestones (`planned`, `active`, `done`, `parked`; unparking supports returning to `planned` or `active`) and `RE-*` for roadmap epics (`untouched`, `active`, `done`, `parked`), linked via a `change` field to OpenSpec `epic-<E>-<short-name>` changes upon promotion.
- **Rationale:** Canonical YAML plus deterministic Markdown rendering guarantees zero parser fragility during atomic `park`/`unpark`/`move`/`link`/`complete` operations while keeping a clean human-readable `ROADMAP.md` (matching how `decisions.py` owns `INDEX.md`). Separate `RE-*` IDs prevent collisions with OpenSpec's globally sequential `epic-<E>-*` counter when backlog items are reordered or parked.
- **Alternatives Considered:**
  - *Single hand-edited `openspec/roadmap.md`:* Vulnerable to freeform prose edits breaking structured CLI mutations.
  - *Sharing `E-*` IDs across roadmap and OpenSpec epics:* Causes numbering drift/collisions when items are parked or reprioritized before promotion.

### D3. Layered `flow-config.yaml` Sibling to `model-policy.yaml`
- **Choice:** Introduce `flow-config.yaml` (`~/.config/openspec-flow/flow-config.yaml` global default < sparse `openspec/flow-config.yaml` project override < explicit session override, defaulting to `docs.capture: ask` when unconfigured), managed by `skills/apply-flow/scripts/flow_config.py` with namespaced top-level sections (`docs:` first) and the same Commit Plan denylist rules as `openspec/model-policy.yaml`.
- **Rationale:** Keeps standalone repositories without roadmaps fully supported, establishes a clean forward seam if `openspec-flow` later unifies configs under `flow-config.yaml`, and ensures project policy/template changes always receive explicit user commit approval.
- **Alternatives Considered:**
  - *Store `docs.capture` inside `roadmap.yaml`:* Fails for projects using `apply-flow` without a roadmap.
  - *Create a single-purpose `docs-policy.yaml`:* Encourages config sprawl as future workflow settings arrive.

### D4. Portable Workflow Step 2, First-Run Template Adoption, and Combined Step 3 Verifier
- **Choice:** Insert Step 2 (User's Manual Sync) inside `apply-flow` between implementation (Step 1) and independent verification (Step 3), using a policy-routed doc-writer subagent to update per-topic pages under a configurable `manual_dir` (skipping `internal-only` changes). On first run without a project template, detect greenfield vs. brownfield repos, propose an inferred or starter template via native picker, and save the agreed template + `openspec/flow-config.yaml`. Keep a single combined independent verifier at Step 3 auditing code, specs, decisions, AND manual accuracy (including sanity-checking `internal-only` skips). Allow routine `manual_dir` topic updates in Step 5 simple auto-commits while keeping `openspec/flow-config.yaml` and the template on the denylist.
- **Rationale:** Works identically across all 4 harnesses (unlike native shell hooks), gives the verifier direct ground-truth access to the code diff and test runs without paying for two independent verifier spawns, and smoothly adapts to existing repository documentation structures.
- **Alternatives Considered:**
  - *Native harness shell hooks:* Uneven harness support (Codex differs) and shell scripts cannot author coherent user documentation.
  - *Separate dedicated doc verifier subagent:* Doubles verifier spawn cost and complicates retry coordination for minimal factual gain over a unified verifier with a mandatory `Manual:` check line.
  - *Single monolithic `USER_MANUAL.md`:* Scales poorly as product capabilities grow.

### D5. Three-Wave Dependency-Ordered Decomposition
- **Choice:** Decompose `epic-4-flow-restructure` into 3 waves:
  1. `epic-4-flow-restructure-wave-1-apply-flow`: Rename `apply-wave` -> `apply-flow`, generalize standalone + wave-phase execution, relocate scripts, update `plan-waves`/`configure-models`/`README.md`/specs/benchmarks/manifests.
  2. `epic-4-flow-restructure-wave-2-plan-roadmap`: Implement `plan-roadmap` skill + `roadmap.py` CLI (`roadmap.yaml` + `ROADMAP.md`, Parking Lot, strict interlink/dependency validator, unit tests), integrate `plan-waves` Tier 1/2 link/complete hooks, update benchmarks/manifests.
  3. `epic-4-flow-restructure-wave-3-user-manual-docs`: Implement `flow_config.py` + `flow-config.yaml` layered schema, integrate `apply-flow` Step 2 (User's Manual + greenfield/brownfield template adoption), Step 3 unified verifier `Manual:` audit, and Step 5 commit footprint rules, plus unit tests, specs, benchmarks, and manifests.
- **Rationale:** Completing the `apply-flow` rename and script relocation in Wave 1 gives Waves 2 and 3 a stable target tree (`skills/apply-flow/scripts/`) with zero duplicate migration work.

## Wave Decomposition

```text
epic-4-flow-restructure
  |-- Wave 1: epic-4-flow-restructure-wave-1-apply-flow
  |     Scope: Clean rename apply-wave -> apply-flow, standalone + wave-phase
  |            generalization, relocate decisions.py & model_policy.py,
  |            update sibling skills, specs, token_benchmark & manifests
  |     Output phases: epic-4-flow-restructure-wave-1-phase-<P>-<slug>
  |
  v (Depends on Wave 1)
  |-- Wave 2: epic-4-flow-restructure-wave-2-plan-roadmap
  |     Scope: skills/plan-roadmap/ + roadmap.py CLI (roadmap.yaml + ROADMAP.md),
  |            M-* / RE-* state machines, Parking Lot park/unpark/move/replan,
  |            strict interlink & cycle validator, plan-waves integration
  |     Output phases: epic-4-flow-restructure-wave-2-phase-<P>-<slug>
  |
  |-- Wave 3: epic-4-flow-restructure-wave-3-user-manual-docs (Depends on Wave 1)
        Scope: flow-config.yaml + flow_config.py CLI, apply-flow Step 2 manual
               sync + greenfield/brownfield template adoption, Step 3 combined
               verifier Manual: audit, Step 5 commit footprint & benchmarks
        Output phases: epic-4-flow-restructure-wave-3-phase-<P>-<slug>
```

## Risks / Trade-offs

- **Breaking skill rename (`apply-wave` -> `apply-flow`)** -> Mitigation: Update every intra-repo reference, spec, test, manifest, and `README.md` atomically in Wave 1, verify strictly with `validate_plugin.py --strict`, `package_codex.py --check`, and `token_benchmark.py --check`, and document the breaking rename clearly for the next release (`CHANGELOG.md`).
- **Roadmap interlink drift (archived/deleted OpenSpec changes)** -> Mitigation: `roadmap.py validate --strict` cross-checks every `active` and `done` `RE-*` change link against `openspec/changes/` and `openspec/changes/archive/` and checks `ROADMAP.md` freshness so drift fails loudly.
- **YAML subset consistency across 3 CLIs (`model_policy.py`, `flow_config.py`, `roadmap.py`)** -> Mitigation: Wave 2/3 can extract or mirror a strictly tested stdlib YAML parser/serializer with round-trip unit tests and clear `file:line` error reporting.
- **Surface 1 token footprint growth from adding `plan-roadmap` and Step 2 docs capture** -> Mitigation: Delegate deterministic mechanics to `roadmap.py` and `flow_config.py`, keep `SKILL.md` prompts single-file and compact, add Effectiveness-First anchors for new invariants, and refresh `docs/benchmarks/token-baseline.json` deliberately in each wave.

## Deferred Open Questions

- **Assigned to Wave 1 (`epic-4-flow-restructure-wave-1-apply-flow`):**
  1. Exact Step 0, Step 3, and Step 4 conditional wording for standalone OpenSpec changes vs. wave phases (and whether standalone changes auto-proceed Step 0 when `isPlanningComplete: true` vs. incomplete).
  2. Exact frontmatter `description` triggers for `apply-flow` so it reliably supersedes `openspec-apply-change` without false-positive triggers on pure exploration.
  3. Exact spec migration strategy for existing `openspec/specs/` files that currently name `apply-wave` (`wave-execution-autonomy`, `wave-naming-convention`, `model-routing-configuration`, `model-policy-cli`, `token-footprint-benchmarking`).
- **Assigned to Wave 2 (`epic-4-flow-restructure-wave-2-plan-roadmap`):**
  1. Exact `openspec/roadmap/roadmap.yaml` schema fields (vision/non-goals, milestone fields, `RE-*` epic fields, `depends_on` references, `parking_lot` provenance fields).
  2. Exact `roadmap.py` subcommands, flags, JSON schemas, and `ROADMAP.md` rendered table/section layout.
  3. Exact rules for unparking an `active` milestone (or parking a milestone that contains `active` `RE-*` epics) and handling `depends_on` warnings vs. strict errors when a dependency is parked.
  4. Exact `plan-waves` Tier 1/2 integration touchpoints when a project has no `openspec/roadmap/roadmap.yaml` (silent no-op) vs. when one exists (auto-link/complete).
- **Assigned to Wave 3 (`epic-4-flow-restructure-wave-3-user-manual-docs`):**
  1. Exact `flow-config.yaml` schema (`version: 1`, `docs.capture`, `docs.manual_dir`, `docs.template_path`, `docs.exclude_internal`, `docs.writer_band`) and `flow_config.py` CLI subcommands (`show`, `init`, `set`, `unset`, `reset`, `resolve`, `validate`).
  2. Exact greenfield starter template structure and brownfield discovery heuristics (what existing doc paths/conventions to scan and how to summarize the proposed template concisely in a single picker turn).
  3. Exact Step 2 doc-writer subagent prompt contract, `internal-only` classification rubric, and Step 3 unified verifier `Manual:` PASS/FAIL `[GAP-k]` reporting format.
  4. Whether `apply-flow` renumbers steps cleanly to Steps 0-5 in Wave 3 (updating `wave-execution-autonomy` and `token_benchmark.py` anchors) or introduces Step 1.5, and whether `configure-models` should stay model-only or cross-link `flow_config.py`.
