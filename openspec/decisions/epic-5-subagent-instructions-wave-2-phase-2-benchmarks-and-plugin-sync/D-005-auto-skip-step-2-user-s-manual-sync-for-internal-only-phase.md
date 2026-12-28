---
id: D-005
title: Auto-skip Step 2 User's Manual Sync for internal-only Phase 2
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-5-subagent-instructions-wave-2-phase-2-benchmarks-and-plugin-sync
created_at: 2026-12-28T16:59:35Z
---

## Choice
Skip Step 2 User's Manual Sync (internal-only)

## Why
docs.exclude_internal is true and Phase 2 modifies only tests/token_benchmark.py, tests/test_token_benchmark.py, and docs/benchmarks/token-baseline.json (plus onboarding openspec/model-policy.yaml) with zero user-facing CLI, API, workflow, or config changes.
