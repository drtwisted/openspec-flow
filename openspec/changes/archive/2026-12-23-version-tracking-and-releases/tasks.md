# Tasks

## 1. Local Release CLI and Changelog Generation

- [x] 1.1 Implement SemVer parsing, relative bumping (`patch`, `minor`, `major`), explicit version validation (including first-tag same-version allowance when no `v*.*.*` tags exist), and git preflight safety guards (clean tree, `main` branch unless `--allow-non-main`, duplicate tag check) in `scripts/release.py`, and verify with unit tests in `tests/test_release.py` covering valid bumps, initial-version tagging, invalid SemVer, duplicate tags, dirty trees, and non-main branches.
- [x] 1.2 Implement Conventional Commit log parsing, Keep a Changelog section formatting (grouping `feat`/`fix`/`refactor`/`perf`/`docs` and breaking changes while filtering `chore(openspec)`/`chore(release)`/`test` bookkeeping), `CHANGELOG.md` prepending, and `--extract-notes <version>` extraction in `scripts/release.py`, and verify with unit tests in `tests/test_release.py`.
- [x] 1.3 Wire the end-to-end release pipeline in `scripts/release.py` (update `agent-plugin.json`, run `scripts/sync_plugin.py`, run `scripts/validate_plugin.py --strict`, `scripts/package_codex.py --check`, and both unittest suites, update `CHANGELOG.md`, commit `chore(release): v<version>`, create annotated tag `v<version>`, support `--dry-run`/`--no-commit`/`--no-tag`/`--no-changelog`/`--skip-tests`, never auto-push, print `git push origin main --follow-tags`), and verify with temp-repo integration tests in `tests/test_release.py` covering `--dry-run`, gate failure abort without commit/tag, and full local release creation.
- [x] 1.4 Initialize `CHANGELOG.md` with the Keep a Changelog header and add a **Releasing** section to `README.md` documenting `python3 scripts/release.py` and `git push origin main --follow-tags`; verify `python3 scripts/release.py 0.1.0 --dry-run` runs cleanly against the repo.

## 2. Tag-Triggered GitHub Release Workflow & Archive Hygiene

- [x] 2.1 Add `".github"` to `CODEX_EXCLUDED_TOP_LEVEL` in `scripts/package_codex.py` and verify `python3 scripts/package_codex.py --root . --check` excludes `.github/` files while `python3 scripts/validate_plugin.py --root . --strict` passes with 0 errors and 0 warnings.
- [x] 2.2 Create `.github/workflows/release.yml` triggered on `push: tags: ['v*.*.*']` with `contents: write` permissions to verify tag-to-`agent-plugin.json` parity, check zero drift after `scripts/sync_plugin.py`, run strict validation, Codex check, and all unit tests, build `dist/openspec-flow-codex-v<version>.zip`, `dist/openspec-flow-codex-v<version>.tar.gz`, and `dist/SHA256SUMS.txt`, extract release notes via `scripts/release.py --extract-notes` (with fallback to `--generate-notes`), and publish via `gh release create` (auto-flagging `-` versions as `--prerelease`), and verify workflow YAML syntax and key invariants in `tests/test_release.py`.

## 3. End-to-End Verification

- [x] 3.1 Run the full repository verification suite (`python3 scripts/validate_plugin.py --root . --strict`, `python3 scripts/package_codex.py --root . --check`, `python3 -m unittest discover -s skills/apply-wave/scripts -p 'test_*.py' -v`, `python3 -m unittest discover -s tests -p 'test_*.py' -v`, and `python3 scripts/release.py 0.1.0 --dry-run`) and confirm all checks pass with a clean working tree and no unintended pushes or tags.
