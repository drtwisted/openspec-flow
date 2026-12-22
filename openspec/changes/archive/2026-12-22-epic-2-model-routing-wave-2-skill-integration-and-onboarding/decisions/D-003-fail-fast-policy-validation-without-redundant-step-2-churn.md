---
id: D-003
title: Fail-fast policy validation without redundant Step 2 churn
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-2-model-routing-wave-2-skill-integration-and-onboarding
created_at: 2026-12-22T18:33:48Z
---

## Choice
Rely on fail-fast validation inside model_policy.py show/resolve in Step 0 and Pre-Step 1, running Step 2 model_policy.py validate --all --strict only if a policy file was modified in the phase

## Why
Catches malformed hand-edited YAML immediately with file:line diagnostics while preserving Surface 2 validation efficiency
