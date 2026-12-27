---
id: D-003
title: Reuse find_stale_apply_wave_references helper for repo guard and synthetic regression test
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-4-flow-restructure-wave-1-phase-2-benchmarks-manifests-and-specs
created_at: 2026-12-27T10:51:20Z
---

## Choice
Define module-level find_stale_apply_wave_references(root) in tests/test_token_benchmark.py scanning active dirs/files case-insensitively while skipping __pycache__, binary files, and missing paths; exercise the same helper on both REPO_ROOT and a temp fixture with archive/decisions/pycache noise

## Why
Ensures the positive synthetic-failure test verifies the exact scanning and exclusion logic enforced against the repository without duplicating logic or risking drift
