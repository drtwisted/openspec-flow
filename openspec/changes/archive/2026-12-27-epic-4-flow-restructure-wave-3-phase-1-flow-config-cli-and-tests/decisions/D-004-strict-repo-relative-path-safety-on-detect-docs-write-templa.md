---
id: D-004
title: Strict repo-relative path safety on detect-docs --write-template
mode: unattended
actor: agent
stage: implementation
status: active
scope: change:epic-4-flow-restructure-wave-3-phase-1-flow-config-cli-and-tests
created_at: 2026-12-27T13:04:16Z
---

## Choice
Validate --write-template with the same relative path validator as docs.template_path and verify resolved destination stays inside repo_root before atomic write.

## Why
Prevents directory traversal or accidental writes outside the repository when generating starter templates.
