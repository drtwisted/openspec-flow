---
id: D-002
title: Enforce atomic playbook write ordering, conventional default paths, and missing-file recovery
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-6-configure-flow-wave-1-configure-flow-skill
created_at: 2026-12-28T19:14:49Z
---

## Choice
Preview Markdown + --dry-run set together; write confirmed playbook first then set --append and validate --all --strict; suggest openspec/instructions/<role>.md (project) or ~/.config/openspec-flow/instructions/<role>.md (global); offer create/remove recovery for missing files and reset/delete recovery for invalid YAML

## Why
Ensures validate --all --strict passes on the first run after adding file-backed instructions while providing safe, actionable recovery for broken configs or deleted playbooks.
