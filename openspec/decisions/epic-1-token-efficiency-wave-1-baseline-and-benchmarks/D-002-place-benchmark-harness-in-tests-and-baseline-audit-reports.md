---
id: D-002
title: Place benchmark harness in tests/ and baseline audit reports in docs/benchmarks/
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-1-token-efficiency-wave-1-baseline-and-benchmarks
created_at: 2026-12-16T19:37:16Z
---

## Choice
Store tests/token_benchmark.py and tests/test_token_benchmark.py under tests/, and commit docs/benchmarks/token-baseline.json and docs/benchmarks/token-audit.md under docs/benchmarks/

## Why
Both tests/ and docs/ are already excluded by CODEX_EXCLUDED_TOP_LEVEL in package_codex.py and skipped by validate_plugin.py, keeping dev tooling out of distributed plugin bundles and working natively with unittest discovery
