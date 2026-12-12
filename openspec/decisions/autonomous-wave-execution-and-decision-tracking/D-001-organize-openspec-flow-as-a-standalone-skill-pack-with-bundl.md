---
id: D-001
title: Organize openspec-flow as a standalone skill pack with bundled decisions.py
mode: attended
actor: joint
stage: planning
status: active
scope: change:autonomous-wave-execution-and-decision-tracking
created_at: 2026-12-12T07:37:51Z
tags: architecture, packaging
---

## Choice
Place reusable skills at skills/executing-wave-phases/ and skills/planning-epic-waves/ with zero-dependency Python 3 scripts/decisions.py and test_decisions.py bundled inside executing-wave-phases

## Why
Keeps skills portable across arbitrary consumer repositories without build steps, external packages, or conflating repo deliverables with local .agents/ config

## Alternatives
Nesting under .agents/skills/ or shipping a compiled Rust binary outside the skill directory

## Impact
Consumer projects can copy or link skills/ directly and invoke scripts/decisions.py with standard Python 3
