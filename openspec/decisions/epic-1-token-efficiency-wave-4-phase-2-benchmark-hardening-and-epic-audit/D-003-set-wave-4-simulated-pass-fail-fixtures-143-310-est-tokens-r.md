---
id: D-003
title: Set Wave 4 simulated PASS/FAIL fixtures (143/310 est_tokens, ratio 0.4613) and 16 structural anchors
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-1-token-efficiency-wave-4-phase-2-benchmark-hardening-and-epic-audit
created_at: 2026-12-21T10:35:53Z
---

## Choice
Implemented plain-key PASS (143 est_tokens, 405 B, 0 Markdown tables), structured [GAP-1]/[GAP-2] FAIL (310 est_tokens, 928 B), additive pass_to_fail_ratio (0.4613 <= 0.55), and 2 Wave 4 anchors (step_1_2_path_referenced_handoff, step_2_asymmetric_verifier_and_full_reverify) in tests/token_benchmark.py with matching asymmetry and negative-mutation tests in tests/test_token_benchmark.py.

## Why
Faithfully encodes Wave 4 Step 1/Step 2 contracts within the design targets (130-145 PASS, 290-335 FAIL, <=0.55 ratio) and prevents regression of path-referenced handoffs or full-suite re-verification.
