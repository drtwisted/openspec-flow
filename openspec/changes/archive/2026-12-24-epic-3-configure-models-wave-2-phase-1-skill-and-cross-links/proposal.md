# Proposal

## Why

Wave 1 delivered the complete 9-command `skills/apply-wave/scripts/model_policy.py` CLI (`presets`, `init`, `set`, `unset`, `reset`, `validate`, `resolve`, `show --layers`, `diff`). Users now need the dedicated, harness-agnostic `configure-models` skill (`skills/configure-models/SKILL.md` + `agents/openai.yaml`) and concise cross-links in `apply-wave`, `README.md`, and `agent-plugin.json` so they can set up, inspect, simulate, fine-tune, and reset global and sparse project model-routing policies interactively.

## What Changes

- Create `skills/configure-models/SKILL.md` (single-file, compact, harness-agnostic interactive wizard):
  - Sibling discovery and invocation of `skills/apply-wave/scripts/model_policy.py` with immediate `HARD STOP` if `python3`/CLI cannot run or active YAML fails validation.
  - Status-First Dashboard (`show --layers` + `diff`) -> 4-action Interactive Hub (`ask_question` / `AskUserQuestion` / `question` / `request_user_input` with plain-text fallback and Non-Echo) plus Direct-Intent Shortcut for explicit user requests.
  - Mandatory `--dry-run` preview and explicit confirmation before every disk write (`init --preset`, `set`, `unset`, `reset`), followed by `validate --all --strict`.
  - Strict `verifier` flagship floor and `ceiling` (`requires_confirmation: true`) guardrails, sparse `openspec/model-policy.yaml` project override & clean reset workflows, multi-harness live-enum vs. abstract-tier fallback (`flash_lite`/`flash`/`pro`/`inherit`) guidance, and project-policy no-auto-commit git discipline.
- Create `skills/configure-models/agents/openai.yaml` matching `plan-waves` and `apply-wave` Codex/OpenAI interface metadata.
- Add a concise 1-line cross-link to `configure-models` inside `skills/apply-wave/SKILL.md`'s first-run onboarding bullet without disturbing existing anchors or Surface 1 budgets.
- Update `README.md` (`Included Skills` and installation/manual copy instructions) and `agent-plugin.json` (`description` and `keywords`).

## Capabilities

### New Capabilities

<!-- None; implements Wave 2 skill and cross-link slice of `model-routing-configuration`. -->

### Modified Capabilities

- `wave-execution-autonomy`: Cross-link `configure-models` from `apply-wave` first-run onboarding as the dedicated customization path while preserving lightweight onboarding and Step 4's project-policy denylist.

## Impact

- **Parent Wave:** `openspec/changes/epic-3-configure-models-wave-2-configure-models-skill/`
- **Depends on:** None (Wave 1 is archived and live)
- **Consumed by:** `epic-3-configure-models-wave-2-phase-2-benchmarks-and-plugin-sync`
- **Target files:** `skills/configure-models/SKILL.md`, `skills/configure-models/agents/openai.yaml`, `skills/apply-wave/SKILL.md`, `README.md`, `agent-plugin.json`, and `openspec/specs/wave-execution-autonomy/spec.md` (via Phase 1 archive sync).
