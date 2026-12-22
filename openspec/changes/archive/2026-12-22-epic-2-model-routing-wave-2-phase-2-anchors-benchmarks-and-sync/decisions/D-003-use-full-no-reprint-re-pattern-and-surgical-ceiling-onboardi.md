---
id: D-003
title: Use full _NO_REPRINT_RE pattern and surgical ceiling/onboarding strip mutations in test_token_benchmark.py
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-2-model-routing-wave-2-phase-2-anchors-benchmarks-and-sync
created_at: 2026-12-22T18:46:26Z
---

## Choice
Match tb._NO_REPRINT_RE.pattern in the step_4 no-reprint strip test and strip requires_confirmation: true surgically for the ceiling confirmation strip test

## Why
Phase 1 introduced 'without reprinting' in the onboarding gate (matched by _NO_REPRINT_RE), so stripping only the earlier subset left _NO_REPRINT_RE satisfied; surgical replacement of requires_confirmation: true avoids stripping the entire Model Tier Policy table row while still verifying the ceiling confirmation anchor fails.
