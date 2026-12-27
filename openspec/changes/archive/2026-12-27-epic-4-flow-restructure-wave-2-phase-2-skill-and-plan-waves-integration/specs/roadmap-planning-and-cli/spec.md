# Spec Delta

## ADDED Requirements

### Requirement: Tier 0 Plan-Roadmap Skill Workflow and Decision Discipline
The plugin SHALL ship `skills/plan-roadmap/SKILL.md` and `skills/plan-roadmap/agents/openai.yaml` as the portable Tier 0 roadmap planning and conversational replanning skill operating behind the Explore-First Gate, native interactive prompting with plain-text fallback, non-echo guardrails, `decisions.py --general` strategic decision tracking, `roadmap.py` CLI execution, mandatory Commit Plan approval, and broken-CLI hard stops.

#### Scenario: User plans or replans a roadmap through plan-roadmap
- **WHEN** a user invokes `plan-roadmap` to initialize a roadmap, inspect the Parking Lot, or reprioritize milestones and `RE-*` epics
- **THEN** the skill runs the Explore-First Gate, records strategic decisions via `decisions.py --general`, mutates and strictly validates `openspec/roadmap/` via `roadmap.py`, edits only under `openspec/`, and stops for explicit Commit Plan approval before any `git commit`
