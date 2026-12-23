# Design

## Context

See `proposal.md` for motivation and scope.

Current repository state and constraints:
- `agent-plugin.json` is already the canonical manifest (`"version": "0.1.0"`). `scripts/sync_plugin.py` propagates `"version"` into `package.json`, `plugin.json`, `.antigravity-plugin/plugin.json`, `.claude-plugin/plugin.json`, and `.codex-plugin/plugin.json`, and `scripts/validate_plugin.py --strict` enforces version lockstep via `_common.is_valid_semver`.
- `scripts/package_codex.py` builds deterministic rootless Codex archives (`.zip` and `.tar.gz`), but `CODEX_EXCLUDED_TOP_LEVEL` does not yet exclude `.github`.
- The commit history consistently follows Conventional Commits (`feat`, `fix`, `refactor`, `docs`, `test`, `chore`).
- The repository has zero third-party runtime/dev dependencies (stdlib Python 3 only).
- Local `main` is ahead of `origin/main` (unpushed Epic 2 commits); setup must stay local until the maintainer explicitly chooses to push or cut a release.

## Goals / Non-Goals

**Goals:**
- Provide one zero-dependency local CLI (`scripts/release.py`) that orchestrates version bumping, manifest sync, verification gates, `CHANGELOG.md` updates, release commit, and annotated `v<version>` tagging.
- Provide a tag-triggered CI workflow (`.github/workflows/release.yml`) that independently re-verifies tag parity, sync cleanliness, plugin validation, and all unit tests before publishing a GitHub Release with Codex archives and SHA-256 checksums.
- Keep Codex distribution archives free of `.github/` workflow definitions.

**Non-Goals:**
- Teaching `plan-waves` or `apply-wave` to manage versions in target user repositories.
- Automated Release PR bots on every push to `main` or publishing to npm/PyPI registries.
- Automatically pushing commits or tags from `scripts/release.py`.

## Decisions

### 1. Release Workflow Architecture: Local Bump Script + Tag-Triggered GitHub Action
- **Chosen:** Local stdlib `scripts/release.py` (prep, verify, commit, tag) paired with `.github/workflows/release.yml` triggered on `push: tags: ['v*.*.*']` (CI re-verify, package Codex archives, publish GitHub Release via `gh release create`).
- **Alternatives considered:**
  - *Automated Release PRs via `release-please`:* Hands-off version calculation from Conventional Commits, but introduces a third-party Action, duplicates all 6 manifest paths in bot config instead of letting `scripts/sync_plugin.py` remain the sole sync mechanism, and couples bumps tightly to commit prefixes.
  - *Local-only script invoking `gh release create`:* Smallest footprint (no `.github/workflows/`), but skips clean-room CI verification and depends on local `gh` authentication and environment state.
- **Rationale:** Preserves the repo's zero-dependency Python design, keeps `agent-plugin.json` + `scripts/sync_plugin.py` as the single source of truth, gives maintainers explicit control over release timing, and enforces CI verification on every published GitHub Release.

### 2. CLI Interface and Safety Guards (`scripts/release.py`)
- **Interface:** `python3 scripts/release.py <patch|minor|major|X.Y.Z> [--root PATH] [--dry-run] [--no-commit] [--no-tag] [--no-changelog] [--allow-non-main] [--skip-tests]` (with `--skip-tests` strictly opt-in for debugging, never default).
- **Version rules:**
  - Reuse `_common.is_valid_semver` from `scripts/_common.py`.
  - Relative bumps (`patch`, `minor`, `major`) increment the numeric core of the current version and drop any prerelease/build suffix.
  - Explicit SemVer targets are allowed when strictly higher than the current version, OR equal to the current version when no `v*.*.*` git tags exist yet (so the maintainer can cleanly tag `v0.1.0` as the first release if desired).
- **Preflight guards:** Unless `--dry-run` is active, require a clean git working tree, `main` branch (overridable with `--allow-non-main`), and absence of existing tag `v<version>`. If `--no-commit` is passed, implicitly skip tagging unless `--no-tag` is already set (or reject conflicting `--no-commit` + tagging with a clear error so tags never point at an uncommitted version bump).
- **Verification pipeline:** After writing `agent-plugin.json` and running `scripts/sync_plugin.py --root <root>`, run:
  1. `scripts/validate_plugin.py --root <root> --strict`
  2. `scripts/package_codex.py --root <root> --check`
  3. `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py'`
  4. `python3 -m unittest discover -s tests -p 'test_*.py'`
  Any failure aborts before committing or tagging.

### 3. Conventional Commit Changelog Generation & Extraction
- **Format:** Keep a Changelog (`## [<version>] - YYYY-MM-DD`) in `CHANGELOG.md`.
- **Commit mapping:** Read git commits since the latest `v*.*.*` tag (or full history if none). Parse `<type>(<scope>)<!>: <subject>`:
  - `feat` → `### Added`
  - `fix` → `### Fixed`
  - `refactor`, `perf` → `### Changed`
  - `docs` → `### Documentation`
  - Breaking commits (`!` or `BREAKING CHANGE`) highlighted under `### Breaking Changes` or marked `**BREAKING:**`.
  - Skip internal bookkeeping commits matching `^chore\((openspec|release)\):` and `^test(\(|:)` so user-facing release notes remain crisp; if no categorized entries remain, include a fallback bullet referencing the commit range.
- **Release notes extraction in CI:** Provide a helper mode or inline Python step (e.g., `python3 scripts/release.py --extract-notes <version>` or a dedicated subcommand/flag) so `.github/workflows/release.yml` extracts the exact `## [<version>]` section from `CHANGELOG.md` reliably, falling back to `--generate-notes` when no matching section exists.

### 4. GitHub Actions Release Workflow & Codex Archive Hygiene
- **Trigger & Permissions:** `.github/workflows/release.yml` on `push: tags: ['v*.*.*']` with `permissions: contents: write` and `actions/checkout@v4` (`fetch-depth: 0`).
- **CI Gates:**
  1. Confirm `${GITHUB_REF_NAME#v}` equals `agent-plugin.json` `"version"`.
  2. Run `python3 scripts/sync_plugin.py --root .` and verify `git diff --exit-code` (zero manifest drift).
  3. Run `python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, and both unittest suites.
- **Artifacts:** Build `dist/openspec-flow-codex-v<version>.zip` and `dist/openspec-flow-codex-v<version>.tar.gz` via `scripts/package_codex.py --output ...`, generate `dist/SHA256SUMS.txt`, and upload all three via `gh release create` (passing `--prerelease` automatically if `-` is in `<version>`).
- **Archive Hygiene:** Add `".github"` to `CODEX_EXCLUDED_TOP_LEVEL` in `scripts/package_codex.py` so workflow YAML is excluded from distributed Codex plugin packages.

## Risks / Trade-offs

- **Dirty state if verification fails mid-run in `scripts/release.py`** → Run verification after updating `agent-plugin.json` and syncing manifests (and before committing/tagging), and print a clear recovery hint (`git checkout -- .`) if a gate fails so failed state is inspectable without silently corrupting git history.
- **Conventional Commit subjects with varied phrasing** → Non-matching commits (if any) fall through cleanly without crashing the parser; `--dry-run` lets maintainers inspect and adjust `CHANGELOG.md` before or after releasing.
- **Syncing `scripts/package_codex.py` in the future** → Adding `".github"` to `CODEX_EXCLUDED_TOP_LEVEL` is a minimal one-line addition; validate with `scripts/validate_plugin.py --strict` and `scripts/package_codex.py --check`.

## Migration Plan

1. Implement `scripts/release.py`, `.github/workflows/release.yml`, `CHANGELOG.md`, `scripts/package_codex.py` exclusion, `README.md` docs, and `tests/test_release.py`.
2. Run full local verification (`validate_plugin.py --strict`, `package_codex.py --check`, all unit tests including `tests/test_release.py`, and `python3 scripts/release.py 0.1.0 --dry-run`).
3. Do **not** cut a tag or push to `origin` until the maintainer explicitly chooses the initial release version (e.g., `v0.1.0` or `v0.2.0`) and approves pushing.
