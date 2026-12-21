#!/usr/bin/env python3
"""Unit tests for skills/apply-wave/scripts/decisions.py."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT_PATH = Path(__file__).resolve().parent / "decisions.py"


class DecisionsCliTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.repo_root = Path(self._tmp.name)
        self.openspec_dir = self.repo_root / "openspec"
        (self.openspec_dir / "changes" / "wave-1-phase-1-core").mkdir(parents=True)
        (self.openspec_dir / "changes" / "archive" / "2026-12-10-wave-0-archived").mkdir(
            parents=True
        )
        (self.repo_root / "nested" / "sub").mkdir(parents=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_cli(
        self, *args: str, cwd: Path | None = None, expect_ok: bool = True
    ) -> subprocess.CompletedProcess[str]:
        proc = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), *args],
            cwd=str(cwd or self.repo_root),
            text=True,
            capture_output=True,
            check=False,
        )
        if expect_ok and proc.returncode != 0:
            self.fail(
                f"CLI unexpectedly failed (rc={proc.returncode}): {' '.join(args)}\n"
                f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
            )
        if not expect_ok and proc.returncode == 0:
            self.fail(
                f"CLI unexpectedly succeeded: {' '.join(args)}\nSTDOUT:\n{proc.stdout}"
            )
        return proc

    def test_root_discovery_upward_and_override(self) -> None:
        # Auto-discover openspec/ from deeply nested subdirectory
        proc = self.run_cli(
            "add",
            "--change",
            "wave-1-phase-1-core",
            "--title",
            "Use flat frontmatter",
            "--mode",
            "attended",
            "--actor",
            "human",
            "--stage",
            "planning",
            "--choice",
            "Flat key-value frontmatter",
            "--why",
            "Zero third-party dependencies",
            "--json",
            cwd=self.repo_root / "nested" / "sub",
        )
        data = json.loads(proc.stdout)
        self.assertEqual(data["decision"]["id"], "D-001")
        created_path = Path(data["decision"]["file"])
        self.assertTrue(created_path.is_file())
        self.assertEqual(
            created_path.parent,
            (self.openspec_dir / "changes" / "wave-1-phase-1-core" / "decisions").resolve(),
        )

        # Explicit --openspec-dir override from outside the repo
        with tempfile.TemporaryDirectory() as outside:
            proc_override = self.run_cli(
                "list",
                "--change",
                "wave-1-phase-1-core",
                "--openspec-dir",
                str(self.openspec_dir),
                "--json",
                cwd=Path(outside),
            )
            listed = json.loads(proc_override.stdout)
            self.assertEqual(listed["count"], 1)
            self.assertEqual(listed["decisions"][0]["id"], "D-001")

    def test_multi_scope_paths_and_post_archive_fallback(self) -> None:
        # Active change -> openspec/changes/<change>/decisions/
        p_active = self.run_cli(
            "add",
            "--change",
            "wave-1-phase-1-core",
            "--title",
            "Active change choice",
            "--mode",
            "unattended",
            "--actor",
            "agent",
            "--stage",
            "dispatch",
            "--choice",
            "Single implementer",
            "--why",
            "Only 3 sequential tasks",
            "--json",
        )
        active_file = Path(json.loads(p_active.stdout)["decision"]["file"])
        self.assertEqual(
            active_file.parent,
            (self.openspec_dir / "changes" / "wave-1-phase-1-core" / "decisions").resolve(),
        )

        # Archived change -> falls back to openspec/decisions/<change>/
        p_archived = self.run_cli(
            "add",
            "--change",
            "wave-0-archived",
            "--title",
            "Post-archive commit plan",
            "--mode",
            "unattended",
            "--actor",
            "agent",
            "--stage",
            "commit",
            "--choice",
            "Auto-commit simple footprint",
            "--why",
            "All Step 4 conditions met",
            "--json",
        )
        archived_file = Path(json.loads(p_archived.stdout)["decision"]["file"])
        self.assertEqual(
            archived_file.parent,
            (self.openspec_dir / "decisions" / "wave-0-archived").resolve(),
        )

        # Session scope -> openspec/decisions/_sessions/<id>/
        p_session = self.run_cli(
            "add",
            "--session",
            "explore-auth",
            "--title",
            "Prefer JWT cookies",
            "--mode",
            "attended",
            "--actor",
            "human",
            "--stage",
            "explore",
            "--choice",
            "HttpOnly cookies",
            "--why",
            "Mitigates XSS token theft",
            "--json",
        )
        session_file = Path(json.loads(p_session.stdout)["decision"]["file"])
        self.assertEqual(
            session_file.parent,
            (self.openspec_dir / "decisions" / "_sessions" / "explore-auth").resolve(),
        )

        # General scope -> openspec/decisions/_general/
        p_general = self.run_cli(
            "add",
            "--general",
            "--title",
            "Adopt Conventional Commits",
            "--mode",
            "attended",
            "--actor",
            "joint",
            "--stage",
            "general",
            "--choice",
            "Use Conventional Commits across all repos",
            "--why",
            "Enables clean changelogs",
            "--json",
        )
        general_file = Path(json.loads(p_general.stdout)["decision"]["file"])
        self.assertEqual(
            general_file.parent,
            (self.openspec_dir / "decisions" / "_general").resolve(),
        )

        # Verify INDEX.md exists in every scope
        for d in (active_file.parent, archived_file.parent, session_file.parent, general_file.parent):
            self.assertTrue((d / "INDEX.md").is_file())

    def test_crud_filtering_and_supersedes(self) -> None:
        # Add D-001 with alternatives, impact, tags
        p1 = self.run_cli(
            "add",
            "--change",
            "wave-1-phase-1-core",
            "--title",
            "Initial storage format",
            "--mode",
            "attended",
            "--actor",
            "human",
            "--stage",
            "planning",
            "--choice",
            "Store as individual Markdown files",
            "--why",
            "Avoids merge conflicts",
            "--alternatives",
            "Single JSON file",
            "--impact",
            "Requires INDEX.md regeneration",
            "--tags",
            "storage,format",
            "--json",
        )
        d1 = json.loads(p1.stdout)["decision"]
        self.assertEqual(d1["id"], "D-001")
        self.assertEqual(d1["tags"], ["storage", "format"])

        # Add D-002 superseding D-001
        p2 = self.run_cli(
            "add",
            "--change",
            "wave-1-phase-1-core",
            "--title",
            "Refine storage format",
            "--mode",
            "unattended",
            "--actor",
            "agent",
            "--stage",
            "implementation",
            "--choice",
            "Add atomic temp-file writes",
            "--why",
            "Prevents partial writes",
            "--supersedes",
            "D-001",
            "--tags",
            "storage",
            "--json",
        )
        res2 = json.loads(p2.stdout)
        self.assertEqual(res2["decision"]["id"], "D-002")
        self.assertEqual(res2["superseded"], "D-001")

        # Confirm D-001 status became superseded
        g1 = json.loads(
            self.run_cli("get", "D-001", "--change", "wave-1-phase-1-core", "--json").stdout
        )
        self.assertEqual(g1["status"], "superseded")

        # List with filters
        l_unattended = json.loads(
            self.run_cli(
                "list",
                "--change",
                "wave-1-phase-1-core",
                "--mode",
                "unattended",
                "--stage",
                "implementation",
                "--status",
                "active",
                "--tag",
                "storage",
                "--json",
            ).stdout
        )
        self.assertEqual(l_unattended["count"], 1)
        self.assertEqual(l_unattended["decisions"][0]["id"], "D-002")

        # Update D-002
        u2 = json.loads(
            self.run_cli(
                "update",
                "--id",
                "D-002",
                "--change",
                "wave-1-phase-1-core",
                "--why",
                "Prevents partial writes and index corruption",
                "--impact",
                "All mutations use os.replace",
                "--json",
            ).stdout
        )
        self.assertIn("index corruption", u2["decision"]["why"])
        self.assertEqual(u2["decision"]["impact"], "All mutations use os.replace")

        # Deleting D-001 fails without --force because D-002 supersedes it
        self.run_cli("delete", "D-001", "--change", "wave-1-phase-1-core", expect_ok=False)

        # Delete D-002 then delete D-001 succeeds and updates INDEX.md
        self.run_cli("delete", "D-002", "--change", "wave-1-phase-1-core", "--json")
        self.run_cli("delete", "D-001", "--change", "wave-1-phase-1-core", "--json")

        l_empty = json.loads(
            self.run_cli("list", "--change", "wave-1-phase-1-core", "--json").stdout
        )
        self.assertEqual(l_empty["count"], 0)
        index_text = (
            self.openspec_dir / "changes" / "wave-1-phase-1-core" / "decisions" / "INDEX.md"
        ).read_text(encoding="utf-8")
        self.assertIn("_No decisions recorded._", index_text)

    def test_error_cases(self) -> None:
        # Mode/actor mismatch: unattended + human
        self.run_cli(
            "add",
            "--change",
            "wave-1-phase-1-core",
            "--title",
            "Invalid pairing",
            "--mode",
            "unattended",
            "--actor",
            "human",
            "--stage",
            "planning",
            "--choice",
            "X",
            "--why",
            "Y",
            expect_ok=False,
        )

        # Mode/actor mismatch: attended + agent
        self.run_cli(
            "add",
            "--change",
            "wave-1-phase-1-core",
            "--title",
            "Invalid pairing 2",
            "--mode",
            "attended",
            "--actor",
            "agent",
            "--stage",
            "planning",
            "--choice",
            "X",
            "--why",
            "Y",
            expect_ok=False,
        )

        # Supersedes nonexistent ID
        self.run_cli(
            "add",
            "--change",
            "wave-1-phase-1-core",
            "--title",
            "Missing supersede target",
            "--mode",
            "unattended",
            "--actor",
            "agent",
            "--stage",
            "planning",
            "--choice",
            "X",
            "--why",
            "Y",
            "--supersedes",
            "D-999",
            expect_ok=False,
        )

        # Unknown change name
        self.run_cli(
            "add",
            "--change",
            "does-not-exist",
            "--title",
            "Unknown change",
            "--mode",
            "unattended",
            "--actor",
            "agent",
            "--stage",
            "planning",
            "--choice",
            "X",
            "--why",
            "Y",
            expect_ok=False,
        )

        # Path traversal attempt in session id
        self.run_cli(
            "add",
            "--session",
            "../escape",
            "--title",
            "Bad session",
            "--mode",
            "attended",
            "--actor",
            "human",
            "--stage",
            "explore",
            "--choice",
            "X",
            "--why",
            "Y",
            expect_ok=False,
        )

        # Missing openspec dir
        with tempfile.TemporaryDirectory() as no_openspec:
            self.run_cli("list", "--all", cwd=Path(no_openspec), expect_ok=False)

        # Empty choice/why rejected
        self.run_cli(
            "add",
            "--general",
            "--title",
            "Empty choice",
            "--mode",
            "attended",
            "--actor",
            "human",
            "--stage",
            "general",
            "--choice",
            "   ",
            "--why",
            "Valid why",
            expect_ok=False,
        )

    def _add_valid_decision(
        self,
        scope_args: list[str],
        title: str = "Sample choice",
        mode: str = "attended",
        actor: str = "human",
        stage: str = "planning",
        choice: str = "Use option A",
        why: str = "Simplest and clearest",
        extra: list[str] | None = None,
    ) -> dict:
        cmd = [
            "add",
            *scope_args,
            "--title",
            title,
            "--mode",
            mode,
            "--actor",
            actor,
            "--stage",
            stage,
            "--choice",
            choice,
            "--why",
            why,
            "--json",
        ]
        if extra:
            cmd.extend(extra)
        proc = self.run_cli(*cmd)
        return json.loads(proc.stdout)["decision"]

    def test_validate_strict_pass_and_every_failure_mode(self) -> None:
        self._add_valid_decision(["--change", "wave-1-phase-1-core"], title="Valid attended")
        self._add_valid_decision(
            ["--change", "wave-1-phase-1-core"],
            title="Valid unattended",
            mode="unattended",
            actor="agent",
            stage="dispatch",
        )
        ok = self.run_cli("validate", "--change", "wave-1-phase-1-core", "--strict", "--json")
        self.assertTrue(json.loads(ok.stdout)["valid"])

        decisions_dir = self.openspec_dir / "changes" / "wave-1-phase-1-core" / "decisions"

        # 1. Stale INDEX.md
        index_path = decisions_dir / "INDEX.md"
        original_index = index_path.read_text(encoding="utf-8")
        index_path.write_text("# Stale\n", encoding="utf-8")
        bad = self.run_cli(
            "validate", "--change", "wave-1-phase-1-core", "--strict", "--json", expect_ok=False
        )
        self.assertTrue(any("Stale INDEX.md" in v for v in json.loads(bad.stdout)["violations"]))

        # 2. Missing INDEX.md
        index_path.unlink()
        bad = self.run_cli(
            "validate", "--change", "wave-1-phase-1-core", "--strict", "--json", expect_ok=False
        )
        self.assertTrue(any("Missing INDEX.md" in v for v in json.loads(bad.stdout)["violations"]))
        index_path.write_text(original_index, encoding="utf-8")

        # Helper to run isolated corruption check
        def check_corrupt_file(filename: str, content: str, expected_substring: str) -> None:
            bad_file = decisions_dir / filename
            bad_file.write_text(content, encoding="utf-8")
            try:
                proc = self.run_cli(
                    "validate",
                    "--change",
                    "wave-1-phase-1-core",
                    "--strict",
                    "--json",
                    expect_ok=False,
                )
                violations = json.loads(proc.stdout)["violations"]
                self.assertTrue(
                    any(expected_substring in v for v in violations),
                    f"Expected '{expected_substring}' in violations: {violations}",
                )
            finally:
                bad_file.unlink()

        base = (
            "---\n"
            "id: D-003\n"
            "title: Test\n"
            "mode: unattended\n"
            "actor: agent\n"
            "stage: planning\n"
            "status: active\n"
            "scope: change:wave-1-phase-1-core\n"
            "created_at: 2026-12-12T08:00:00Z\n"
            "---\n\n"
            "## Choice\nDo X\n\n"
            "## Why\nBecause Y\n"
        )

        # 3. Bad filename pattern
        check_corrupt_file("bad-name.md", base, "Invalid decision filename")

        # 4. Filename/ID mismatch
        check_corrupt_file("D-009-mismatch.md", base, "does not match frontmatter id")

        # 5. Invalid enum (stage)
        check_corrupt_file("D-003-bad-stage.md", base.replace("stage: planning", "stage: bogus"), "Invalid stage")

        # 6. Mode/actor inconsistency
        check_corrupt_file(
            "D-003-bad-pair.md",
            base.replace("actor: agent", "actor: human"),
            "Mode/actor mismatch",
        )

        # 7. Missing required ## Why section
        check_corrupt_file(
            "D-003-no-why.md",
            base.replace("## Why\nBecause Y\n", ""),
            "Missing required section '## Why'",
        )

        # 8. Empty optional ## Alternatives section
        check_corrupt_file(
            "D-003-empty-alt.md",
            base + "\n## Alternatives\n   \n",
            "Optional section '## Alternatives' is present but empty",
        )

        # 9. Supersedes unknown ID
        check_corrupt_file(
            "D-003-bad-sup.md",
            base.replace("created_at: 2026-12-12T08:00:00Z\n", "created_at: 2026-12-12T08:00:00Z\nsupersedes: D-999\n"),
            "references unknown decision 'D-999'",
        )

        # 10. Self-referential supersedes
        check_corrupt_file(
            "D-003-self-sup.md",
            base.replace("created_at: 2026-12-12T08:00:00Z\n", "created_at: 2026-12-12T08:00:00Z\nsupersedes: D-003\n"),
            "cannot supersede itself",
        )

        # 11. Duplicate ID
        check_corrupt_file(
            "D-001-duplicate.md",
            base.replace("id: D-003", "id: D-001"),
            "Duplicate decision ID 'D-001'",
        )

        # 12. Scope mismatch
        check_corrupt_file(
            "D-003-wrong-scope.md",
            base.replace("scope: change:wave-1-phase-1-core", "scope: general"),
            "Scope mismatch",
        )

    def test_promote_session_to_change_and_general(self) -> None:
        # Seed existing D-001 in target change so promotion must re-allocate sequential IDs
        self._add_valid_decision(["--change", "wave-1-phase-1-core"], title="Existing change decision")

        # Seed session decisions (including a supersedes link D-002 -> D-001)
        self._add_valid_decision(["--session", "explore-1"], title="Session initial idea", stage="explore")
        self._add_valid_decision(
            ["--session", "explore-1"],
            title="Session refined idea",
            stage="explore",
            extra=["--supersedes", "D-001"],
        )

        # Promote all from session to change (removing from session)
        promo = json.loads(
            self.run_cli(
                "promote",
                "--from-session",
                "explore-1",
                "--to-change",
                "wave-1-phase-1-core",
                "--all",
                "--json",
            ).stdout
        )
        self.assertEqual([m["to_id"] for m in promo["promoted"]], ["D-002", "D-003"])

        # Verify supersedes was remapped from D-001 -> D-002 and scope updated
        d3 = json.loads(
            self.run_cli("get", "D-003", "--change", "wave-1-phase-1-core", "--json").stdout
        )
        self.assertEqual(d3["supersedes"], "D-002")
        self.assertEqual(d3["scope"], "change:wave-1-phase-1-core")

        # Source session should now have 0 decisions and valid INDEX.md
        rem = json.loads(self.run_cli("list", "--session", "explore-1", "--json").stdout)
        self.assertEqual(rem["count"], 0)

        # Promote to --to-general with --ids and --keep-session
        self._add_valid_decision(["--session", "explore-2"], title="Keep me", stage="explore")
        self._add_valid_decision(["--session", "explore-2"], title="Promote me", stage="explore")
        promo_gen = json.loads(
            self.run_cli(
                "promote",
                "--from-session",
                "explore-2",
                "--to-general",
                "--ids",
                "D-002",
                "--keep-session",
                "--json",
            ).stdout
        )
        self.assertEqual(promo_gen["to_scope"], "general")
        self.assertEqual(promo_gen["promoted"][0]["to_id"], "D-001")
        # Both source records remain because --keep-session was passed
        still_there = json.loads(self.run_cli("list", "--session", "explore-2", "--json").stdout)
        self.assertEqual(still_there["count"], 2)

        # Everything passes strict --all validation
        self.run_cli("validate", "--all", "--strict")

    def test_sync_active_archived_and_post_archive_append(self) -> None:
        # Active change sync
        self._add_valid_decision(["--change", "wave-1-phase-1-core"], title="Plan choice")
        self._add_valid_decision(
            ["--change", "wave-1-phase-1-core"],
            title="Dispatch choice",
            mode="unattended",
            actor="agent",
            stage="dispatch",
        )

        sync1 = json.loads(self.run_cli("sync", "--change", "wave-1-phase-1-core", "--json").stdout)
        self.assertEqual(sync1["copied"], ["D-001", "D-002"])
        self.assertEqual(sync1["total"], 2)

        # Idempotent re-sync produces zero copies/updates
        sync2 = json.loads(self.run_cli("sync", "--change", "wave-1-phase-1-core", "--json").stdout)
        self.assertEqual(sync2["copied"], [])
        self.assertEqual(sync2["updated"], [])
        self.assertEqual(sync2["unchanged"], ["D-001", "D-002"])

        # Simulate OpenSpec archive moving openspec/changes/wave-1-phase-1-core -> archive/2026-12-12-...
        archived_dest = self.openspec_dir / "changes" / "archive" / "2026-12-12-wave-1-phase-1-core"
        (self.openspec_dir / "changes" / "wave-1-phase-1-core").rename(archived_dest)

        # Post-archive Step 4 append goes directly to openspec/decisions/<change>/
        step4 = self._add_valid_decision(
            ["--change", "wave-1-phase-1-core"],
            title="Auto-commit simple footprint",
            mode="unattended",
            actor="agent",
            stage="commit",
        )
        self.assertEqual(step4["id"], "D-003")
        self.assertEqual(
            Path(step4["file"]).parent,
            (self.openspec_dir / "decisions" / "wave-1-phase-1-core").resolve(),
        )

        # Syncing from archived change preserves post-archive D-003 and stays idempotent
        sync3 = json.loads(self.run_cli("sync", "--change", "wave-1-phase-1-core", "--json").stdout)
        self.assertEqual(sync3["total"], 3)
        self.assertEqual(sync3["unchanged"], ["D-001", "D-002"])

        # Pre-sync strict validation failure aborts without touching destination
        bad_change = "wave-2-broken"
        (self.openspec_dir / "changes" / bad_change / "decisions").mkdir(parents=True)
        (self.openspec_dir / "changes" / bad_change / "decisions" / "D-001-broken.md").write_text(
            "---\nid: D-001\n---\n", encoding="utf-8"
        )
        self.run_cli("sync", "--change", bad_change, expect_ok=False)
        self.assertFalse((self.openspec_dir / "decisions" / bad_change).exists())

        # Remove broken change dir so --all validation passes cleanly
        for p in (self.openspec_dir / "changes" / bad_change / "decisions").iterdir():
            p.unlink()
        (self.openspec_dir / "changes" / bad_change / "decisions").rmdir()
        self.run_cli("validate", "--all", "--strict")

    def test_summary_markdown_json_and_empty_state(self) -> None:
        # Empty state when no unattended decisions exist
        empty_md = self.run_cli(
            "summary",
            "--change",
            "wave-1-phase-1-core",
            "--mode",
            "unattended",
            "--markdown",
        ).stdout
        self.assertIn("Unattended Decisions Digest", empty_md)
        self.assertIn("No unattended decisions recorded", empty_md)

        # Add mixed attended and unattended decisions
        self._add_valid_decision(
            ["--change", "wave-1-phase-1-core"],
            title="Human architecture call",
            mode="attended",
            actor="human",
            stage="planning",
        )
        self._add_valid_decision(
            ["--change", "wave-1-phase-1-core"],
            title="Auto-dispatch Hybrid split",
            mode="unattended",
            actor="agent",
            stage="dispatch",
            choice="Run 1 flash subagent",
            why="4 sequential tasks with no overlap",
        )

        digest_md = self.run_cli(
            "summary",
            "--change",
            "wave-1-phase-1-core",
            "--mode",
            "unattended",
            "--markdown",
        ).stdout
        self.assertIn("D-002", digest_md)
        self.assertIn("Auto-dispatch Hybrid split", digest_md)
        self.assertIn("Run 1 flash subagent", digest_md)
        self.assertIn("4 sequential tasks with no overlap", digest_md)
        self.assertNotIn("Human architecture call", digest_md)

        digest_json = json.loads(
            self.run_cli(
                "summary",
                "--change",
                "wave-1-phase-1-core",
                "--mode",
                "unattended",
                "--json",
            ).stdout
        )
        self.assertEqual(digest_json["count"], 1)
        self.assertEqual(digest_json["decisions"][0]["id"], "D-002")

    def test_epic_scoped_wave_naming_lifecycle(self) -> None:
        change_name = "epic-1-do-stuff-wave-1-phase-1-setup"
        change_dir = self.openspec_dir / "changes" / change_name
        change_dir.mkdir(parents=True)

        # Add D-001 under the epic-scoped phase change
        added = json.loads(
            self.run_cli(
                "add",
                "--change",
                change_name,
                "--title",
                "Adopt epic-scoped wave naming",
                "--mode",
                "attended",
                "--actor",
                "human",
                "--stage",
                "planning",
                "--choice",
                "Prefix waves and phases with epic-<E>-<short-name>",
                "--why",
                "Keeps all waves and phases grouped per epic",
                "--json",
            ).stdout
        )
        self.assertEqual(added["decision"]["id"], "D-001")
        created_path = Path(added["decision"]["file"])
        self.assertTrue(created_path.is_file())
        self.assertEqual(created_path.parent, (change_dir / "decisions").resolve())

        # List decisions for the epic-scoped change
        listed = json.loads(
            self.run_cli("list", "--change", change_name, "--json").stdout
        )
        self.assertEqual(listed["count"], 1)
        self.assertEqual(listed["decisions"][0]["id"], "D-001")

        # Validate active epic-scoped change strictly
        self.run_cli("validate", "--change", change_name, "--strict")

        # Simulate archive move to YYYY-MM-DD-<change_name>
        archived_dir = (
            self.openspec_dir / "changes" / "archive" / f"2026-12-16-{change_name}"
        )
        change_dir.rename(archived_dir)

        # Sync archived change into durable openspec/decisions/<change_name>/
        synced = json.loads(
            self.run_cli("sync", "--change", change_name, "--json").stdout
        )
        self.assertEqual(synced["copied"], ["D-001"])
        self.assertEqual(synced["total"], 1)

        durable_dir = (self.openspec_dir / "decisions" / change_name).resolve()
        self.assertTrue((durable_dir / "INDEX.md").is_file())
        self.assertTrue((durable_dir / created_path.name).is_file())

        # Validate both the synced change and all scopes strictly
        self.run_cli("validate", "--change", change_name, "--strict")
        self.run_cli("validate", "--all", "--strict")

    def test_summary_auto_compact_threshold_and_verbosity_flags(self) -> None:
        change = "wave-1-phase-1-core"
        # Seed 10 decisions (threshold boundary N=10 -> full 1-line rationale bullets)
        for idx in range(1, 11):
            mode = "unattended" if idx % 2 == 0 else "attended"
            actor = "agent" if mode == "unattended" else "human"
            extra = ["--supersedes", "D-001"] if idx == 2 else None
            self._add_valid_decision(
                ["--change", change],
                title=f"Decision {idx:02d}",
                mode=mode,
                actor=actor,
                stage="planning" if idx <= 5 else "implementation",
                choice=f"Choice {idx:02d}",
                why=f"Rationale {idx:02d}",
                extra=extra,
            )

        # N=10: default summary shows full rationale and does NOT trigger auto-compact
        s10 = self.run_cli("summary", "--change", change, "--markdown").stdout
        self.assertIn("## Decisions Summary", s10)
        self.assertNotIn("compact; pass --full for rationale", s10)
        self.assertIn("Rationale 01", s10)
        self.assertIn("Rationale 10", s10)
        self.assertIn("[superseded]", s10)
        self.assertNotIn("[active]", s10)
        self.assertIn("attended/human", s10)

        # --mode filter omits redundant mode token in non-compact bullets
        s10_unattended = self.run_cli(
            "summary", "--change", change, "--mode", "unattended", "--markdown"
        ).stdout
        self.assertIn("## Unattended Decisions Digest", s10_unattended)
        self.assertIn("(planning, agent)", s10_unattended)
        self.assertNotIn("unattended/agent", s10_unattended)

        # Explicit --compact on N<=10 forces compact 1-line bullets without rationale
        s10_compact = self.run_cli(
            "summary", "--change", change, "--markdown", "--compact"
        ).stdout
        self.assertIn("compact; pass --full for rationale", s10_compact)
        self.assertIn("- D-001 (planning) [superseded] Decision 01: Choice 01", s10_compact)
        self.assertNotIn("Rationale 01", s10_compact)

        # Add 11th decision -> N=11 auto-switches to compact mode
        self._add_valid_decision(
            ["--change", change],
            title="Decision 11",
            mode="unattended",
            actor="agent",
            stage="verification",
            choice="Choice 11",
            why="Rationale 11",
        )
        s11 = self.run_cli("summary", "--change", change, "--markdown").stdout
        self.assertIn("(11; compact; pass --full for rationale)", s11)
        self.assertIn("- D-011 (verification) Decision 11: Choice 11", s11)
        self.assertNotIn("Rationale 11", s11)

        # Explicit --full on N>10 restores full rationale bullets
        s11_full = self.run_cli(
            "summary", "--change", change, "--markdown", "--full"
        ).stdout
        self.assertNotIn("compact; pass --full for rationale", s11_full)
        self.assertIn("Rationale 11", s11_full)

        # Mutual exclusion of --compact and --full
        self.run_cli(
            "summary", "--change", change, "--compact", "--full", expect_ok=False
        )

        # Multi-scope summary includes scope prefix
        self._add_valid_decision(["--general"], title="General rule", stage="general")
        s_all = self.run_cli("summary", "--all", "--markdown").stdout
        self.assertIn("change:wave-1-phase-1-core | D-001", s_all)
        self.assertIn("general | D-001", s_all)

    def test_list_single_vs_multi_scope_compact_limit_and_active_only(self) -> None:
        change = "wave-1-phase-1-core"
        self._add_valid_decision(["--change", change], title="First active", stage="explore")
        self._add_valid_decision(
            ["--change", change],
            title="Superseding second",
            mode="unattended",
            actor="agent",
            stage="planning",
            extra=["--supersedes", "D-001"],
        )
        self._add_valid_decision(
            ["--change", change],
            title="Reverted third",
            stage="implementation",
            extra=["--status", "reverted"],
        )
        self._add_valid_decision(["--general"], title="General item", stage="general")

        # Single-scope list: header once, compact pipe rows, only non-active tagged
        l_single = self.run_cli("list", "--change", change).stdout
        lines = l_single.strip().splitlines()
        self.assertEqual(lines[0], f"Scope: `change:{change}` (3)")
        self.assertEqual(len(lines), 4)
        self.assertEqual(lines[1], "D-001 | explore | attended/human | First active [superseded]")
        self.assertEqual(lines[2], "D-002 | planning | unattended/agent | Superseding second")
        self.assertEqual(lines[3], "D-003 | implementation | attended/human | Reverted third [reverted]")

        # Single-scope --compact
        l_single_compact = self.run_cli("list", "--change", change, "--compact").stdout
        compact_lines = l_single_compact.strip().splitlines()
        self.assertEqual(compact_lines[0], f"Scope: `change:{change}` (3)")
        self.assertEqual(compact_lines[1], "D-001 (explore) [superseded] First active")
        self.assertEqual(compact_lines[2], "D-002 (planning) Superseding second")

        # Multi-scope (--all and implicit all) retains scope prefix per row
        l_all = self.run_cli("list", "--all").stdout
        self.assertNotIn("Scope:", l_all)
        self.assertIn(f"change:{change} | D-002 | planning | unattended/agent | Superseding second", l_all)
        self.assertIn("general | D-001 | general | attended/human | General item", l_all)

        l_implicit_compact = self.run_cli("list", "--compact").stdout
        self.assertIn(f"change:{change} | D-001 (explore) [superseded] First active", l_implicit_compact)
        self.assertIn("general | D-001 (general) General item", l_implicit_compact)

        # --active-only on list and summary
        l_active = self.run_cli("list", "--change", change, "--active-only").stdout
        self.assertNotIn("D-001", l_active)
        self.assertNotIn("D-003", l_active)
        self.assertIn("D-002", l_active)

        s_active = self.run_cli("summary", "--change", change, "--active-only", "--json").stdout
        s_active_json = json.loads(s_active)
        self.assertEqual(s_active_json["count"], 1)
        self.assertEqual(s_active_json["decisions"][0]["id"], "D-002")
        self.assertEqual(s_active_json["filters"]["status"], "active")

        # Mutual exclusion of --active-only and --status
        self.run_cli("list", "--change", change, "--active-only", "--status", "active", expect_ok=False)
        self.run_cli("summary", "--change", change, "--active-only", "--status", "active", expect_ok=False)

        # --limit normal (no footer when K >= N) vs truncated (footer when K < N)
        l_exact = self.run_cli("list", "--change", change, "--limit", "3").stdout
        self.assertNotIn("omitted", l_exact)

        l_trunc = self.run_cli("list", "--change", change, "--limit", "2").stdout
        self.assertIn("D-001", l_trunc)
        self.assertIn("D-002", l_trunc)
        self.assertNotIn("D-003", l_trunc)
        self.assertIn("1 more decision(s) omitted (showing 2 of 3)", l_trunc)

        s_trunc = self.run_cli("summary", "--change", change, "--markdown", "--limit", "1").stdout
        self.assertIn("D-001", s_trunc)
        self.assertNotIn("D-002", s_trunc)
        self.assertIn("2 more decision(s) omitted (showing 1 of 3)", s_trunc)

        # Invalid --limit <= 0 rejected cleanly
        for bad_limit in ("0", "-3"):
            bad_list = self.run_cli("list", "--change", change, "--limit", bad_limit, expect_ok=False)
            self.assertIn("Invalid --limit", bad_list.stderr)
            bad_sum = self.run_cli("summary", "--change", change, "--limit", bad_limit, expect_ok=False)
            self.assertIn("Invalid --limit", bad_sum.stderr)

    def test_add_and_summary_inline_validate(self) -> None:
        change = "wave-1-phase-1-core"
        # Default add without --validate omits [valid] and "validated"
        p_default_text = self.run_cli(
            "add",
            "--change",
            change,
            "--title",
            "Default add text",
            "--mode",
            "attended",
            "--actor",
            "human",
            "--stage",
            "planning",
            "--choice",
            "A",
            "--why",
            "B",
        ).stdout
        self.assertNotIn("[valid]", p_default_text)

        p_default_json = json.loads(
            self.run_cli(
                "add",
                "--change",
                change,
                "--title",
                "Default add json",
                "--mode",
                "attended",
                "--actor",
                "human",
                "--stage",
                "planning",
                "--choice",
                "A",
                "--why",
                "B",
                "--json",
            ).stdout
        )
        self.assertNotIn("validated", p_default_json)

        # add --validate (text & JSON pass)
        p_val_text = self.run_cli(
            "add",
            "--change",
            change,
            "--title",
            "Validated text add",
            "--mode",
            "unattended",
            "--actor",
            "agent",
            "--stage",
            "implementation",
            "--choice",
            "Inline check",
            "--why",
            "Avoids extra subprocess",
            "--validate",
        ).stdout.strip()
        self.assertTrue(p_val_text.endswith("[valid]"))
        self.assertIn(f"openspec/changes/{change}/decisions/D-003-validated-text-add.md", p_val_text)

        p_val_json = json.loads(
            self.run_cli(
                "add",
                "--change",
                change,
                "--title",
                "Validated json add",
                "--mode",
                "unattended",
                "--actor",
                "agent",
                "--stage",
                "verification",
                "--choice",
                "Inline json check",
                "--why",
                "Schema stays compatible",
                "--validate",
                "--json",
            ).stdout
        )
        self.assertTrue(p_val_json["validated"])
        self.assertTrue(Path(p_val_json["decision"]["file"]).is_absolute())

        # summary --validate passes on clean scope
        s_ok = self.run_cli("summary", "--change", change, "--markdown", "--validate")
        self.assertIn("Validated json add", s_ok.stdout)

        # Corrupt scope with stray non-Markdown file AND filename/ID mismatch
        decisions_dir = self.openspec_dir / "changes" / change / "decisions"
        stray_file = decisions_dir / "notes.txt"
        stray_file.write_text("stray", encoding="utf-8")

        # summary --validate fails before printing any summary
        s_bad = self.run_cli(
            "summary", "--change", change, "--markdown", "--validate", expect_ok=False
        )
        self.assertEqual(s_bad.stdout, "")
        self.assertIn("Unexpected non-Markdown file 'notes.txt'", s_bad.stderr)

        # add --validate fails reporting the pre-existing violation
        a_bad = self.run_cli(
            "add",
            "--change",
            change,
            "--title",
            "Triggered validation error",
            "--mode",
            "unattended",
            "--actor",
            "agent",
            "--stage",
            "commit",
            "--choice",
            "X",
            "--why",
            "Y",
            "--validate",
            expect_ok=False,
        )
        self.assertIn("Unexpected non-Markdown file 'notes.txt'", a_bad.stderr)

        stray_file.unlink()
        self.run_cli("validate", "--change", change, "--strict")

    def test_concise_repo_relative_mutation_text_and_json_compat(self) -> None:
        change = "wave-1-phase-1-core"
        repo_prefix = str(self.repo_root.resolve())

        # add non-JSON uses repo-relative path
        add_out = self.run_cli(
            "add",
            "--change",
            change,
            "--title",
            "Relative add check",
            "--mode",
            "attended",
            "--actor",
            "human",
            "--stage",
            "planning",
            "--choice",
            "Rel path",
            "--why",
            "Concise output",
        ).stdout.strip()
        self.assertIn(f"openspec/changes/{change}/decisions/D-001-relative-add-check.md", add_out)
        self.assertNotIn(repo_prefix, add_out)

        # update non-JSON uses repo-relative path
        upd_out = self.run_cli(
            "update", "D-001", "--change", change, "--why", "Updated rationale"
        ).stdout.strip()
        self.assertEqual(
            upd_out,
            f"Updated D-001 in openspec/changes/{change}/decisions/D-001-relative-add-check.md",
        )
        self.assertNotIn(repo_prefix, upd_out)

        # update --json preserves absolute paths
        upd_json = json.loads(
            self.run_cli(
                "update", "D-001", "--change", change, "--why", "Updated rationale 2", "--json"
            ).stdout
        )
        self.assertTrue(Path(upd_json["decision"]["file"]).is_absolute())
        self.assertTrue(Path(upd_json["index"]).is_absolute())

        # sync non-JSON is 1 line with repo-relative destination
        sync_out = self.run_cli("sync", "--change", change).stdout.strip()
        self.assertEqual(len(sync_out.splitlines()), 1)
        self.assertEqual(
            sync_out,
            f"Synced '{change}' -> openspec/decisions/{change} (copied=1, updated=0, unchanged=0, total=1).",
        )
        self.assertNotIn(repo_prefix, sync_out)

        # delete non-JSON uses repo-relative path
        del_out = self.run_cli("delete", "D-001", "--change", change).stdout.strip()
        self.assertEqual(
            del_out,
            f"Deleted D-001 (openspec/changes/{change}/decisions/D-001-relative-add-check.md)",
        )
        self.assertNotIn(repo_prefix, del_out)

        # Already-synced branch (active change has no decisions/ dir, durable store exists)
        (self.openspec_dir / "changes" / change / "decisions" / "INDEX.md").unlink()
        (self.openspec_dir / "changes" / change / "decisions").rmdir()
        already_out = self.run_cli("sync", "--change", change).stdout.strip()
        self.assertEqual(len(already_out.splitlines()), 1)
        self.assertEqual(
            already_out,
            f"Already synced '{change}' -> openspec/decisions/{change} (1 decision(s)).",
        )
        self.assertNotIn(repo_prefix, already_out)

        # promote non-JSON is 1 line (both move and --keep-session)
        self._add_valid_decision(["--session", "s-rel"], title="Session item 1", stage="explore")
        self._add_valid_decision(["--session", "s-rel"], title="Session item 2", stage="explore")
        promo_keep = self.run_cli(
            "promote",
            "--from-session",
            "s-rel",
            "--to-change",
            change,
            "--ids",
            "D-001",
            "--keep-session",
        ).stdout.strip()
        self.assertEqual(len(promo_keep.splitlines()), 1)
        self.assertEqual(
            promo_keep,
            f"Promoted 1 decision(s) session:s-rel -> change:{change} (D-001->D-001) [kept session].",
        )

        promo_move = self.run_cli(
            "promote",
            "--from-session",
            "s-rel",
            "--to-general",
            "--all",
        ).stdout.strip()
        self.assertEqual(len(promo_move.splitlines()), 1)
        self.assertEqual(
            promo_move,
            "Promoted 2 decision(s) session:s-rel -> general (D-001->D-001, D-002->D-002).",
        )


if __name__ == "__main__":
    unittest.main()
