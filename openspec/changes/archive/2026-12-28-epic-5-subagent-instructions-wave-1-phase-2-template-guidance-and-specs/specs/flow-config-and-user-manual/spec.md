# flow-config-and-user-manual Specification Delta

## MODIFIED Requirements

### Requirement: Greenfield and Brownfield User's Manual Template Discovery
`flow_config.py detect-docs` SHALL inspect a repository for existing user-facing documentation (`docs/` excluding `docs/benchmarks/`, `documentation/`, `manual/`, `wiki/`, `mkdocs.yml`, `docusaurus.config.*`, `.vitepress`, `book.toml`, `README.md`) to propose an inferred brownfield layout or default greenfield layout, embedding an explicit end-user-experience-only guidance block forbidding internal implementation details by default in both greenfield and brownfield starter templates.

#### Scenario: Brownfield repository proposes inferred docs layout while ignoring benchmarks
- **WHEN** `flow_config.py detect-docs --json` runs in a repository containing `docs/benchmarks/token-baseline.json` and `docs/guide/getting-started.md`
- **THEN** it classifies the repository as `brownfield`, ignores `docs/benchmarks/`, infers `manual_dir: docs/guide`, and renders a proposed template preview containing the end-user-only guidance block without writing files until confirmed

#### Scenario: Greenfield repository proposes default docs/manual starter template
- **WHEN** `flow_config.py detect-docs --json` runs in a repository with no existing manual directories (only `README.md` or empty `docs/benchmarks/`)
- **THEN** it classifies the repository as `greenfield`, recommends `manual_dir: docs/manual` + `index_file: INDEX.md` + `template_path: openspec/docs-template.md`, and provides the 6-section starter template with explicit end-user-only guidance prohibiting internal implementation details
