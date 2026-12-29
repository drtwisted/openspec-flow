---
id: D-003
title: Auto-skip Step 2 User's Manual sync for internal-only Phase 2
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-6-configure-flow-wave-1-phase-2-benchmarks-and-plugin-sync
created_at: 2026-12-29T18:11:03Z
---

## Choice
Auto-skip Step 2 User's Manual sync without prompting

## Why
docs.exclude_internal is true and Phase 2 modifies only internal benchmark anchors/tests (tests/token_benchmark.py, tests/test_token_benchmark.py, docs/benchmarks/token-baseline.json) and synced plugin manifests with zero user-facing CLI, API, workflow, or config changes.
