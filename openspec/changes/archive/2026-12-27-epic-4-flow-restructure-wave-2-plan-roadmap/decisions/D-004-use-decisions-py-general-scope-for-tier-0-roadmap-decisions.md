---
id: D-004
title: Use decisions.py general scope for Tier 0 roadmap decisions and structured ROADMAP.md tables
mode: attended
actor: human
stage: explore
status: active
scope: change:epic-4-flow-restructure-wave-2-plan-roadmap
created_at: 2026-12-27T11:05:11Z
---

## Choice
Record strategic Tier 0 roadmap decisions via existing decisions.py --general (openspec/decisions/_general/) and render ROADMAP.md with Vision/Non-Goals, Milestone summary table, per-milestone RE-* tables (status, linked epic-<E>-*, depends_on), Parking Lot provenance table, and Parking Log history.

## Why
Reuses existing strictly validated decisions.py storage without schema churn and produces a deterministic, scannable human-readable roadmap.
