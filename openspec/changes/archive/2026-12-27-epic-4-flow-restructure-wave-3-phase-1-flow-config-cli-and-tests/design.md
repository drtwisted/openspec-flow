# Design: Wave 3 Phase 1 — Self-Contained `flow_config.py` CLI & Unit Tests

## Context

See `proposal.md` — Why, and parent Wave 3 `openspec/changes/epic-4-flow-restructure-wave-3-user-manual-docs/design.md` (decisions D1–D5).

Phase 1 delivers the self-contained zero-dependency Python 3 CLI `skills/apply-flow/scripts/flow_config.py` and its unit/CLI test suite `skills/apply-flow/scripts/test_flow_config.py` before Phase 2 integrates Steps 0–5 into `skills/apply-flow/SKILL.md`.

## Goals / Non-Goals

**Goals:**
- Implement a self-contained stdlib YAML parser/serializer in `skills/apply-flow/scripts/flow_config.py` with `file:line` error reporting, atomic writes, and global/project layered merging (`default < ~/.config/openspec-flow/flow-config.yaml < sparse openspec/flow-config.yaml < --override-capture`).
- Enforce strict validation: `version: 1`, `docs.capture` in `("implicit", "ask", "off")`, `docs.writer_band` in `("mechanical", "routine", "complex", "complex_high")`, `docs.exclude_internal` boolean, safe relative paths (`manual_dir`, `template_path`, `index_file` — rejecting empty, absolute, `..` traversal, and `/` inside `index_file`), and no unknown keys.
- Implement `show [--layers]`, `resolve [--override-capture ...]`, `init --global|--project [--force] [--dry-run]`, `set --global|--project <key> <value> [--dry-run]`, `unset --global|--project <key> [--dry-run]` (auto-deleting empty sparse project file), `reset --global|--project [--delete] [--dry-run]`, `validate [--path <file> | --all] [--strict]`, and `detect-docs [--write-template <path>]`.
- Provide comprehensive unit & subprocess CLI tests in `skills/apply-flow/scripts/test_flow_config.py`.

**Non-Goals:**
- Editing `skills/apply-flow/SKILL.md`, `skills/plan-waves/SKILL.md`, `README.md`, or `tests/token_benchmark.py` (deferred to Phases 2 and 3).

## Decisions

### D1. Mirror `model_policy.py` UX & Strict Layered Semantics
- **Choice:** Support `--openspec-dir`, `--global-path` (optional override for clean isolated testing, plus `OPENSPEC_FLOW_CONFIG_GLOBAL` env var or `HOME` fallback), and `--json` flags across all subcommands; validate mutated layers and merged effective config strictly in memory before atomic write via temp file + `os.replace`.
- **Rationale:** Matches `model_policy.py` conventions so users and skills get consistent ergonomics and rock-solid test isolation.

### D2. Deterministic Brownfield vs. Greenfield `detect-docs` Classification
- **Choice:** `detect-docs` resolves repo root (`openspec_dir.parent`), scans candidate directories (`docs/`, `documentation/`, `manual/`, `wiki/`) ignoring `docs/benchmarks/` and hidden dirs (except detecting static-site markers `.vitepress`, `mkdocs.yml`, `docusaurus.config.*`, `book.toml`), inspects any Markdown files found to infer `manual_dir`, `index_file` (e.g., existing `INDEX.md`, `README.md`, or `index.md` inside that dir), and common H2 headings, and falls back to greenfield (`docs/manual`, `INDEX.md`, `openspec/docs-template.md`, 6-section starter: `Overview`, `Usage`, `Configuration`, `Examples`, `Troubleshooting`, `See Also`). Never writes files unless `--write-template <path>` is explicitly passed.
- **Rationale:** Gives Step 2 a deterministic, testable discovery engine without ad-hoc bash probing in prompts.

## Risks / Trade-offs

- **Empty `docs/` directory or `docs/benchmarks/` only** -> Mitigation: Explicitly skip `docs/benchmarks/` and only classify as `brownfield` when at least one non-benchmark Markdown manual/guide file or static-site docs config exists; cover explicitly in `test_flow_config.py`.
