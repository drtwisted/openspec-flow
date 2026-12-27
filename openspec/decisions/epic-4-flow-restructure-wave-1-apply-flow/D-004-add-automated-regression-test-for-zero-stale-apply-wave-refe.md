---
id: D-004
title: Add automated regression test for zero stale apply-wave references
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-4-flow-restructure-wave-1-apply-flow
created_at: 2026-12-27T10:22:32Z
---

## Choice
Add a regression test in tests/test_token_benchmark.py asserting zero stale apply-wave references across active skills/, scripts/, README.md, agent-plugin.json, and generated manifests (excluding historical archive/decisions).

## Why
Prevents future edits or manifest syncs from accidentally reintroducing obsolete apply-wave paths.
