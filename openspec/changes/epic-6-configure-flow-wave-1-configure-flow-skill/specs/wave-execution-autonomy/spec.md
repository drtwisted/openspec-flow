# Spec Delta

## ADDED Requirements

### Requirement: Apply-Flow Flow Config Policy Cross-Link to Configure-Flow
`skills/apply-flow/SKILL.md` SHALL include a concise pointer to the `configure-flow` skill inside its **Flow Config Policy** section so users can interactively manage `docs:` settings, `detect-docs` starter templates, and `subagents:` role instructions/playbooks without adding extra runtime prompts or overhead to `apply-flow`.

#### Scenario: Apply-flow points users to configure-flow without extra runtime overhead
- **WHEN** an agent or user reads the Flow Config Policy section of `skills/apply-flow/SKILL.md`
- **THEN** it concisely points to `configure-flow` for interactive setup and fine-tuning of `~/.config/openspec-flow/flow-config.yaml` and `openspec/flow-config.yaml` without adding new runtime steps or subagent round-trips

### Requirement: Wave 1 Atomic Phase Decomposition for Configure-Flow Skill
Wave 1 (`epic-6-configure-flow-wave-1-configure-flow-skill`) SHALL decompose into two sequential, independently testable Tier 3 phases carrying the `epic-6-configure-flow-wave-1` prefix verbatim: `epic-6-configure-flow-wave-1-phase-1-skill-and-cross-links` and `epic-6-configure-flow-wave-1-phase-2-benchmarks-and-plugin-sync`.

#### Scenario: Wave 1 scaffolds two proposal-only phase handoffs
- **WHEN** Wave 1 Tier 2 planning completes
- **THEN** `epic-6-configure-flow-wave-1-phase-1-skill-and-cross-links` and `epic-6-configure-flow-wave-1-phase-2-benchmarks-and-plugin-sync` exist as proposal-only handoffs (`isPlanningComplete: false`) with Phase 2 depending on Phase 1
