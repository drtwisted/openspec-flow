---
id: D-004
title: Token benchmark anchors and 3-skill baseline refresh
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-3-configure-models-wave-2-configure-models-skill
created_at: 2026-12-24T08:22:07Z
---

## Choice
Add 5 Effectiveness-First structural anchors and strip tests for configure-models in tests/token_benchmark.py and tests/test_token_benchmark.py, and refresh docs/benchmarks/token-baseline.json

## Why
Protects configure-models safety and clarity invariants against future regressions on par with apply-wave and plan-waves.
