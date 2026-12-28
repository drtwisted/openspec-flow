---
id: D-004
title: Use dedicated benchmark anchor group and two-phase Wave 2 decomposition
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails
created_at: 2026-12-28T14:47:12Z
---

## Choice
Add dedicated subagent_role_instructions_and_manual_guardrails anchor group (33 total checks) with strip-mutation tests and split Wave 2 into Phase 1 (apply-flow + README) and Phase 2 (benchmarks + plugin sync)

## Why
Isolates Wave 2 structural invariants cleanly in token_benchmark.py and keeps skill integration separately verifiable from benchmark baseline refresh and multi-harness manifest sync
