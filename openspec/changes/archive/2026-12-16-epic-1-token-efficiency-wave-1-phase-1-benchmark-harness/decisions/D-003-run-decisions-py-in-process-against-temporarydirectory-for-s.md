---
id: D-003
title: Run decisions.py in-process against TemporaryDirectory for Surface 2
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-1-token-efficiency-wave-1-phase-1-benchmark-harness
created_at: 2026-12-16T19:47:06Z
---

## Choice
Import decisions.py via importlib and invoke decisions.main with --openspec-dir in a TemporaryDirectory while capturing stdout

## Why
Keeps Surface 2 N=5/20/50 benchmarks fast, deterministic, and isolated with zero timestamps or temp paths in emitted JSON
