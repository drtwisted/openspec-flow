#!/usr/bin/env python3
"""Unit and temp-repo integration tests for scripts/release.py and release automation."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

TESTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TESTS_DIR.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import _common  # noqa: E402
import package_codex  # noqa: E402
import release  # noqa: E402
import sync_plugin  # noqa: E402


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {proc.stderr or proc.stdout}")
    return proc


def _create_temp_plugin_repo(tmp_dir: Path, *, version: str = "0.1.0") -> Path:
    """Create an isolated, valid multi-harness plugin git repo in *tmp_dir*."""
    root = tmp_dir / "repo"
    root.mkdir(parents=True, exist_ok=True)

    shutil.copytree(REPO_ROOT / "scripts", root / "scripts", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    if (REPO_ROOT / ".gitignore").is_file():
        shutil.copy2(REPO_ROOT / ".gitignore", root / ".gitignore")

    skill_dir = root / "skills" / "demo-skill"
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text(
        "---\nname: demo-skill\ndescription: Use when running release integration tests.\n---\n\n# Demo Skill\n\nBody.\n",
        encoding="utf-8",
    )

    tests_dir = root / "tests"
    tests_dir.mkdir(parents=True, exist_ok=True)
    (tests_dir / "test_smoke.py").write_text(
        "import unittest\n\nclass SmokeTest(unittest.TestCase):\n    def test_ok(self):\n        self.assertTrue(True)\n",
        encoding="utf-8",
    )

    pr_scripts = root / "skills" / "plan-roadmap" / "scripts"
    pr_scripts.mkdir(parents=True, exist_ok=True)
    (pr_scripts / "test_pr_smoke.py").write_text(
        "import unittest\n\nclass PrSmokeTest(unittest.TestCase):\n    def test_ok(self):\n        self.assertEqual(2, 2)\n",
        encoding="utf-8",
    )
    (root / "skills" / "plan-roadmap" / "SKILL.md").write_text(
        "---\nname: plan-roadmap\ndescription: Use when running plan-roadmap stub tests.\n---\n\n# Plan Roadmap\n\nBody.\n",
        encoding="utf-8",
    )

    aw_scripts = root / "skills" / "apply-flow" / "scripts"
    aw_scripts.mkdir(parents=True, exist_ok=True)
    (aw_scripts / "test_aw_smoke.py").write_text(
        "import unittest\n\nclass AwSmokeTest(unittest.TestCase):\n    def test_ok(self):\n        self.assertEqual(1, 1)\n",
        encoding="utf-8",
    )
    (root / "skills" / "apply-flow" / "SKILL.md").write_text(
        "---\nname: apply-flow\ndescription: Use when running apply-flow stub tests.\n---\n\n# Apply Flow\n\nBody.\n",
        encoding="utf-8",
    )

    manifest = {
        "name": "demo-plugin",
        "displayName": "Demo Plugin",
        "version": version,
        "description": "Minimal valid plugin for release tests.",
        "author": {"name": "Maintainers"},
        "license": "MIT",
        "targets": ["claude-code", "opencode", "codex", "antigravity"],
        "capabilities": ["skills"],
    }
    _common.write_json(root / "agent-plugin.json", manifest)
    sync_plugin.sync_plugin(root)

    _git(root, "init", "-b", "main")
    _git(root, "config", "user.name", "Release Tester")
    _git(root, "config", "user.email", "release-tester@example.com")
    _git(root, "add", "-A")
    _git(root, "commit", "-m", "feat(core): initial plugin release baseline")
    return root


class SemVerAndPreflightTestCase(unittest.TestCase):
    def test_relative_bumps_and_prerelease_stripping(self) -> None:
        self.assertEqual(release.bump_semver("0.1.0", "patch"), "0.1.1")
        self.assertEqual(release.bump_semver("0.1.0", "minor"), "0.2.0")
        self.assertEqual(release.bump_semver("0.1.0", "major"), "1.0.0")
        self.assertEqual(release.bump_semver("1.2.3-rc.1+build.4", "patch"), "1.2.4")
        self.assertEqual(release.bump_semver("1.2.3-rc.1+build.4", "minor"), "1.3.0")
        self.assertEqual(release.bump_semver("1.2.3-rc.1+build.4", "major"), "2.0.0")

    def test_explicit_version_validation_and_initial_tag_allowance(self) -> None:
        self.assertEqual(release.resolve_target_version("0.1.0", "0.1.0", []), "0.1.0")
        self.assertEqual(release.resolve_target_version("0.1.0", "0.1.1-rc.1", []), "0.1.1-rc.1")
        self.assertEqual(release.resolve_target_version("0.1.0-rc.1", "0.1.0", ["v0.1.0-rc.1"]), "0.1.0")
        self.assertEqual(release.resolve_target_version("0.1.0-alpha.1", "0.1.0-beta", []), "0.1.0-beta")

        with self.assertRaises(ValueError):
            release.resolve_target_version("0.1.0", "0.1.0", ["v0.1.0"])
        with self.assertRaises(ValueError):
            release.resolve_target_version("0.1.0", "0.0.9", [])
        with self.assertRaises(ValueError):
            release.resolve_target_version("0.1.0", "v0.2.0", [])
        with self.assertRaises(ValueError):
            release.resolve_target_version("0.1.0", "not-semver", [])

    def test_preflight_rejects_dirty_non_main_and_duplicate_tag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _create_temp_plugin_repo(Path(tmp))

            # Duplicate tag rejected and tracked files untouched
            _git(root, "tag", "-a", "v0.2.0", "-m", "Existing tag")
            proc_dup = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "release.py"), "--root", str(root), "0.2.0"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(proc_dup.returncode, 0)
            self.assertIn("already exists", proc_dup.stderr)
            self.assertEqual(_common.load_json(root / "agent-plugin.json")["version"], "0.1.0")

            # Non-main branch rejected unless --allow-non-main
            _git(root, "checkout", "-b", "feature/topic")
            with self.assertRaises(RuntimeError) as ctx:
                release.run_preflight_checks(root, "0.3.0", allow_non_main=False, dry_run=False)
            self.assertIn("main", str(ctx.exception))
            release.run_preflight_checks(root, "0.3.0", allow_non_main=True, dry_run=False)

            # Dirty working tree rejected
            _git(root, "checkout", "main")
            (root / "README.md").write_text("dirty\n", encoding="utf-8")
            proc_dirty = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "release.py"), "--root", str(root), "patch"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(proc_dirty.returncode, 0)
            self.assertIn("uncommitted changes", proc_dirty.stderr)
            self.assertEqual(_common.load_json(root / "agent-plugin.json")["version"], "0.1.0")


class ChangelogTestCase(unittest.TestCase):
    def test_conventional_commit_grouping_and_bookkeeping_filtering(self) -> None:
        commits = [
            {"sha": "11111111", "short_sha": "1111111", "subject": "feat(cli): add release command", "body": ""},
            {"sha": "22222222", "short_sha": "2222222", "subject": "fix: handle empty changelog", "body": ""},
            {"sha": "33333333", "short_sha": "3333333", "subject": "refactor(sync): simplify manifest load", "body": ""},
            {"sha": "44444444", "short_sha": "4444444", "subject": "perf: speed up scanner", "body": ""},
            {"sha": "55555555", "short_sha": "5555555", "subject": "docs(readme): document releasing", "body": ""},
            {"sha": "66666666", "short_sha": "6666666", "subject": "feat(api)!: drop legacy flag", "body": ""},
            {"sha": "77777777", "short_sha": "7777777", "subject": "fix: adjust parser", "body": "BREAKING CHANGE: new schema"},
            {"sha": "88888888", "short_sha": "8888888", "subject": "chore(openspec): archive wave 1", "body": ""},
            {"sha": "99999999", "short_sha": "9999999", "subject": "chore(release): v0.1.0", "body": ""},
            {"sha": "aaaaaaaa", "short_sha": "aaaaaaa", "subject": "test(release): add coverage", "body": ""},
            {"sha": "bbbbbbbb", "short_sha": "bbbbbbb", "subject": "test: smoke check", "body": ""},
        ]
        section = release.format_changelog_section("0.2.0", commits, prev_tag="v0.1.0", release_date="2026-12-23")
        self.assertIn("## [0.2.0] - 2026-12-23", section)
        self.assertIn("### Breaking Changes", section)
        self.assertIn("- **api:** drop legacy flag (6666666)", section)
        self.assertIn("- adjust parser (7777777)", section)
        self.assertIn("### Added\n\n- **cli:** add release command (1111111)", section)
        self.assertIn("### Changed\n\n- **sync:** simplify manifest load (3333333)\n- speed up scanner (4444444)", section)
        self.assertIn("### Fixed\n\n- handle empty changelog (2222222)", section)
        self.assertIn("### Documentation\n\n- **readme:** document releasing (5555555)", section)
        self.assertNotIn("archive wave 1", section)
        self.assertNotIn("chore(release)", section)
        self.assertNotIn("add coverage", section)
        self.assertNotIn("smoke check", section)

    def test_fallback_bullet_when_only_bookkeeping_commits_present(self) -> None:
        commits = [
            {"sha": "11111111", "short_sha": "1111111", "subject": "chore(openspec): sync spec", "body": ""},
            {"sha": "22222222", "short_sha": "2222222", "subject": "test: add regression test", "body": ""},
        ]
        section = release.format_changelog_section("0.1.1", commits, prev_tag="v0.1.0", release_date="2026-12-23")
        self.assertIn("v0.1.0..v0.1.1", section)

    def test_prepend_and_extract_notes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            changelog = Path(tmp) / "CHANGELOG.md"
            s1 = "## [0.1.0] - 2026-12-23\n\n### Added\n\n- Initial release (1111111)\n"
            release.prepend_changelog(changelog, "0.1.0", s1)
            s2 = "## [0.2.0] - 2026-12-24\n\n### Fixed\n\n- Fix sync issue (2222222)\n"
            release.prepend_changelog(changelog, "0.2.0", s2)

            content = changelog.read_text(encoding="utf-8")
            self.assertLess(content.index("## [0.2.0]"), content.index("## [0.1.0]"))

            notes_020 = release.extract_release_notes(changelog, "0.2.0")
            self.assertEqual(notes_020, "### Fixed\n\n- Fix sync issue (2222222)\n")
            notes_010 = release.extract_release_notes(changelog, "v0.1.0")
            self.assertEqual(notes_010, "### Added\n\n- Initial release (1111111)\n")

            proc_missing = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "release.py"), "--root", tmp, "--extract-notes", "9.9.9"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(proc_missing.returncode, 0)

            proc_found = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "release.py"), "--root", tmp, "--extract-notes", "0.2.0"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(proc_found.returncode, 0)
            self.assertEqual(proc_found.stdout, "### Fixed\n\n- Fix sync issue (2222222)\n")


class ReleaseIntegrationTestCase(unittest.TestCase):
    def test_dry_run_leaves_repo_untouched(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _create_temp_plugin_repo(Path(tmp))
            head_before = _git(root, "rev-parse", "HEAD").stdout.strip()
            proc = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "release.py"), "--root", str(root), "minor", "--dry-run"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            self.assertIn("0.1.0 -> 0.2.0", proc.stdout)
            self.assertIn("initial plugin release baseline", proc.stdout)
            self.assertIn("git push origin main --follow-tags", proc.stdout)
            self.assertEqual(_common.load_json(root / "agent-plugin.json")["version"], "0.1.0")
            self.assertFalse((root / "CHANGELOG.md").exists())
            self.assertEqual(_git(root, "rev-parse", "HEAD").stdout.strip(), head_before)
            self.assertEqual(_git(root, "tag", "-l").stdout.strip(), "")

    def test_gate_failure_aborts_without_commit_or_tag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _create_temp_plugin_repo(Path(tmp))
            (root / "tests" / "test_smoke.py").write_text(
                "import unittest\n\nclass SmokeTest(unittest.TestCase):\n    def test_fail(self):\n        self.fail('intentional')\n",
                encoding="utf-8",
            )
            _git(root, "add", "tests/test_smoke.py")
            _git(root, "commit", "-m", "test: introduce failing test")
            head_before = _git(root, "rev-parse", "HEAD").stdout.strip()

            proc = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "release.py"), "--root", str(root), "patch"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("aborted before committing or tagging", proc.stderr)
            self.assertEqual(_git(root, "rev-parse", "HEAD").stdout.strip(), head_before)
            self.assertEqual(_git(root, "tag", "-l").stdout.strip(), "")
            self.assertFalse((root / "CHANGELOG.md").exists())

    def test_end_to_end_initial_and_subsequent_local_release(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = _create_temp_plugin_repo(Path(tmp), version="0.1.0")

            # Initial release at current 0.1.0 (allowed because no v*.*.* tags exist)
            p1 = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "release.py"), "--root", str(root), "0.1.0"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(p1.returncode, 0, msg=p1.stderr)
            self.assertIn("git push origin main --follow-tags", p1.stdout)
            self.assertEqual(_git(root, "tag", "-l").stdout.splitlines(), ["v0.1.0"])
            self.assertEqual(_git(root, "log", "-1", "--format=%s").stdout.strip(), "chore(release): v0.1.0")
            self.assertEqual(_git(root, "status", "--porcelain").stdout.strip(), "")

            # Add new feature commit and cut minor 0.2.0
            self.assertTrue((root / "CHANGELOG.md").is_file())
            (root / "skills" / "demo-skill" / "notes.md").write_text("# Notes\n", encoding="utf-8")
            _git(root, "add", "skills/demo-skill/notes.md")
            _git(root, "commit", "-m", "feat(skills): add release notes template")

            p2 = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "release.py"), "--root", str(root), "minor"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(p2.returncode, 0, msg=p2.stderr)
            self.assertEqual(_git(root, "tag", "-l").stdout.splitlines(), ["v0.1.0", "v0.2.0"])
            self.assertEqual(_git(root, "log", "-1", "--format=%s").stdout.strip(), "chore(release): v0.2.0")
            self.assertEqual(_git(root, "status", "--porcelain").stdout.strip(), "")

            # Verify all 6 manifests are in lockstep at 0.2.0
            for rel in (
                "agent-plugin.json",
                "package.json",
                "plugin.json",
                ".antigravity-plugin/plugin.json",
                ".claude-plugin/plugin.json",
                ".codex-plugin/plugin.json",
            ):
                self.assertEqual(_common.load_json(root / rel)["version"], "0.2.0", msg=rel)

            changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
            self.assertLess(changelog.index("## [0.2.0]"), changelog.index("## [0.1.0]"))
            self.assertIn("add release notes template", changelog)
            self.assertNotIn("initial plugin release baseline", changelog.split("## [0.1.0]")[0])

            # Verify --no-commit also skips tagging
            (root / "skills" / "demo-skill" / "extra.md").write_text("# Extra\n", encoding="utf-8")
            _git(root, "add", "skills/demo-skill/extra.md")
            _git(root, "commit", "-m", "fix(skills): minor fix")
            head_before = _git(root, "rev-parse", "HEAD").stdout.strip()
            p3 = subprocess.run(
                [sys.executable, str(SCRIPTS_DIR / "release.py"), "--root", str(root), "patch", "--no-commit", "--no-changelog"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(p3.returncode, 0, msg=p3.stderr)
            self.assertEqual(_common.load_json(root / "agent-plugin.json")["version"], "0.2.1")
            self.assertEqual(_git(root, "rev-parse", "HEAD").stdout.strip(), head_before)
            self.assertEqual(_git(root, "tag", "-l").stdout.splitlines(), ["v0.1.0", "v0.2.0"])


class WorkflowAndCodexHygieneTestCase(unittest.TestCase):
    def test_codex_excludes_github_workflows(self) -> None:
        self.assertIn(".github", package_codex.CODEX_EXCLUDED_TOP_LEVEL)
        result = package_codex.package_codex(REPO_ROOT, check_only=True)
        files = result["files"]
        assert isinstance(files, list)
        self.assertFalse(any(rel == ".github" or rel.startswith(".github/") for rel in files))

    def test_release_workflow_yaml_and_invariants(self) -> None:
        workflow_path = REPO_ROOT / ".github" / "workflows" / "release.yml"
        self.assertTrue(workflow_path.is_file(), "Missing .github/workflows/release.yml")
        raw = workflow_path.read_text(encoding="utf-8")

        # Parse using the repository's stdlib YAML parser via frontmatter wrapper.
        parsed, _ = _common.parse_frontmatter(f"---\n{raw}\n---\n")
        self.assertEqual(parsed["on"], {"push": {"tags": ["v*.*.*"]}})
        self.assertEqual(parsed["permissions"], {"contents": "write"})

        jobs = parsed["jobs"]
        assert isinstance(jobs, dict)
        release_job = jobs["release"]
        assert isinstance(release_job, dict)
        steps = release_job["steps"]
        assert isinstance(steps, list)
        self.assertEqual(steps[0]["uses"], "actions/checkout@v4")
        self.assertEqual(steps[0]["with"], {"fetch-depth": 0})

        for snippet in (
            "agent-plugin.json",
            "scripts/sync_plugin.py --root .",
            "git diff --exit-code",
            "scripts/validate_plugin.py --root . --strict",
            "scripts/package_codex.py --root . --check",
            "skills/plan-roadmap/scripts",
            "skills/apply-flow/scripts",
            "openspec-flow-codex-v${VERSION}.zip",
            "openspec-flow-codex-v${VERSION}.tar.gz",
            "SHA256SUMS.txt",
            "scripts/release.py --root . --extract-notes",
            "--generate-notes",
            "--prerelease",
            "gh release create",
        ):
            self.assertIn(snippet, raw)


if __name__ == "__main__":
    unittest.main()
