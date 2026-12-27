---
id: D-005
title: Two-phase decomposition for Wave 1 apply-flow migration
mode: attended
actor: joint
stage: planning
status: active
scope: change:epic-4-flow-restructure-wave-1-apply-flow
created_at: 2026-12-27T10:22:33Z
---

## Choice
Decompose Wave 1 into two sequential phases: epic-4-flow-restructure-wave-1-phase-1-skill-rename-and-generalization (rename skills/apply-wave to skills/apply-flow, generalize standalone+phase steps, update sibling skills, release.py, tests/test_release.py, README, agent-plugin.json) and epic-4-flow-restructure-wave-1-phase-2-benchmarks-manifests-and-specs (migrate token_benchmark.py, add zero-stale-ref regression test, refresh baseline, sync/validate multi-harness manifests, and verify all 7 specs).

## Why
Separates skill/script relocation and workflow generalization from benchmark migration, manifest sync, and stale-reference verification so each phase is cohesive and independently testable.
