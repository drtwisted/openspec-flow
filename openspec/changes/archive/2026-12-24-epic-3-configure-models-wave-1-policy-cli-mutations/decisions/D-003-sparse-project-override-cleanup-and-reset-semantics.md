---
id: D-003
title: Sparse project override cleanup and reset semantics
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-3-configure-models-wave-1-policy-cli-mutations
created_at: 2026-12-24T07:45:58Z
---

## Choice
Auto-delete openspec/model-policy.yaml when unset removes the last override key or when reset --project runs; reset --global rewrites the chosen preset (default balanced) or deletes the global file with --delete

## Why
Keeps target repositories spotless with pure global inheritance whenever no project overrides remain active.
