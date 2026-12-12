---
id: D-004
title: Enforce atomic writes and supersedes referential integrity in decisions.py
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:autonomous-wave-execution-and-decision-tracking
created_at: 2026-12-12T07:37:52Z
tags: implementation, reliability
---

## Choice
Use tempfile + fsync + os.replace for all decision and INDEX.md writes, keep filenames stable on update, remap supersedes links on promote, and block delete of referenced decisions unless --force is passed

## Why
Prevents partial writes or corrupted indexes, preserves stable links across edits, and guarantees validate --strict cannot be broken accidentally by delete or partial session promotion

## Alternatives
Direct write_text calls and unrestricted deletion without referential checks

## Impact
Covered by unit tests in skills/executing-wave-phases/scripts/test_decisions.py
