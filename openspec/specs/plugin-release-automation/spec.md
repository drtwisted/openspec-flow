# plugin-release-automation Specification

## Purpose

Provides repeatable SemVer version bumping, manifest lockstep synchronization, pre-release verification gating, Conventional Commit changelog generation, annotated git tagging, and tag-triggered GitHub Release publication with verified Codex archives for the `openspec-flow` plugin repository.

## Requirements

### Requirement: Canonical version bump and preflight safety guards
The release CLI SHALL accept a target version argument (`patch`, `minor`, `major`, or an explicit SemVer 2.0.0 string) and enforce preflight safety checks before mutating repository state.

#### Scenario: Bump SemVer relative to canonical manifest
- **WHEN** a maintainer runs the release CLI with `patch`, `minor`, or `major` against a clean `main` branch whose `agent-plugin.json` version is `0.1.0`
- **THEN** the target version is computed as `0.1.1`, `0.2.0`, or `1.0.0` respectively

#### Scenario: Tag initial version when no release tags exist
- **WHEN** no `v*.*.*` git tags exist in the repository and a maintainer specifies the current `agent-plugin.json` version explicitly (for example, `0.1.0`)
- **THEN** the release CLI accepts the current version as the target release instead of rejecting it as non-increasing

#### Scenario: Reject invalid SemVer or duplicate tag
- **WHEN** a maintainer passes a non-SemVer target string or a version whose git tag `v<version>` already exists
- **THEN** the release CLI exits non-zero with a clear diagnostic and leaves all tracked files untouched

#### Scenario: Reject dirty working tree or non-main branch by default
- **WHEN** the repository has uncommitted changes or is checked out on a branch other than `main` without `--allow-non-main`
- **THEN** the release CLI exits non-zero before modifying files, committing, or tagging

### Requirement: Lockstep manifest synchronization and pre-release verification gate
Before creating a release commit or tag, the release CLI SHALL update `agent-plugin.json`, synchronize all generated target manifests, and pass the repository's validation, packaging, and unit test gates.

#### Scenario: All generated manifests stay in lockstep
- **WHEN** the release CLI runs for a new version `<version>`
- **THEN** `agent-plugin.json`, `package.json`, `plugin.json`, `.antigravity-plugin/plugin.json`, `.claude-plugin/plugin.json`, and `.codex-plugin/plugin.json` all contain `"version": "<version>"`

#### Scenario: Abort before committing or tagging when a verification gate fails
- **WHEN** strict plugin validation, Codex package checking, or any repository unit test suite fails during a release run
- **THEN** the release CLI aborts with a non-zero exit code and creates neither a release commit nor a git tag

### Requirement: Conventional Commit changelog generation
The release CLI SHALL generate a Keep a Changelog entry for the target version from commits since the previous `v*.*.*` tag (or full history for the first release) and prepend it to `CHANGELOG.md` unless `--no-changelog` is passed.

#### Scenario: Group notable commits and filter internal bookkeeping
- **WHEN** commits since the last tag include `feat`, `fix`, `refactor`, `docs`, and internal `chore(openspec): ...` or `chore(release): ...` commits
- **THEN** the generated section groups notable user-facing changes under structured headings and omits internal `chore(openspec)` and `chore(release)` bookkeeping commits

#### Scenario: Dry-run previews changes without mutating files or git state
- **WHEN** a maintainer runs the release CLI with `--dry-run`
- **THEN** the CLI prints the resolved target version, generated changelog preview, and planned git actions while leaving the working tree, commits, and tags completely unchanged

### Requirement: Local commit and annotated tag without auto-push
On a successful non-dry-run execution, the release CLI SHALL create a release commit and annotated git tag locally (unless suppressed by `--no-commit` / `--no-tag`) and SHALL NOT push automatically to any remote.

#### Scenario: Successful local release prints next push command
- **WHEN** a maintainer runs the release CLI without `--dry-run`, `--no-commit`, or `--no-tag`
- **THEN** the CLI creates commit `chore(release): v<version>` and annotated tag `v<version>`, performs no `git push`, and prints `git push origin main --follow-tags`

### Requirement: Tag-triggered GitHub Release verification and publication
Pushing a `v*.*.*` tag SHALL trigger a GitHub Actions workflow that verifies release integrity in a clean environment and publishes a GitHub Release with attached Codex archives and checksums.

#### Scenario: Fail release workflow on tag mismatch or manifest sync drift
- **WHEN** a pushed tag `v<version>` does not match `"version"` in `agent-plugin.json` or running manifest sync produces a non-empty diff
- **THEN** the workflow fails before creating a GitHub Release

#### Scenario: Publish GitHub Release with changelog notes and Codex assets
- **WHEN** a pushed tag `v<version>` matches `agent-plugin.json`, manifest sync is clean, and strict plugin validation, Codex package checking, and all unit test suites pass in CI
- **THEN** the workflow builds `openspec-flow-codex-v<version>.zip`, `openspec-flow-codex-v<version>.tar.gz`, and `SHA256SUMS.txt` (excluding `.github/` from the plugin archive) and creates a GitHub Release using the matching `## [<version>]` section from `CHANGELOG.md` (falling back to GitHub generated notes if absent), automatically marking prerelease versions containing `-` as prereleases
