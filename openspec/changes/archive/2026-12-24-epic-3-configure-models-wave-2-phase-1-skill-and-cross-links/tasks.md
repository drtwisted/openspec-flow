# Tasks

## 1. Author `configure-models` Skill and OpenAI Interface Metadata

- [x] 1.1 Create `skills/configure-models/SKILL.md` implementing sibling `model_policy.py` CLI discovery + hard stop, multi-harness live-enum vs. abstract-tier guidance, Status-First Dashboard + 4-action Hub + Direct-Intent Shortcut, mandatory `--dry-run` preview + interactive prompting/non-echo, strict `verifier` floor + `ceiling` guardrails, sparse project override/reset workflows, and no-auto-commit project-policy git discipline
- [x] 1.2 Create `skills/configure-models/agents/openai.yaml` matching the interface metadata schema used by `skills/plan-waves/agents/openai.yaml` and `skills/apply-wave/agents/openai.yaml`

## 2. Cross-Links and Metadata Updates

- [x] 2.1 Add a concise 1-line cross-link to `configure-models` inside the `First-run onboarding gate` bullet in `skills/apply-wave/SKILL.md` without weakening any existing structural anchor
- [x] 2.2 Update `README.md` (`Included Skills` and installation/copy instructions) and `agent-plugin.json` (`description` and `"model-routing"` keyword) to document `configure-models`

## 3. Phase Verification

- [x] 3.1 Verify `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s tests -p 'test_*.py' -v`, and `openspec validate epic-3-configure-models-wave-2-phase-1-skill-and-cross-links --strict` all pass cleanly (noting `sync_plugin.py` manifest parity and `token-baseline.json` refresh run in Phase 2)
