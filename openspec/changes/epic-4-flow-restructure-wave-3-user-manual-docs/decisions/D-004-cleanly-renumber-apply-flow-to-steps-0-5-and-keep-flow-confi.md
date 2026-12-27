---
id: D-004
title: Cleanly renumber apply-flow to Steps 0-5 and keep flow_config.py self-contained
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-4-flow-restructure-wave-3-user-manual-docs
created_at: 2026-12-27T12:08:38Z
---

## Choice
Renumber apply-flow cleanly to Steps 0-5 (Step 2 User's Manual Sync, Step 3 Combined Independent Verifier, Step 4 Archive & Sync, Step 5 Commit Plan Gate), keep skills/apply-flow/scripts/flow_config.py self-contained stdlib Python 3, and keep configure-models model-only.

## Why
Avoids permanent fractional Step 1.5 numbering, prevents cross-script import fragility, and keeps configure-models focused on model routing.
