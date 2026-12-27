---
id: D-004
title: Auto-skip Step 2 User's Manual sync for internal-only Phase 3
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-4-flow-restructure-wave-3-phase-3-benchmarks-and-plugin-sync
created_at: 2026-12-27T13:46:33Z
---

## Choice
Auto-skip Step 2 User's Manual sync under capture=ask and exclude_internal=true without prompting or modifying manual_dir.

## Why
Phase 3 modifies only internal benchmark script/tests (tests/token_benchmark.py, tests/test_token_benchmark.py), docs/benchmarks/token-baseline.json, and Phase 3 OpenSpec artifacts with zero user-facing behavior changes.
