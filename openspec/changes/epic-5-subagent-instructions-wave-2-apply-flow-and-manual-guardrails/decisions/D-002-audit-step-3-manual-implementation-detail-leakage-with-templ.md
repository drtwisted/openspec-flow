---
id: D-002
title: Audit Step 3 Manual implementation-detail leakage with template_path and doc_writer overrides
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-5-subagent-instructions-wave-2-apply-flow-and-manual-guardrails
created_at: 2026-12-28T14:47:12Z
---

## Choice
Permit end-user surface (CLI flags, user-edited config keys/files, public APIs, workflows, troubleshooting) while prohibiting internal modules/paths, private functions/classes, and code architecture unless explicitly permitted by template_path or resolved doc_writer instructions; flag unpermitted leakage as [GAP-k] FAIL

## Why
Gives Step 2 writers and Step 3 verifiers an unambiguous surface-vs-internals boundary while passing doc_writer override context to Step 3 so legitimate project overrides work cleanly
