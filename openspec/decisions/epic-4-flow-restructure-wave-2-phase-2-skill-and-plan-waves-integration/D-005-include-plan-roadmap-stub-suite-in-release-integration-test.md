---
id: D-005
title: Include plan-roadmap stub suite in release integration test fixture
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-4-flow-restructure-wave-2-phase-2-skill-and-plan-waves-integration
created_at: 2026-12-27T11:26:11Z
---

## Choice
Add skills/plan-roadmap/SKILL.md and test_pr_smoke.py to _create_temp_plugin_repo and assert skills/plan-roadmap/scripts in workflow invariants in tests/test_release.py.

## Why
Mirrors the apply-flow stub pattern so scripts/release.py and .github/workflows/release.yml parity are verified end-to-end.
