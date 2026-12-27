---
id: D-004
title: User's Manual workflow step, combined verifier, and template adoption
mode: attended
actor: joint
stage: explore
status: active
scope: change:epic-4-flow-restructure
created_at: 2026-12-27T10:15:36Z
---

## Choice
Add a dedicated User's Manual sync step (Step 2) in apply-flow between implementation and verification supporting implicit/ask/off modes, per-topic configurable manual_dir, internal-only skip classification, and greenfield/brownfield first-run template adoption; keep a single combined independent verifier (Step 3) auditing code, specs, decisions, and manual accuracy (including sanity-checking internal-only skips).

## Why
Workflow-level integration works identically across all 4 harnesses, avoids double verifier token overhead while cross-checking docs against the actual diff and test runs, prevents doc churn on internal refactors, and adapts cleanly to existing repository documentation layouts.

## Alternatives
Native harness shell hooks; separate dedicated doc verifier subagent; single monolithic USER_MANUAL.md file.
