# Design: Epic 3 — Interactive Model-Routing Configuration (`configure-models`)

## Context

See `proposal.md` — Why.

`openspec-flow` currently ships two multi-harness skills (`plan-waves`, `apply-wave`) and two zero-dependency Python 3 stdlib scripts inside `skills/apply-wave/scripts/` (`decisions.py`, `model_policy.py`). `epic-2-model-routing` established the layered YAML schema (`version: 1`), per-field merge semantics (`built-in defaults < ~/.config/openspec-flow/model-policy.yaml < openspec/model-policy.yaml`), strict verifier-floor invariants, and read/init/validate/resolve commands in `model_policy.py`.

Repository constraints shaping this design:
- **Zero third-party Python dependencies:** All YAML parsing, canonical serialization, preset seeding, and validation must remain pure Python 3 stdlib.
- **Multi-harness portability:** Skills under `skills/<name>/` (with `SKILL.md` and `agents/openai.yaml`) must pass `scripts/sync_plugin.py`, `scripts/validate_plugin.py --strict`, and `scripts/package_codex.py --check` across Antigravity, Claude Code, OpenCode, and Codex.
- **Token-efficiency & Effectiveness-First guardrails:** `tests/token_benchmark.py` auto-discovers every `skills/*/SKILL.md` for Surface 1 measurement and checks mandatory safety/clarity anchors. Offloading YAML mutation, sparse serialization, preset catalogs, and layer-attribution logic into `model_policy.py` keeps `skills/configure-models/SKILL.md` concise and deterministic.

## Goals / Non-Goals

**Goals:**
- Provide a dedicated, discoverable `configure-models` skill (`skills/configure-models/`) for interactive global and per-project model-routing setup, preset application, band-by-band fine-tuning, sparse project override management/reset, layer inspection, and dry-run simulation.
- Extend `skills/apply-wave/scripts/model_policy.py` in place with structured mutation, preset, sparse-override, reset, dry-run, and layer-attribution commands while preserving 100% backward compatibility with existing `init`, `show`, `resolve`, and `validate` contracts.
- Enforce strict schema and `verifier`-floor validation prior to every atomic disk write.
- Preserve multi-harness portability, `apply-wave`'s lightweight first-run onboarding, Step 4's project-policy git denylist, and refreshed `tests/token_benchmark.py` checks.

**Non-Goals:**
- Moving `model_policy.py` out of `skills/apply-wave/scripts/`.
- Introducing third-party YAML packages (e.g., PyYAML) or custom keys in `openspec/config.yaml`.
- Weakening the Step 2 `verifier` flagship floor (`Gemini Neon (High)` / `inherit` / `pro` minimum) or auto-committing `openspec/model-policy.yaml`.
- Building custom external preset registries or live billing/telemetry feedback loops in this epic.

## Decisions

### D1. Skill Name: `configure-models`
- **Choice:** Name the new skill `configure-models` (`skills/configure-models/SKILL.md` + `skills/configure-models/agents/openai.yaml`).
- **Rationale:** Matches the repository's 2-word verb-noun kebab-case naming pattern (`plan-waves`, `apply-wave`) while clearly signaling both first-time setup and ongoing fine-tuning.
- **Alternatives Considered:**
  - *`tune-models`:* Shorter, but under-signals initial global/project setup for first-time users.
  - *`setup-model-routing`:* Longer 3-word slug that under-signals ongoing tuning and inspection.

### D2. Extend `skills/apply-wave/scripts/model_policy.py` In Place with Structured Mutations
- **Choice:** Keep `model_policy.py` in `skills/apply-wave/scripts/` (invoked via sibling discovery from `skills/configure-models/SKILL.md`, matching `plan-waves` -> `apply-wave/scripts/decisions.py`) and extend it with structured write, preset, sparse-override, reset, dry-run, and layer-attribution commands rather than having the skill hand-edit YAML directly.
- **Rationale:** Preserves backward compatibility with existing CLI paths and specs, keeps `skills/configure-models/SKILL.md` slim for Surface 1 token efficiency, guarantees strict 2-space YAML formatting and verifier-floor invariants before every atomic write, and makes sparse project overrides unit-testable.
- **Alternatives Considered:**
  - *Prompt-only direct YAML edits + `validate --strict`:* Bloats `SKILL.md` with YAML syntax rules and risks fragile hand-formatting or accidental full-file dumps when creating sparse project overrides.
  - *Move `model_policy.py` to a new shared directory:* Breaks existing documentation, external references, and `model-policy-cli` spec paths without functional gain.

### D3. Full Five-Workflow Interactive Scope
- **Choice:** Include all five user-selected workflows across Waves 1 and 2:
  1. Named presets (`economy`, `balanced`, `quality`) mapped to live available models.
  2. Band-by-band fine-tuning (`prefer`, `fallback`, `requires_confirmation`, `retry_escalation`, `exclude_patterns`).
  3. Sparse project override management (`openspec/model-policy.yaml` writing only explicitly overridden keys, plus selective unset and full reset/removal).
  4. Layer attribution (`default` vs. `global` vs. `project` provenance) and dry-run simulation (live-enum vs. abstract-tier fallback preview).
  5. Multi-harness guidance (Antigravity live Gemini `Model (Effort)` enums vs. Claude Code / OpenCode / Codex abstract tiers).
- **Rationale:** Covers the entire lifecycle of setting up, inspecting, customizing, and troubleshooting both global and repo-specific routing without leaving users stranded in raw YAML for common tasks.
- **Alternatives Considered:**
  - *Presets-only wizard:* Insufficient for power users wanting per-band confirmation gates, custom preference chains, or sparse project overrides.

### D4. Non-Intrusive `apply-wave` Cross-Link and Project-Policy Git Discipline
- **Choice:** Add a concise cross-link to `configure-models` inside `skills/apply-wave/SKILL.md`'s first-run onboarding note and `README.md`, keep `apply-wave`'s lightweight one-shot onboarding intact, and leave `openspec/model-policy.yaml` uncommitted by default when edited by `configure-models` (offering only explicit user-confirmed git actions if requested).
- **Rationale:** Maximizes discoverability while avoiding token bloat in `apply-wave` and upholding `apply-wave` Step 4's rule that `openspec/model-policy.yaml` never gets auto-committed silently.
- **Alternatives Considered:**
  - *Keep `apply-wave` completely untouched:* Users encountering first-run onboarding wouldn't discover `configure-models` for tuning or project overrides.
  - *Replace `apply-wave` inline onboarding with full delegation:* Adds unnecessary turn overhead for users happy with built-in defaults.

### D5. Two-Wave Dependency-Ordered Decomposition
- **Choice:** Decompose `epic-3-configure-models` into 2 sequential waves:
  1. `epic-3-configure-models-wave-1-policy-cli-mutations`: Preset catalog, structured `set`/`unset`/`reset` mutations, sparse project override YAML serializer, `--dry-run` preview, layer attribution/diff inspection, `model-policy-cli` spec delta, and full `unittest` suite.
  2. `epic-3-configure-models-wave-2-configure-models-skill`: `skills/configure-models/SKILL.md` + `agents/openai.yaml`, `apply-wave` onboarding cross-link & `README.md`, `wave-execution-autonomy` / `token-footprint-benchmarking` spec deltas, `tests/token_benchmark.py` anchors + strip tests + `docs/benchmarks/token-baseline.json` refresh, and multi-harness plugin sync/validation/packaging.
- **Rationale:** Mirrors the proven `epic-2-model-routing` cadence: Wave 2 authors a lean, exact skill prompt against a finalized, unit-tested CLI contract rather than guessing subcommand syntax up front.
- **Alternatives Considered:**
  - *Single monolithic wave:* Mixes CLI engine design with skill prompt ergonomics and benchmark tuning, creating large, coupled phases.

## Wave Decomposition

```text
epic-3-configure-models
  |-- Wave 1: epic-3-configure-models-wave-1-policy-cli-mutations
  |     Scope: model_policy.py presets, set/unset/reset, sparse project override
  |            serializer, --dry-run, layer attribution/diff, model-policy-cli
  |            spec delta, and unit tests
  |     Output phases: epic-3-configure-models-wave-1-phase-<P>-<slug>
  |
  v (Depends on Wave 1)
  |-- Wave 2: epic-3-configure-models-wave-2-configure-models-skill
        Scope: skills/configure-models/{SKILL.md,agents/openai.yaml},
               apply-wave & README cross-links, token_benchmark.py anchors &
               baseline refresh, multi-harness plugin sync/validation/packaging
        Output phases: epic-3-configure-models-wave-2-phase-<P>-<slug>
```

## Risks / Trade-offs

- **Canonical YAML rewrite vs. user comments:** Re-serializing a YAML file during `set`/`unset` drops arbitrary inline user comments in modified files unless preserved. -> **Mitigation:** Wave 1 designs a clean, well-commented canonical renderer for full policies and minimal self-documenting headers for sparse project overrides, plus `--dry-run` preview before overwriting so edits are transparent and deterministic.
- **Surface 1 token baseline shift:** Adding a 3rd skill under `skills/configure-models/SKILL.md` increases total `surface_1_skills` tokens measured by `tests/token_benchmark.py` (which auto-discovers `skills/*/SKILL.md`). -> **Mitigation:** Keep `SKILL.md` compact by delegating formatting/validation/presets to `model_policy.py`, add Effectiveness-First anchors for `configure-models`, and deliberately refresh `docs/benchmarks/token-baseline.json` in Wave 2 while preserving `apply-wave` and `plan-waves` within tolerance.
- **Cross-harness skill invocation differences:** Antigravity, Claude Code, OpenCode, and Codex differ in slash-command prefixes and live-model availability. -> **Mitigation:** Keep `skills/configure-models/SKILL.md` harness-agnostic (no single-harness tool lock-in), prefer native interactive pickers with plain-text fallback, and rely on `model_policy.py` live-enum + abstract-tier fallback contracts.

## Deferred Open Questions

- **Assigned to Wave 1 (`epic-3-configure-models-wave-1-policy-cli-mutations`):**
  1. Exact band mappings for the `economy`, `balanced`, and `quality` presets (keeping `verifier` flagship floor and `ceiling` confirmation invariants intact across all presets).
  2. Exact CLI subcommand taxonomy and flags (`presets` / `init --preset <name>` / `apply-preset`, `set`, `unset`, `reset`, `show --layers` vs. `diff`, `--dry-run`, `--global`/`--project`) and JSON schemas.
  3. Exact sparse project override lifecycle: when `unset` removes the last override key in `openspec/model-policy.yaml`, should the file be deleted cleanly (restoring pure global inheritance) or left as a minimal header, and how should `reset --project` behave?
  4. Exact `set` key-path grammar (e.g., `bands.complex.prefer`, `bands.ceiling.requires_confirmation`, `retry_escalation.logic_gap_step_up_after`, `exclude_patterns`) and list-mutation semantics (replace vs. append/remove).
- **Assigned to Wave 2 (`epic-3-configure-models-wave-2-configure-models-skill`):**
  1. Exact wizard menu structure and dependency-aware interactive picker flows in `skills/configure-models/SKILL.md` (status dashboard first -> goal selection -> scope selection -> dry-run preview -> apply).
  2. Exact multi-harness guidance phrasing for Antigravity live Gemini enums vs. Claude Code / OpenCode / Codex abstract fallback tiers.
  3. Exact `skills/apply-wave/SKILL.md` onboarding cross-link wording and `agent-plugin.json` description/keywords updates (staying strictly within Surface 1 budgets).
  4. Exact Effectiveness-First structural anchors and strip tests to add for `configure-models` in `tests/token_benchmark.py` and `tests/test_token_benchmark.py`.
