# Proposal

## Why

Once Wave 1 delivers structured preset, sparse-override mutation, dry-run preview, and layer-attribution commands in `skills/apply-wave/scripts/model_policy.py`, users still need an intuitive, harness-agnostic interactive skill (`configure-models`) to discover, inspect, set up, fine-tune, and reset their global and per-project model routing without memorizing CLI flags or YAML structure—while keeping `apply-wave` lightweight, multi-harness packaging valid, and token benchmarks green.

## What Changes

- Create the new `configure-models` skill under `skills/configure-models/`:
  - `skills/configure-models/SKILL.md`: Compact, token-efficient interactive wizard invoking sibling `skills/apply-wave/scripts/model_policy.py` with native interactive gate prompting (and plain-text fallback) for:
    - Effective routing dashboard with layer attribution (`default` vs. `global` vs. `project`) and live-enum / abstract-tier fallback dry-run simulation.
    - Guided first-time setup and named preset selection (`economy`, `balanced`, `quality`) mapped to live available models.
    - Band-by-band fine-tuning (`prefer`, `fallback`, `requires_confirmation`, `retry_escalation`, `exclude_patterns`) across global (`~/.config/openspec-flow/model-policy.yaml`) and sparse project overrides (`openspec/model-policy.yaml`), plus clean override unset/reset.
    - Multi-harness guidance contrasting Antigravity live Gemini `Model (Effort)` enums against Claude Code / OpenCode / Codex abstract fallback tiers (`flash_lite`, `flash`, `pro`, `inherit`).
    - Explicit safety and git discipline: strict verifier-floor guardrails, dry-run preview before writes, and leaving `openspec/model-policy.yaml` uncommitted by default unless the user explicitly approves a commit.
  - `skills/configure-models/agents/openai.yaml`: Codex/OpenAI skill interface metadata matching `plan-waves` and `apply-wave`.
- Cross-link `configure-models` concisely from `skills/apply-wave/SKILL.md` first-run onboarding and update `README.md` (and `agent-plugin.json` metadata if appropriate) while keeping `apply-wave`'s lightweight first-run flow intact.
- Update durable OpenSpec specs (`wave-execution-autonomy`, `token-footprint-benchmarking`) and refresh `tests/token_benchmark.py` (new `configure-models` Effectiveness-First anchors), `tests/test_token_benchmark.py` (strip tests), `docs/benchmarks/token-baseline.json`, and synced multi-harness plugin manifests (`sync_plugin.py`, `validate_plugin.py --strict`, `package_codex.py --check`).
- **Handoff Output:** Tier 2 investigation will decompose this wave into atomic proposal-only phase handoffs named `epic-3-configure-models-wave-2-phase-<P>-<phase-slug>`.

## Capabilities

### New Capabilities

<!-- None; implements `model-routing-configuration` delivered by parent epic and Wave 1's `model-policy-cli`. -->

### Modified Capabilities

- `wave-execution-autonomy`: Cross-link `configure-models` from `apply-wave` first-run onboarding as the dedicated customization path while preserving lightweight onboarding and Step 4's `openspec/model-policy.yaml` auto-commit denylist.
- `token-footprint-benchmarking`: Add Effectiveness-First structural anchors and strip tests for `skills/configure-models/SKILL.md` and refresh the committed 4-surface baseline snapshot (`docs/benchmarks/token-baseline.json`) for the 3-skill plugin layout.

## Impact

- **Parent Epic:** `openspec/changes/epic-3-configure-models/`
- **Depends on:** `epic-3-configure-models-wave-1-policy-cli-mutations`
- **Consumed by:** End users of `openspec-flow` across Antigravity, Claude Code, OpenCode, and Codex
- **Downstream code targets (executed in Tier 3 phases):** `skills/configure-models/SKILL.md`, `skills/configure-models/agents/openai.yaml`, `skills/apply-wave/SKILL.md`, `README.md`, `agent-plugin.json` (plus synced target manifests), `openspec/specs/{wave-execution-autonomy,token-footprint-benchmarking}/spec.md`, `tests/token_benchmark.py`, `tests/test_token_benchmark.py`, and `docs/benchmarks/token-baseline.json`.
- **Open Questions to Investigate (in Tier 2 `openspec-explore`):**
  1. What exact interactive wizard flow and native-picker branching structure should `skills/configure-models/SKILL.md` use so common actions (apply preset, tune a single band, add/reset sparse project override, simulate fallback) complete in minimal turns?
  2. How should `skills/configure-models/SKILL.md` detect and communicate harness capabilities (exact live Gemini `Model (Effort)` enum vs. abstract fallback tiers across Claude Code, OpenCode, Codex, and Workspace/Enterprise accounts)?
  3. What exact concise onboarding cross-link wording should be added to `skills/apply-wave/SKILL.md` (and whether `agent-plugin.json` description/keywords should mention `configure-models`) while staying within `apply-wave` token tolerances?
  4. Which Effectiveness-First structural anchors and strip tests should `tests/token_benchmark.py` and `tests/test_token_benchmark.py` enforce for `skills/configure-models/SKILL.md` (e.g., sibling `model_policy.py` invocation, dry-run preview, verifier floor guardrail, sparse override guidance, no-auto-commit discipline)?
