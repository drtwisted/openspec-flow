---
id: D-004
title: Decompose subagent_role_instructions_and_manual_guardrails into 13 targeted sub-patterns
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-5-subagent-instructions-wave-2-phase-2-benchmarks-and-plugin-sync
created_at: 2026-12-28T16:58:27Z
---

## Choice
Add 13 targeted regex sub-patterns covering up-front flow_config.py resolve, all 4 role-instruction injection sites (Step 1 implementer, Step 2 doc_writer, Step 3 verifier, Step 3 fix-retry implementer), resolved_path handoff, gate precedence, Step 2 end-user-only manual boundary, Step 3 override context and leakage [GAP-k]/VERDICT: FAIL audit, and Step 5 subagents.*.files denylist, each paired with a shrinking strip-mutation test

## Why
Locks every Wave 2 Phase 1 invariant independently against compaction drift so removing any single clause fails --check even when Surface 1 token count shrinks
