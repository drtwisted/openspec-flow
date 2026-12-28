# Design

## Context

`openspec-flow` (`epic-4-flow-restructure`) introduced `flow-config.yaml` (`~/.config/openspec-flow/flow-config.yaml` global default < sparse `openspec/flow-config.yaml` project override) managed by zero-dependency `skills/apply-flow/scripts/flow_config.py`, and inserted Step 2 (User's Manual Sync) into `skills/apply-flow/SKILL.md` ahead of Step 3 (Combined Independent Verification).

Today, `apply-flow` spawns `self` subagents across three distinct roles—**`implementer`** (Step 1 and Step 3 fix retries), **`doc_writer`** (Step 2), and **`verifier`** (Step 3)—with no declarative way to attach optional user-global or project-specific additional instructions per role. Additionally, Step 2, Step 3, and `flow_config.py detect-docs` templates do not yet enforce the expectation that a User's Manual should describe the **end-user experience only** and exclude internal implementation details by default.

## Goals / Non-Goals

**Goals:**
- Provide optional, layered additional instructions for canonical spawned subagent roles (`all`, `implementer`, `doc_writer`, `verifier`) inside existing `flow-config.yaml` via `flow_config.py` (Python 3 stdlib only).
- Support both inline text entries and optional file references, composing global and sparse project layers additively so project rules augment rather than erase global guardrails.
- Wire resolved role instructions cleanly into `apply-flow` Steps 1, 2, and 3 (including Step 3 fix-retry `implementer`) without bloating skill prose or violating path-referenced handoff rules.
- Enforce the default **end-user-experience-only** (no internal implementation details) User's Manual standard across all three touchpoints: Step 2 `doc_writer` instructions, `detect-docs` starter templates, and Step 3 `verifier` `Manual:` audit (overridable via `doc_writer` instructions or `template_path`).
- Preserve multi-harness portability (`claude-code`, `opencode`, `codex`, `antigravity`), single-file skill compaction, and `tests/token_benchmark.py --check` invariants.

**Non-Goals:**
- Introducing a new interactive `configure-flow` skill (deferred; `flow_config.py` CLI establishes the clean seam).
- Adding arbitrary/unvalidated custom role names outside the canonical set (`all`, `implementer`, `doc_writer`, `verifier`).
- Mixing role prompt instructions into `model-policy.yaml` or introducing a third standalone config file.
- Adding third-party Python dependencies (e.g., PyYAML) or weakening any `apply-flow` safety gate via custom role instructions.

## Decisions

### Decision 1: Extend layered `flow-config.yaml` via `flow_config.py` (D-001)
- **Choice:** Add role-instruction configuration as a sibling top-level section in `flow-config.yaml` (`~/.config/openspec-flow/flow-config.yaml` < sparse `openspec/flow-config.yaml`), managed by `skills/apply-flow/scripts/flow_config.py`.
- **Rationale:** `flow-config.yaml` already owns workflow behavior outside model selection, has a zero-dependency strict 2-space YAML parser/serializer with `file:line` diagnostics, supports sparse project overrides, and is already protected by `apply-flow` Step 5's Commit Plan denylist.
- **Alternatives considered:**
  - *Extend `model-policy.yaml`*: Rejected because capability bands (`mechanical`..`ceiling`) do not map 1:1 to subagent roles (`implementer` spans four bands), and mixing prompt text into model-routing config muddies `configure-models`.
  - *Create a third standalone config file*: Rejected to avoid duplicating parser/CLI/denylist machinery and fragmenting user setup.

### Decision 2: Canonical roles, inline + file-ref format, and additive global->project composition (D-002)
- **Choice:** Restrict role keys to the canonical set (`all`, `implementer`, `doc_writer`, `verifier`), allow inline text entries and optional file references, and compose layers additively in deterministic order: global `all` -> project `all` -> global `<role>` -> project `<role>`.
- **Rationale:** Canonical role keys catch configuration typos immediately under `flow_config.py validate --strict`. Supporting both inline text and file references lets short rules live directly in YAML while longer team playbooks stay in versioned Markdown files passed by path (preserving token efficiency). Additive layering prevents a one-line project tweak from silently dropping global user guardrails.
- **Alternatives considered:**
  - *Inline strings only with project replacing global*: Rejected because longer guidelines become awkward in single-line YAML and replacing global silently drops user-wide conventions.
  - *Open/arbitrary role keys*: Rejected because typos (e.g. `verifer` or `doc-writer`) would silently never fire during `apply-flow`.

### Decision 3: Enforce end-user-only User's Manual default across all three touchpoints (D-003)
- **Choice:** Embed the default *"end-user experience only; no internal implementation details"* rule across (1) Step 2 `doc_writer` dispatch instructions in `skills/apply-flow/SKILL.md`, (2) `flow_config.py detect-docs` starter template (`render_manual_template`), and (3) Step 3 independent `verifier` `Manual:` audit (flagging leaked internal files/functions/classes/architecture as `[GAP-k]`), explicitly overridable via project `template_path` or `doc_writer` instructions.
- **Rationale:** Prompt guidance alone drifts without template reinforcement and independent verification; auditing in Step 3 closes the loop while `doc_writer` instructions / `template_path` provide a clean escape hatch for projects that intentionally document internals.
- **Alternatives considered:**
  - *Writer prompt + template only (no verifier check)*: Rejected because internal details frequently slip past doc writers when reading implementation diffs unless Step 3 explicitly audits for leakage.
  - *Explicit `docs.end_user_only` boolean config key*: Rejected as unnecessary schema surface since default behavior + `doc_writer`/`template_path` override already covers both cases cleanly.

### Decision 4: Two-wave dependency-ordered decomposition (D-004, D-005)
- **Choice:** Structure `epic-5-subagent-instructions` into two sequential Tier 2 waves:
  1. **`epic-5-subagent-instructions-wave-1-flow-config-and-template`**: Schema extension, YAML parser/serializer/validation updates, additive resolution & CLI mutation commands in `flow_config.py`, end-user-only starter template guidance in `detect-docs`, and comprehensive `test_flow_config.py` coverage.
  2. **`epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails`**: `apply-flow` Steps 1–3 role-instruction dispatch integration, Step 2 end-user-only writer default & Step 3 verifier `Manual:` leakage audit, `README.md`, `tests/token_benchmark.py` anchors + `test_token_benchmark.py` + `docs/benchmarks/token-baseline.json` refresh, and multi-harness plugin sync/validation.
- **Rationale:** Settling the `flow_config.py` JSON/CLI/schema contract in Wave 1 guarantees Wave 2's `apply-flow` prompt instructions and benchmark anchors reference exact, tested commands and flags with zero churn.
- **Alternatives considered:**
  - *3 waves adding a `configure-flow` skill*: Deferred to keep scope focused on the user's actual request while preserving a clean CLI seam for future expansion.

## Wave Decomposition

```text
epic-5-subagent-instructions
  |
  +--> Wave 1: epic-5-subagent-instructions-wave-1-flow-config-and-template
  |      Owns: flow-config.yaml schema v1 extension (canonical roles, inline + file refs,
  |            additive layering), flow_config.py CLI/validation/tests, detect-docs starter
  |            template end-user-only guidance, flow-config-and-user-manual delta spec.
  |      Handoff: epic-5-subagent-instructions-wave-1-phase-<P>-<phase-slug>
  |
  +--> Wave 2: epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails
         Depends on: Wave 1 (settled flow_config.py CLI & JSON output contract)
         Owns: apply-flow Steps 1-3 role-instruction injection, Step 2/3 end-user-only
               User's Manual guardrails & verifier [GAP-k] leakage audit, Step 5 denylist
               alignment (if needed for referenced files), README.md, token_benchmark.py
               anchors/baseline, multi-harness manifest sync & validation.
         Handoff: epic-5-subagent-instructions-wave-2-phase-<P>-<phase-slug>
```

## Risks / Trade-offs

- **Token footprint budget (`tests/token_benchmark.py --check`):** Adding role-instruction dispatch rules and User's Manual end-user-only wording to `skills/apply-flow/SKILL.md` increases Surface 1 size. *Mitigation:* Keep `apply-flow` single-file wording ultra-concise, pass configured file-referenced instructions by path (never pasting file contents into prompts), and update `tests/token_benchmark.py` anchors + `docs/benchmarks/token-baseline.json` intentionally in Wave 2.
- **Safety-gate precedence vs. user custom instructions:** User-configured role instructions (especially on `verifier` or `implementer`) must never silently weaken mandatory OpenSpec gates (`VERDICT: PASS` requirements, no `git commit` in Steps 1–3, strict decision validation). *Mitigation:* Wave 2 will explicitly state that additional role instructions augment task guidance without relaxing mandatory workflow gates.
- **Global vs. project file-reference path safety:** Project config (`openspec/flow-config.yaml`) must reject `..` traversal and absolute paths for repo-relative instruction files, whereas a user-global config (`~/.config/openspec-flow/flow-config.yaml`) may reference a file under `~/.config/openspec-flow/` or relative to the global config directory. *Mitigation:* Delegate exact path-resolution rules for global vs. project file references to Wave 1 Explore-First investigation.

## Open Questions (Deferred to Tier 2 Waves)

- **Wave 1 (`epic-5-subagent-instructions-wave-1-flow-config-and-template`):**
  1. Exact top-level YAML key name and per-role entry representation (e.g., `subagents:` vs `role_instructions:`, list of `{text: ...}` / `{file: ...}` vs `instructions:` + `files:` subkeys, and whether YAML block scalars or list items are supported).
  2. Exact path-safety and resolution rules for file references in global (`~/.config/openspec-flow/flow-config.yaml`) vs. project (`openspec/flow-config.yaml`) configs (e.g., missing file behavior: warning vs. strict validation error).
  3. Exact `flow_config.py` CLI contract for inspecting, resolving per role (`resolve --role <role>` or extending `resolve`), and mutating (`set`/`unset`/`append`/`remove`) role instructions.
  4. Exact end-user-only header/hint wording in `render_manual_template()` for both greenfield and brownfield templates.
- **Wave 2 (`epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails`):**
  1. Exact `apply-flow` dispatch call pattern (resolving once vs. per-role via `flow_config.py`, how inline text vs. file refs are handed to `implementer`/`doc_writer`/`verifier`, and gate-precedence wording).
  2. Exact Step 3 verifier `Manual:` leakage criteria (what counts as internal implementation detail vs. legitimate end-user CLI/config/API reference, and how an override in `doc_writer` instructions or `template_path` is recognized).
  3. Whether referenced project instruction files should be covered in Step 5's Commit Plan denylist alongside `openspec/flow-config.yaml` and `template_path`.
  4. Exact `tests/token_benchmark.py` Effectiveness-First anchors and baseline refresh.
