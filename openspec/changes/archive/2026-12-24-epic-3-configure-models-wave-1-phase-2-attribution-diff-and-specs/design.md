# Design: Wave 1 Phase 2 — Layer Attribution, Policy Diff & Full Verification

## Context

See parent Wave 1 [design.md](file:///Users/shyguy/playground/openspec-flow/openspec/changes/epic-3-configure-models-wave-1-policy-cli-mutations/design.md) and Phase 2 [proposal.md](file:///Users/shyguy/playground/openspec-flow/openspec/changes/epic-3-configure-models-wave-1-phase-2-attribution-diff-and-specs/proposal.md).

Phase 1 delivered the `PRESETS` catalog, canonical full/sparse `render_policy_yaml`, and strictly validated `presets`, `init --preset`/`--dry-run`, `set`, `unset`, and `reset` CLI commands in `skills/apply-wave/scripts/model_policy.py`. Phase 2 adds deterministic per-field layer provenance (`default` / `global` / `project`), `show --layers`, and the non-mutating `diff` / resolution-simulation subcommand, completing Wave 1 with full unit-test and multi-harness plugin verification.

## Goals / Non-Goals

**Goals:**
- Track exact per-field layer provenance (`"default" | "global" | "project"`) and parsed per-layer dicts (`global_layer`, `project_layer`) inside `EffectivePolicy` via `load_effective_policy`.
- Add `--layers` to `show` (rendering per-field layer provenance in text and adding `provenance` in JSON) while preserving 100% identical output when `--layers` is omitted.
- Implement `diff [--available <csv>] [--allow-orchestrator] [--json]` showing every field where `global`, `project`, or `effective` differs from `DEFAULT_POLICY`, alongside a non-mutating `simulation` preview comparing exact live-enum resolution (`--available`) against pure abstract-tier fallback resolution (`available=[]`).
- Add comprehensive `unittest` coverage in `skills/apply-wave/scripts/test_model_policy.py` and verify the entire repository test, benchmark, and multi-harness plugin validation suites pass.

**Non-Goals:**
- Authoring `skills/configure-models/SKILL.md`, `apply-wave` cross-links, or `tests/token_benchmark.py` changes (Wave 2).

## Implementation Approach

### 1. Per-Field Provenance in `EffectivePolicy`
- Extend `EffectivePolicy` dataclass with backward-compatible defaults:
  - `provenance: dict[str, str] = field(default_factory=dict)`
  - `global_layer: dict[str, Any] | None = None`
  - `project_layer: dict[str, Any] | None = None`
- Define ordered canonical tracked keys (`_iter_tracked_keys()`):
  - `exclude_patterns`
  - `retry_escalation.logic_gap_step_up_after`
  - `retry_escalation.mechanical_miss_step_up_after`
  - For each band in `BAND_ORDER`:
    - `bands.<band>.prefer`
    - `bands.<band>.fallback`
    - `bands.<band>.requires_confirmation`
- In `load_effective_policy`:
  - Initialize `provenance` with `"default"` for every tracked key.
  - When loading the global layer (`path == global_path`), store `global_layer = copy.deepcopy(layer_data)` and set `provenance[key] = "global"` for every tracked key explicitly present in `layer_data`.
  - When loading the project layer (`project_path is not None and path == project_path`), store `project_layer = copy.deepcopy(layer_data)` and set `provenance[key] = "project"` for every tracked key explicitly present in `layer_data`.
  - Note: provenance records which layer explicitly supplied a field (so if `global` sets `bands.complex.prefer` and `project` overrides only `bands.complex.prefer`, `bands.complex.prefer` has `"project"`, while `bands.complex.fallback` has `"global"` if set in global or `"default"` if omitted from both).

### 2. `show --layers`
- Add `--layers` flag to the `show` subparser (`action="store_true"`).
- When `--layers` is **False** (default): keep JSON payload and text output 100% identical to existing `show` contract.
- When `--layers` is **True**:
  - JSON payload adds:
    - Top-level `"provenance": dict(effective.provenance)`
    - Inside each `bands[band_name]`: `"field_layers": {"prefer": ..., "fallback": ..., "requires_confirmation": ...}`
  - Text output adds:
    - Layer tags next to `Retry escalation` and `Exclude patterns`
    - A `Layers (prefer/fallback/confirm)` column in the band table showing e.g. `project/global/default`.

### 3. `diff [--available <csv>] [--allow-orchestrator] [--json]`
- Purely read-only (never creates, writes, or deletes files).
- Fails fast with `PolicyError` if active policy files have validation errors.
- Computes `changes` list in canonical `_iter_tracked_keys()` order:
  - Include a tracked key whenever `global_val` is present and differs from `default_val`, OR `project_val` is present and differs from `default_val`, OR `effective_val != default_val`.
  - Each entry:
    ```json
    {
      "key": "bands.complex.prefer",
      "layer": "project",
      "default": ["Gemini Neon (Medium)"],
      "global": ["Gemini Helium (High)", "Gemini Hydrogen (High)", "Gemini Neon (Medium)"],
      "project": ["Gemini Neon (High)"],
      "effective": ["Gemini Neon (High)"]
    }
    ```
    (`global` / `project` are `None` when not explicitly set in that layer.)
- Computes `simulation` dict across all 6 bands:
  - `fallback_only`: for each band, `resolve_band(effective, band, available=[], allow_orchestrator=allow_orchestrator)` -> `{selected_model, source, requires_confirmation, next_band}`.
  - `live`: when `--available` is provided (non-empty), for each band `resolve_band(effective, band, available=available, allow_orchestrator=allow_orchestrator)`; when `--available` is omitted/empty, `live` is `None` (or equals fallback — keeping `live` as a 6-band map when `--available` is supplied and `null` when omitted makes it unambiguous whether live enums were provided!).
- Text rendering:
  - Header showing `Status`, `Active sources`, and number of differing fields (`No differences from built-in defaults.` when `changes` is empty).
  - Compact table of differing keys (`Key | Layer | Default | Effective`, showing global/project values clearly).
  - Simulation table showing `Band | Live (if --available) | Fallback | Confirm | Next`.

## Risks / Trade-offs

- **Backward compatibility of `show` without `--layers`:** Keep `show` without `--layers` byte-for-byte compatible so existing tests and `apply-wave` parsing never break.
- **Global layer explicitly setting same value as default:** `provenance` still reports `"global"` (accurate layer ownership for `show --layers`), while `diff` filters strictly to values differing from `DEFAULT_POLICY` so `init --global` (default balanced) cleanly reports `0` differences from built-in defaults!
