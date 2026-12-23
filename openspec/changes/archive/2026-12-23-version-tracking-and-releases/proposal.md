# Proposal

## Why

`openspec-flow` currently pins its version at `0.1.0` in `agent-plugin.json` with no git tags, changelog, or GitHub Release pipeline. Adding disciplined SemVer version tracking and automated GitHub Releases gives users clear release history, verified multi-harness manifests, and ready-to-install Codex archive assets on every version bump.

## What Changes

- Add a zero-dependency Python release CLI (`scripts/release.py`) that bumps `"version"` in `agent-plugin.json` (`patch`, `minor`, `major`, or an explicit SemVer), runs `scripts/sync_plugin.py` to keep all 5 generated manifests in lockstep, enforces full validation and unit test gates, prepends Conventional Commit release notes to `CHANGELOG.md`, and creates a `chore(release): v<version>` commit plus an annotated `v<version>` git tag without auto-pushing.
- Add a tag-triggered GitHub Actions workflow (`.github/workflows/release.yml`) on `v*.*.*` tags that verifies tag-to-manifest parity and zero sync drift, re-runs strict validation and all unit tests in CI, builds deterministic Codex archives (`openspec-flow-codex-v<version>.zip` and `.tar.gz`) plus `SHA256SUMS.txt`, and publishes a GitHub Release using the matching `CHANGELOG.md` section.
- Initialize `CHANGELOG.md` in Keep a Changelog format and add a **Releasing** section to `README.md`.
- Exclude `.github` from Codex plugin archives in `scripts/package_codex.py` so CI workflows are not bundled into distributed plugin packages.
- Add stdlib unit and temporary-repo integration tests (`tests/test_release.py`) covering SemVer bumping, changelog generation/filtering, preflight safety guards, `--dry-run`, and end-to-end release creation.

## Capabilities

### New Capabilities
- `plugin-release-automation`: Local SemVer version bumping, manifest lockstep synchronization, pre-release verification gating, Conventional Commit changelog generation, annotated git tagging, and tag-triggered GitHub Release publication with verified Codex archives.

### Modified Capabilities

## Impact

- **New files:** `scripts/release.py`, `.github/workflows/release.yml`, `CHANGELOG.md`, `tests/test_release.py`.
- **Modified files:** `README.md` (releasing instructions), `scripts/package_codex.py` (exclude `.github` from `CODEX_EXCLUDED_TOP_LEVEL` so CI config is not packaged into Codex archives).
- **Dependencies:** Zero new runtime or dev dependencies (stdlib Python 3 + GitHub Actions `gh` CLI).
- **Remote safety:** Local `main` is ahead of `origin/main`; implementing this change sets up the tooling locally without pushing commits/tags or cutting a release until explicitly requested.
