# Design: Wave 1 Phase 2 — Live-Enum/Fallback Resolver & Show/Resolve CLI

## Context

Phase 1 delivered the built-in 6-band schema, strict stdlib YAML subset parser, layered per-field merge (`load_effective_policy`), and `init`/`validate` CLI commands in `skills/apply-wave/scripts/model_policy.py`. Phase 2 builds the deterministic live-enum + abstract-tier resolution engine, adds `resolve` and `show` subcommands, expands unit/subprocess test coverage in `skills/apply-wave/scripts/test_model_policy.py`, and verifies multi-harness plugin packaging.

## Architecture & Module Contracts

### 1. Live-Enum Parsing & Exclusion Filtering
- `parse_available_models(raw: str | None) -> list[str]`: splits comma-separated `--available` input, strips surrounding whitespace per entry, drops empty items, preserves order while deduplicating.
- `is_model_excluded(model_name: str, exclude_patterns: list[str], allow_orchestrator: bool = False) -> bool`: compiles each regex in `exclude_patterns` and checks `re.search(pattern, model_name)`. When `allow_orchestrator=True`, patterns matching `"Orchestrator"` (case-insensitive, e.g., `r"^Orchestrator\b"` or `re.search(pattern, "Orchestrator", re.IGNORECASE)`) are bypassed while non-orchestrator user exclusion patterns still apply.

### 2. Band Resolution Engine (`resolve_band`)
- Signature: `resolve_band(effective: EffectivePolicy, band: str, available: list[str] | None = None, allow_orchestrator: bool = False) -> dict[str, Any]`
- Validates `band in BAND_ORDER` (raises `PolicyError` naming valid bands otherwise) and raises `PolicyError` if `effective.errors` is non-empty (so malformed user configs fail loudly rather than silently routing).
- Computes allowed exact candidates from `available`: entries in `available` not excluded by `is_model_excluded(...)` (excluding abstract tier literals? Wait: exact matching checks `model in allowed_available_set` for each `model` in `band_cfg["prefer"]`; abstract tiers only match if literally listed in `prefer`, otherwise non-matching `available` like `"inherit,flash_lite,flash,pro"` naturally yields no match in `prefer` and falls back to `band_cfg["fallback"]` with `source: "fallback"`!).
- Iterates `band_cfg["prefer"]` in order: first entry present in `allowed_available_set` returns `selected_model = entry`, `source = "exact"`.
- If none match (or `available` is empty/None), returns `selected_model = band_cfg["fallback"]`, `source = "fallback"`.
- Returned dict fields:
  - `band`: str
  - `selected_model`: str
  - `source`: `"exact"` | `"fallback"`
  - `requires_confirmation`: bool
  - `next_band`: `BAND_NEXT[band]` (`str | None`)
  - `fallback`: str
  - `prefer`: list[str]
  - `configured`: bool (`effective.configured`)
  - `sources`: list[str] (`[str(p) for p in effective.active_sources]`)

### 3. CLI Subcommands (`resolve` and `show`)
- **`resolve`** (`resolve --band <name> [--available <csv>] [--allow-orchestrator]` + common `--openspec-dir`, `--json`):
  - Text output (single compact line):
    `<band>: <selected_model> (source=<exact|fallback>, confirm=<true|false>, next=<next_band|none>)`
  - `--json` output: the resolved dict above.
  - Exits `1` via `PolicyError` on invalid band name or invalid active policy files.
- **`show`** (`show [--available <csv>] [--allow-orchestrator]` + common `--openspec-dir`, `--json`):
  - Loads `effective = load_effective_policy(openspec_dir)` (raises `PolicyError` if `effective.errors` is non-empty).
  - Resolves every band in `BAND_ORDER` against parsed `--available`.
  - JSON payload:
    - `configured`: bool
    - `sources`: list[str] (active files on disk)
    - `global_path`: str
    - `project_path`: str | None
    - `exclude_patterns`: list[str]
    - `retry_escalation`: dict[str, int]
    - `bands`: dict[str, dict[str, Any]] (mapping each band in `BAND_ORDER` to its resolved entry: `selected_model`, `source`, `prefer`, `fallback`, `requires_confirmation`, `next_band`)
  - Compact human/Markdown text output:
    - Header showing `Status: configured` (or `unconfigured (built-in defaults preview)`), `Active sources:` (or `none`), `Global path: <path>`, `Project path: <path|none>`, `Retry escalation: logic_gap=<N>, mechanical_miss=<M>`, `Exclude patterns: <csv>`
    - Compact Markdown table with columns `Band | Selected | Source | Confirm | Next | Fallback` covering all 6 bands in `BAND_ORDER`.

## Verification Plan
- `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`
- `python3 scripts/sync_plugin.py --root .`
- `python3 scripts/validate_plugin.py --root . --strict`
- `python3 scripts/package_codex.py --root . --check`
