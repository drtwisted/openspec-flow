---
id: D-001
title: Store subagent role instructions in layered flow-config.yaml
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-5-subagent-instructions
created_at: 2026-12-27T22:38:30Z
---

## Choice
Extend layered flow-config.yaml via flow_config.py (global < sparse project)

## Why
Reuses existing global/project layering, zero-dependency validation, and Step 5 Commit Plan denylist without adding a third config file or mixing prompts into model-policy.yaml
