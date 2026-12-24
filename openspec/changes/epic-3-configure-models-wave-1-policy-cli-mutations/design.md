# Design: Wave 1 — Policy CLI Mutations, Presets, Sparse Overrides & Attribution

## Context

See parent epic [design.md](file:///Users/shyguy/playground/openspec-flow/openspec/changes/epic-3-configure-models/design.md) and Wave 1 [proposal.md](file:///Users/shyguy/playground/openspec-flow/openspec/changes/epic-3-configure-models-wave-1-policy-cli-mutations/proposal.md).

`skills/apply-wave/scripts/model_policy.py` currently implements:
- `SCHEMA_VERSION = 1`, `BAND_ORDER`, `BAND_NEXT`, `DEFAULT_POLICY`
- Strict 2-space stdlib YAML subset parser (`parse_policy_yaml`), layer & merged validators (`validate_policy_layer`, `validate_merged_policy`), per-field merge (`merge_policies`), atomic writes (`atomic_write_text`), live-enum resolution (`resolve_band`), and 4 CLI commands (`init`, `validate`, `resolve`, `show`).

Wave 1 extends `model_policy.py` in place so Wave 2's `configure-models` skill (and direct CLI users) can inspect presets, apply presets, make validated per-field or sparse-project edits, reset layers cleanly, preview changes with `--dry-run`, and inspect layer provenance (`default` vs. `global` vs. `project`) without third-party dependencies or breaking existing contracts.

## Goals / Non-Goals

**Goals:**
- Keep 100% backward compatibility with existing `init`, `validate`, `resolve`, and `show` invocations and JSON/text payloads (additive fields only when new flags such as `--layers` are used, or additive non-breaking metadata where safe).
- Guarantee strict pre-write validation: every mutating command (`init`, `set`, `unset`, `reset`) validates both the rendered YAML file (round-trip parse + `validate_policy_layer`) AND the resulting merged effective policy (`validate_merged_policy`) before calling `atomic_write_text` or deleting a file.
- Keep sparse project overrides (`openspec/model-policy.yaml`) minimal (`version: 1` plus only explicitly overridden keys) and auto-delete the file when empty after `unset` or `reset --project`.
- Keep all code pure Python 3 stdlib with deterministic output and thorough `unittest` coverage.

**Non-Goals:**
- Preserving arbitrary hand-written inline comments inside a file modified via `set`/`unset` (canonical commented rendering is used instead, with `--dry-run` preview available beforehand).
- Implementing the `skills/configure-models/SKILL.md` wizard, `apply-wave` cross-links, or `tests/token_benchmark.py` updates (all belong to Wave 2).

## Decisions

### D1. Built-In Preset Definitions (`economy`, `balanced`, `quality`)
- **Choice:** Define `PRESETS` with three profiles, all keeping `exclude_patterns: [r"^Orchestrator\b"]`, `verifier: {prefer: ["Gemini Neon (High)"], fallback: "inherit", requires_confirmation: false}`, and `ceiling: {prefer: ["Gemini Neon (XHigh)", "Gemini Carbon (High)", "Gemini Carbon (Medium)"], fallback: "pro", requires_confirmation: true}`:
  - `balanced` (identical to `DEFAULT_POLICY`):
    - `mechanical`: `["Gemini Helium (Medium)", "Gemini Hydrogen (Medium)"]` | `flash_lite` | `confirm: false`
    - `routine`: `["Gemini Helium (High)", "Gemini Hydrogen (High)"]` | `flash` | `confirm: false`
    - `complex`: `["Gemini Neon (Medium)"]` | `pro` | `confirm: false`
    - `complex_high`: `["Gemini Neon (High)"]` | `pro` | `confirm: false`
    - `retry_escalation`: `logic_gap_step_up_after: 1`, `mechanical_miss_step_up_after: 2`
  - `economy`:
    - `mechanical`: `["Gemini Helium (Medium)", "Gemini Hydrogen (Medium)"]` | `flash_lite` | `confirm: false`
    - `routine`: `["Gemini Helium (Medium)", "Gemini Hydrogen (Medium)"]` | `flash_lite` | `confirm: false`
    - `complex`: `["Gemini Helium (High)", "Gemini Hydrogen (High)", "Gemini Neon (Medium)"]` | `flash` | `confirm: false`
    - `complex_high`: `["Gemini Neon (Medium)", "Gemini Neon (High)"]` | `pro` | `confirm: false`
    - `retry_escalation`: `logic_gap_step_up_after: 1`, `mechanical_miss_step_up_after: 2`
  - `quality`:
    - `mechanical`: `["Gemini Helium (High)", "Gemini Hydrogen (High)"]` | `flash` | `confirm: false`
    - `routine`: `["Gemini Neon (Medium)", "Gemini Helium (High)", "Gemini Hydrogen (High)"]` | `pro` | `confirm: false`
    - `complex`: `["Gemini Neon (High)", "Gemini Neon (Medium)"]` | `pro` | `confirm: false`
    - `complex_high`: `["Gemini Neon (High)"]` | `pro` | `confirm: false`
    - `retry_escalation`: `logic_gap_step_up_after: 1`, `mechanical_miss_step_up_after: 1`
- **Rationale:** Gives users clear Economy / Balanced / Quality operating points while guaranteeing that no preset weakens the Step 2 verifier floor or disables the ceiling confirmation stop.
- **Alternatives Considered:**
  - *Making `economy` gate `complex_high` with `requires_confirmation: true`:* Adds mid-wave confirmation stops; users wanting stricter gates can toggle `set --global bands.complex_high.requires_confirmation true` directly.
  - *Adding a 4th `strict-confirm` preset:* Unnecessary proliferation when `requires_confirmation` is one `set` command away.

### D2. CLI Subcommand Taxonomy & Dry-Run Contract
- **Choice:** Expose the following additive CLI surface alongside existing `validate` and `resolve`:
  - `presets [--available <csv>] [--allow-orchestrator] [--json]`
  - `init [--global | --project] [--preset <name>] [--force] [--dry-run] [--json]` (default scope `--global`, default preset `balanced`)
  - `set (--global | --project) <key> <value...> [--append | --remove] [--dry-run] [--json]`
  - `unset (--global | --project) <key> [--dry-run] [--json]`
  - `reset (--global | --project) [--preset <name>] [--delete] [--dry-run] [--json]`
  - `show [--available <csv>] [--allow-orchestrator] [--layers] [--json]`
  - `diff [--available <csv>] [--allow-orchestrator] [--json]`
- **Rationale:** Keeps every write operation explicitly scoped (`--global` vs. `--project`), dry-runnable (`--dry-run`), and machine-readable (`--json`) for `configure-models`, while keeping `show` and `init` backward-compatible for `apply-wave` and existing tests.
- **Alternatives Considered:**
  - *Separate `preset list|apply` subcommand:* Splits initialization across two verbs (`init` vs `preset apply`).
  - *Omitting `diff`:* Forces users/skills to mentally diff full `show --layers` tables when reviewing overrides.

### D3. Canonical Full & Sparse YAML Serialization and Cleanup Lifecycle
- **Choice:** Add `render_policy_yaml(data, *, sparse=False, preset_name=None)` that serializes any valid full or partial policy dict into strict 2-space YAML matching `parse_policy_yaml` rules (double-quoted strings with standard escapes, ordered `BAND_ORDER` keys, `version: 1` header).
  - For `--project` mutations (`set --project` when `openspec/model-policy.yaml` does not exist): start from `{"version": SCHEMA_VERSION}` so only explicitly set keys are written.
  - For `--global` mutations (`set --global` when `~/.config/openspec-flow/model-policy.yaml` does not exist): start from a copy of `DEFAULT_POLICY` so global remains a clear full baseline, OR start sparse? Wait: starting from `DEFAULT_POLICY` for `--global` ensures `~/.config/openspec-flow/model-policy.yaml` is always a readable, self-contained baseline (consistent with `init --global`), whereas `--project` is always sparse so it inherits global updates dynamically.
  - On `unset`: prune empty parent maps (`bands.<band>`, `bands`, `retry_escalation`). If a `--project` file has no keys left besides `version`, delete `openspec/model-policy.yaml` cleanly (returning `deleted: true`, `action: "deleted"`). If a `--global` file has no keys left besides `version`, delete it or report an error? Deleting it cleanly (same invariant: no empty stub files left on disk, reverting cleanly to built-in defaults) keeps `validate --strict` happy because a version-only file is effectively unconfigured!
  - On `reset --project`: reject `--preset` if someone passes it without intending to write a full project copy? Even cleaner: `reset --project` deletes `openspec/model-policy.yaml` cleanly (no-op with `deleted: false` if already absent), rejecting `--preset` with a clear hint to use `init --project --preset <name> --force` if they explicitly want a full project preset; `reset --global` rewrites `~/.config/openspec-flow/model-policy.yaml` to `--preset` (default `balanced`), or deletes the global file when `--delete` is passed (rejecting `--delete` combined with `--preset`).
- **Rationale:** Guarantees that sparse project files never silently shadow global defaults, no inert empty stub files ever remain on disk, and every written file passes `parse_policy_yaml` + `validate_policy_layer` + `validate_merged_policy` in-process before hitting disk.
- **Alternatives Considered:**
  - *Leaving `version: 1` stub on final `unset`:* Leaves an untracked no-op file inside `openspec/` that looks configured (`configured: true`) while overriding nothing.

### D4. Key-Path Grammar and Typed Value Parsing
- **Choice:** Support explicit dotted key paths validated against the schema:
  - Leaf keys for `set` and `unset`:
    - `bands.<band>.prefer` -> list of non-empty strings (multiple positional `<value...>` args; single comma-separated string split only if 1 arg contains `,`? Wait: exact model names never contain commas, e.g. `"Gemini Neon (High)"`, so supporting multiple positional args `"Model A" "Model B"` AND single comma-separated string `"Model A,Model B"` makes both shell and skill calls effortless; reject empty items). Default mode replaces the list; `--append` appends unique entries preserving order (reading effective base list if key isn't yet present in target layer so `--append`/`--remove` on a sparse project override works intuitively!); `--remove` removes matching entries and fails cleanly if the resulting `prefer` list would be empty.
    - `bands.<band>.fallback` -> single scalar in `VALID_FALLBACKS` (`flash_lite`, `flash`, `pro`, `inherit`).
    - `bands.<band>.requires_confirmation` -> single boolean (`true`/`false`, case-insensitive).
    - `retry_escalation.logic_gap_step_up_after` / `retry_escalation.mechanical_miss_step_up_after` -> single integer `>= 1`.
    - `exclude_patterns` -> list of valid regex strings (`replace` default, `--append`, `--remove`; empty list `[]` allowed via `--clear` or removing last item so users can clear exclusions if desired, wait: let's support `--remove` down to `[]` for `exclude_patterns` since `validate_policy_layer` already allows empty `exclude_patterns: []`, and reject `--append`/`--remove` on scalar keys!).
  - Section keys for `unset` only:
    - `bands.<band>`, `bands`, `retry_escalation`, `exclude_patterns`.
- **Rationale:** Covers 100% of schema keys with zero ambiguity, intuitive sparse-override `--append`/`--remove` behavior, and strict rejection of malformed values or verifier-floor downgrades before writing.

### D5. Layer Attribution Data Model (`EffectivePolicy.provenance`)
- **Choice:** Extend `load_effective_policy` to record a deterministic per-field provenance map (`"default" | "global" | "project"`) alongside per-layer parsed dicts (`global_layer`, `project_layer`) as fields on `EffectivePolicy`:
  - Keys tracked: `exclude_patterns`, `retry_escalation.logic_gap_step_up_after`, `retry_escalation.mechanical_miss_step_up_after`, and `bands.<band>.{prefer,fallback,requires_confirmation}` for all 6 bands.
  - `show --layers` adds a `Source Layer` / `Attribution` column (in text) and `provenance` object (in JSON) without changing default `show` output when `--layers` is omitted.
  - `diff [--available <csv>] [--allow-orchestrator]` inspects `DEFAULT_POLICY` vs `global_layer` vs `project_layer` vs `effective`, emits every differing key with `{default, global, project, effective, layer}`, and includes a `simulation` block showing resolved models for all 6 bands under both `--available` (when supplied) and pure abstract fallback tiers (`available=[]`).
- **Rationale:** Reuses the single authoritative `load_effective_policy` path so attribution and diffing can never drift from actual merge semantics.

### D6. Atomic Phase Decomposition
Decompose Wave 1 into 2 sequential, independently testable Tier 3 phases:

```text
epic-3-configure-models-wave-1-policy-cli-mutations
  |-- Phase 1: epic-3-configure-models-wave-1-phase-1-presets-and-mutations
  |     Scope: PRESETS catalog (economy/balanced/quality), render_policy_yaml
  |            (full + sparse), presets & init --preset [--dry-run], set/unset/reset
  |            with dotted paths, --append/--remove, empty-project auto-delete,
  |            pre-write strict validation, and unit tests
  |
  v (Depends on Phase 1)
  |-- Phase 2: epic-3-configure-models-wave-1-phase-2-attribution-diff-and-specs
        Scope: EffectivePolicy provenance tracking, show --layers, diff with
               live-enum & fallback simulation, attribution/diff/compat unit tests,
               model-policy-cli spec verification, and plugin sync/validation checks
```

## Risks / Trade-offs

- **Sparse `--append`/`--remove` semantics on an unset project key:** If `openspec/model-policy.yaml` does not yet define `bands.routine.prefer` and a user runs `set --project bands.routine.prefer "Gemini Neon (Medium)" --append`, seeding the starting list from the lower layers (global < defaults) before appending produces the exact intuitive result (`[Helium High, Hydrogen High, Neon Medium]`) while keeping the project file sparse (writing only `bands.routine.prefer`). -> **Mitigation:** Document and unit-test this exact behavior in Phase 1.
- **Backward compatibility with existing `test_model_policy.py`:** Existing unit tests assert exact `show`/`init`/`resolve`/`validate` output shapes. -> **Mitigation:** Keep default `show` (without `--layers`) and `init` (without `--preset`/`--dry-run`) behavior 100% compatible, and run the entire existing `test_model_policy.py` suite unchanged alongside new tests.
