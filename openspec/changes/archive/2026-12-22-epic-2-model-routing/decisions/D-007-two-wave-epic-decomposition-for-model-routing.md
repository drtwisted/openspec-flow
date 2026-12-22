---
id: D-007
title: Two-wave epic decomposition for model routing
mode: unattended
actor: agent
stage: planning
status: active
scope: change:epic-2-model-routing
created_at: 2026-12-22T09:39:32Z
---

## Choice
Split epic-2-model-routing into Wave 1 (policy YAML schema + model_policy.py CLI + tests) and Wave 2 (apply-wave/plan-waves integration, onboarding UX, specs, benchmarks)

## Why
Separates deterministic stdlib schema/resolver tooling from skill prompt, onboarding gate, and benchmark integration so Wave 2 builds on a tested CLI contract
