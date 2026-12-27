#!/usr/bin/env python3
"""Unit and CLI subprocess tests for skills/plan-roadmap/scripts/roadmap.py."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT_DIR = Path(__file__).resolve().parent
SCRIPT_PATH = SCRIPT_DIR / "roadmap.py"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import roadmap  # noqa: E402


class RoadmapYamlEngineTests(unittest.TestCase):
    def test_yaml_round_trip_with_special_characters(self) -> None:
        sample = {
            "version": 1,
            "project": 'Acme: "Core" #1 | Pipeline',
            "vision": "Deliver fast, deterministic planning: zero-deps & safe!",
            "non_goals": [
                "No third-party YAML deps: keep stdlib only",
                "true",
                "null",
                "123",
                'Quotes "inside" and backslash \\ test',
            ],
            "updated_at": "2026-12-27T11:20:00Z",
            "milestones": [
                {
                    "id": "M-001",
                    "title": "Phase 1: Core | CLI",
                    "status": "active",
                    "summary": "Summary with: colon, #hash, and 'single' quotes",
                    "depends_on": [],
                    "parked_reason": None,
                    "parked_at": None,
                },
                {
                    "id": "M-002",
                    "title": "Phase 2",
                    "status": "planned",
                    "summary": "",
                    "depends_on": ["M-001"],
                    "parked_reason": None,
                    "parked_at": None,
                },
            ],
            "epics": [
                {
                    "id": "RE-001",
                    "title": "Build CLI: v1",
                    "milestone": "M-001",
                    "status": "active",
                    "summary": "Line 1\nLine 2 with | pipe",
                    "change": "epic-1-cli",
                    "depends_on": [],
                    "from_milestone": None,
                    "parked_reason": None,
                    "parked_at": None,
                }
            ],
            "parking_log": [
                {
                    "id": "RE-001",
                    "action": "park",
                    "at": "2026-12-27T11:19:00Z",
                    "reason": 'Paused: "urgent" #hotfix',
                    "from_milestone": "M-001",
                    "to_milestone": None,
                    "to_status": "parked",
                }
            ],
        }
        rendered = roadmap.render_roadmap_yaml(sample)
        parsed, errors = roadmap.parse_roadmap_yaml(rendered, source="roadmap.yaml")
        self.assertEqual(errors, [])
        self.assertEqual(parsed, sample)

    def test_yaml_parser_reports_file_and_line_errors(self) -> None:
        bad_yaml = "\n".join(
            [
                "version: 1",
                "\tproject: bad-tab",
                'vision: "unclosed quote',
                "   non_goals: []",
                "milestones: &anchor []",
            ]
        )
        _, errors = roadmap.parse_roadmap_yaml(bad_yaml, source="openspec/roadmap/roadmap.yaml")
        self.assertGreaterEqual(len(errors), 4)
        self.assertTrue(any("roadmap.yaml:2:" in e and "Tab" in e for e in errors))
        self.assertTrue(any("roadmap.yaml:3:" in e and "Unclosed quote" in e for e in errors))
        self.assertTrue(any("roadmap.yaml:4:" in e and "Invalid indentation" in e for e in errors))
        self.assertTrue(any("roadmap.yaml:5:" in e and "anchors" in e for e in errors))

    def test_yaml_parser_accepts_inline_lists_and_comments(self) -> None:
        text = """# Roadmap header comment
version: 1
project: "Demo"
vision: "Ship cleanly" # trailing comment
non_goals: ["Scope creep", 'Single ''quoted''']
updated_at: "2026-12-27T11:20:00Z"
milestones:
  - id: M-001
    title: "First"
    status: planned
    summary: ""
    depends_on: []
    parked_reason: null
    parked_at: ~
epics: []
parking_log: []
"""
        parsed, errors = roadmap.parse_roadmap_yaml(text, source="inline.yaml")
        self.assertEqual(errors, [])
        self.assertEqual(parsed["non_goals"], ["Scope creep", "Single 'quoted'"])
        self.assertIsNone(parsed["milestones"][0]["parked_at"])


class RoadmapCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.repo_root = Path(self._tmp.name)
        self.openspec_dir = self.repo_root / "openspec"
        self.openspec_dir.mkdir(parents=True, exist_ok=True)
        (self.openspec_dir / "changes" / "archive").mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_cli(
        self,
        *args: str,
        use_openspec_flag: bool = True,
        cwd: Path | None = None,
    ) -> subprocess.CompletedProcess[str]:
        cmd = [sys.executable, str(SCRIPT_PATH)]
        if use_openspec_flag:
            cmd.extend(["--openspec-dir", str(self.openspec_dir)])
        cmd.extend(args)
        return subprocess.run(
            cmd,
            cwd=str(cwd or self.repo_root),
            capture_output=True,
            text=True,
            check=False,
        )

    def init_default_roadmap(self) -> None:
        res = self.run_cli(
            "init",
            "--project",
            "OpenSpec Flow",
            "--vision",
            "Structured spec-driven delivery",
            "--non-goal",
            "Third-party runtime dependencies",
            "--json",
        )
        self.assertEqual(res.returncode, 0, res.stderr)

    def test_init_show_render_and_auto_discovery(self) -> None:
        # Auto-discovery from nested subdirectory
        nested = self.repo_root / "a" / "b"
        nested.mkdir(parents=True)
        res = self.run_cli(
            "init",
            "--project",
            "Demo | App",
            "--vision",
            "Fast local-first CLI",
            "--non-goal",
            "Cloud lock-in",
            "--json",
            use_openspec_flag=False,
            cwd=nested,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        payload = json.loads(res.stdout)
        self.assertEqual(payload["action"], "init")
        self.assertTrue((self.openspec_dir / "roadmap" / "roadmap.yaml").is_file())
        self.assertTrue((self.openspec_dir / "roadmap" / "ROADMAP.md").is_file())

        # Refuses overwrite without --force
        dup = self.run_cli("init", "--project", "Other", "--vision", "Other")
        self.assertNotEqual(dup.returncode, 0)
        self.assertIn("--force", dup.stderr)

        # Overwrites with --force
        forced = self.run_cli("init", "--project", "Demo | App", "--vision", "New vision", "--force")
        self.assertEqual(forced.returncode, 0, forced.stderr)

        # show text and --json
        show_txt = self.run_cli("show")
        self.assertEqual(show_txt.returncode, 0, show_txt.stderr)
        self.assertIn("Project: Demo | App", show_txt.stdout)

        show_json = self.run_cli("show", "--json")
        self.assertEqual(show_json.returncode, 0, show_json.stderr)
        show_data = json.loads(show_json.stdout)
        self.assertEqual(show_data["roadmap"]["vision"], "New vision")

        # Repeated render is byte-identical and passes validate --strict
        r1 = self.run_cli("render", "--json")
        self.assertEqual(r1.returncode, 0, r1.stderr)
        md_bytes_1 = (self.openspec_dir / "roadmap" / "ROADMAP.md").read_bytes()
        r2 = self.run_cli("render")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        md_bytes_2 = (self.openspec_dir / "roadmap" / "ROADMAP.md").read_bytes()
        self.assertEqual(md_bytes_1, md_bytes_2)

        val = self.run_cli("validate", "--strict", "--json")
        self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
        self.assertTrue(json.loads(val.stdout)["valid"])

    def test_milestone_and_epic_lifecycle_link_complete_and_move(self) -> None:
        self.init_default_roadmap()

        m1 = self.run_cli(
            "milestone", "add", "--title", "Foundation", "--summary", "Core CLI", "--json"
        )
        self.assertEqual(m1.returncode, 0, m1.stderr)
        self.assertEqual(json.loads(m1.stdout)["milestone"]["id"], "M-001")

        m2 = self.run_cli(
            "milestone", "add", "--title", "Integrations", "--depends-on", "M-001", "--json"
        )
        self.assertEqual(m2.returncode, 0, m2.stderr)
        self.assertEqual(json.loads(m2.stdout)["milestone"]["id"], "M-002")

        e1 = self.run_cli(
            "epic", "add", "--milestone", "M-001", "--title", "Roadmap | CLI", "--json"
        )
        self.assertEqual(e1.returncode, 0, e1.stderr)
        self.assertEqual(json.loads(e1.stdout)["epic"]["id"], "RE-001")

        e2 = self.run_cli(
            "epic",
            "add",
            "--milestone",
            "M-001",
            "--title",
            "Skill Docs",
            "--depends-on",
            "RE-001",
            "--json",
        )
        self.assertEqual(e2.returncode, 0, e2.stderr)
        self.assertEqual(json.loads(e2.stdout)["epic"]["id"], "RE-002")

        # Update milestone and epic
        upd_m = self.run_cli("milestone", "update", "M-002", "--summary", "Hooks & CI")
        self.assertEqual(upd_m.returncode, 0, upd_m.stderr)
        upd_e = self.run_cli("epic", "update", "RE-002", "--title", "Skill & Hooks")
        self.assertEqual(upd_e.returncode, 0, upd_e.stderr)

        # Link RE-001 -> auto-promotes M-001 from planned to active
        (self.openspec_dir / "changes" / "epic-4-flow-restructure").mkdir(parents=True)
        link = self.run_cli(
            "epic", "link", "RE-001", "--change", "epic-4-flow-restructure", "--json"
        )
        self.assertEqual(link.returncode, 0, link.stderr)
        link_payload = json.loads(link.stdout)
        self.assertEqual(link_payload["epic"]["status"], "active")
        self.assertEqual(link_payload["promoted_milestone"], "M-001")

        # Duplicate link refused
        dup_link = self.run_cli(
            "epic", "link", "RE-002", "--change", "epic-4-flow-restructure"
        )
        self.assertNotEqual(dup_link.returncode, 0)

        # Move RE-002 from M-001 to M-002
        mv = self.run_cli("epic", "move", "RE-002", "--to", "M-002", "--json")
        self.assertEqual(mv.returncode, 0, mv.stderr)
        self.assertEqual(json.loads(mv.stdout)["to_milestone"], "M-002")

        # Cannot mark M-001 done while RE-001 is active
        bad_done = self.run_cli("milestone", "status", "M-001", "done")
        self.assertNotEqual(bad_done.returncode, 0)

        # Silent no-op on epic complete --change for unlinked change
        noop = self.run_cli("epic", "complete", "--change", "epic-99-untracked", "--json")
        self.assertEqual(noop.returncode, 0, noop.stderr)
        self.assertFalse(json.loads(noop.stdout)["matched"])

        # Complete RE-001 via --change
        comp = self.run_cli("epic", "complete", "--change", "epic-4-flow-restructure", "--json")
        self.assertEqual(comp.returncode, 0, comp.stderr)
        comp_data = json.loads(comp.stdout)
        self.assertTrue(comp_data["matched"])
        self.assertFalse(comp_data["already_done"])
        self.assertEqual(comp_data["epic"]["status"], "done")
        self.assertEqual(comp_data["epic"]["change"], "epic-4-flow-restructure")

        # Idempotent second complete
        comp2 = self.run_cli("epic", "complete", "RE-001", "--json")
        self.assertEqual(comp2.returncode, 0, comp2.stderr)
        self.assertTrue(json.loads(comp2.stdout)["already_done"])

        # Now M-001 can be marked done
        m1_done = self.run_cli("milestone", "status", "M-001", "done")
        self.assertEqual(m1_done.returncode, 0, m1_done.stderr)

        # Archive the OpenSpec change and confirm validate --strict passes
        (self.openspec_dir / "changes" / "epic-4-flow-restructure").rmdir()
        (self.openspec_dir / "changes" / "archive" / "2026-12-27-epic-4-flow-restructure").mkdir(
            parents=True
        )
        val = self.run_cli("validate", "--strict", "--json")
        self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
        self.assertTrue(json.loads(val.stdout)["valid"])

        # Check escaped pipe in ROADMAP.md
        md_text = (self.openspec_dir / "roadmap" / "ROADMAP.md").read_text(encoding="utf-8")
        self.assertIn("Roadmap \\| CLI", md_text)

    def test_active_parking_guard_and_parked_dependency_validation(self) -> None:
        self.init_default_roadmap()
        self.run_cli("milestone", "add", "--title", "M1")
        self.run_cli("epic", "add", "--milestone", "M-001", "--title", "E1")
        self.run_cli("epic", "add", "--milestone", "M-001", "--title", "E2", "--depends-on", "RE-001")
        (self.openspec_dir / "changes" / "epic-1-e1").mkdir(parents=True)
        self.run_cli("epic", "link", "RE-001", "--change", "epic-1-e1")

        yaml_path = self.openspec_dir / "roadmap" / "roadmap.yaml"
        md_path = self.openspec_dir / "roadmap" / "ROADMAP.md"
        before_yaml = yaml_path.read_text(encoding="utf-8")
        before_md = md_path.read_text(encoding="utf-8")

        # Parking active RE-001 without --force fails without mutating disk
        blocked = self.run_cli("epic", "park", "RE-001", "--reason", "deferring")
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("--force", blocked.stderr)
        self.assertEqual(yaml_path.read_text(encoding="utf-8"), before_yaml)
        self.assertEqual(md_path.read_text(encoding="utf-8"), before_md)

        # Forced park succeeds
        forced = self.run_cli(
            "epic", "park", "RE-001", "--force", "--reason", "paused for urgent work", "--json"
        )
        self.assertEqual(forced.returncode, 0, forced.stderr)
        self.assertEqual(json.loads(forced.stdout)["epic"]["status"], "parked")

        # Normal validate emits warning (exit 0)
        val_normal = self.run_cli("validate", "--json")
        self.assertEqual(val_normal.returncode, 0, val_normal.stderr)
        val_normal_data = json.loads(val_normal.stdout)
        self.assertTrue(val_normal_data["valid"])
        self.assertTrue(any("RE-002 -> RE-001" in w for w in val_normal_data["warnings"]))

        # Strict validate exits non-zero citing RE-002 -> RE-001
        val_strict = self.run_cli("validate", "--strict", "--json")
        self.assertNotEqual(val_strict.returncode, 0)
        val_strict_data = json.loads(val_strict.stdout)
        self.assertFalse(val_strict_data["valid"])
        self.assertTrue(any("RE-002 -> RE-001" in e for e in val_strict_data["errors"]))

        # Unparking RE-001 restores it to active (since change is still set) and appends to parking_log
        unpark = self.run_cli(
            "epic", "unpark", "RE-001", "--milestone", "M-001", "--reason", "back in scope", "--json"
        )
        self.assertEqual(unpark.returncode, 0, unpark.stderr)
        unpark_data = json.loads(unpark.stdout)
        self.assertEqual(unpark_data["epic"]["status"], "active")
        self.assertIsNone(unpark_data["epic"]["from_milestone"])
        self.assertIsNone(unpark_data["epic"]["parked_reason"])

        # parking-lot --history shows both park and unpark events
        pl = self.run_cli("parking-lot", "--history", "--json")
        self.assertEqual(pl.returncode, 0, pl.stderr)
        pl_data = json.loads(pl.stdout)
        self.assertEqual(pl_data["parked_epics"], [])
        self.assertEqual([e["action"] for e in pl_data["parking_log"]], ["park", "unpark"])

    def test_milestone_cascade_park_and_unpark(self) -> None:
        self.init_default_roadmap()
        self.run_cli("milestone", "add", "--title", "Core")
        self.run_cli("milestone", "add", "--title", "Future")
        self.run_cli("epic", "add", "--milestone", "M-002", "--title", "Untouched A")
        self.run_cli("epic", "add", "--milestone", "M-002", "--title", "Active B")
        (self.openspec_dir / "changes" / "epic-2-b").mkdir(parents=True)
        self.run_cli("epic", "link", "RE-002", "--change", "epic-2-b")

        # M-002 is now active with active RE-002 -> park without --force fails
        blocked = self.run_cli("milestone", "park", "M-002", "--reason", "reprioritized")
        self.assertNotEqual(blocked.returncode, 0)

        # Forced park cascades both RE-001 and RE-002
        parked = self.run_cli(
            "milestone", "park", "M-002", "--force", "--reason", "reprioritized", "--json"
        )
        self.assertEqual(parked.returncode, 0, parked.stderr)
        parked_data = json.loads(parked.stdout)
        self.assertEqual(parked_data["cascaded_epics"], ["RE-001", "RE-002"])

        # Check parking-lot output
        pl = self.run_cli("parking-lot", "--history", "--json")
        self.assertEqual(pl.returncode, 0, pl.stderr)
        pl_data = json.loads(pl.stdout)
        self.assertEqual([m["id"] for m in pl_data["parked_milestones"]], ["M-002"])
        self.assertEqual([e["id"] for e in pl_data["parked_epics"]], ["RE-001", "RE-002"])
        self.assertTrue(all(e["from_milestone"] == "M-002" for e in pl_data["parked_epics"]))
        self.assertEqual(len(pl_data["parking_log"]), 3)

        # Unpark M-002 directly into active
        unpark_m = self.run_cli(
            "milestone", "unpark", "M-002", "--status", "active", "--reason", "resumed", "--json"
        )
        self.assertEqual(unpark_m.returncode, 0, unpark_m.stderr)
        self.assertEqual(json.loads(unpark_m.stdout)["milestone"]["status"], "active")

        # Validate passes cleanly (child epics remain cleanly parked with from_milestone=M-002)
        val = self.run_cli("validate", "--strict", "--json")
        self.assertEqual(val.returncode, 0, val.stdout + val.stderr)

    def test_strict_validate_catches_cycle_broken_link_and_stale_markdown(self) -> None:
        self.init_default_roadmap()
        self.run_cli("milestone", "add", "--title", "M1")
        self.run_cli("milestone", "add", "--title", "M2", "--depends-on", "M-001")
        self.run_cli("epic", "add", "--milestone", "M-001", "--title", "E1")
        self.run_cli("epic", "add", "--milestone", "M-001", "--title", "E2", "--depends-on", "RE-001")

        # Updating M-001 to depend on M-002 is rejected before writing
        cyc_m = self.run_cli("milestone", "update", "M-001", "--depends-on", "M-002")
        self.assertNotEqual(cyc_m.returncode, 0)
        self.assertIn("cycle", cyc_m.stderr.lower())

        # Updating RE-001 to depend on RE-002 is rejected before writing
        cyc_e = self.run_cli("epic", "update", "RE-001", "--depends-on", "RE-002")
        self.assertNotEqual(cyc_e.returncode, 0)
        self.assertIn("cycle", cyc_e.stderr.lower())

        # Link RE-001 to a non-existent OpenSpec change -> strict validate catches broken link
        self.run_cli("epic", "link", "RE-001", "--change", "epic-missing-change")
        val_broken = self.run_cli("validate", "--strict", "--json")
        self.assertNotEqual(val_broken.returncode, 0)
        broken_errors = json.loads(val_broken.stdout)["errors"]
        self.assertTrue(any("epic-missing-change" in e for e in broken_errors))

        # Create the change dir, then manually drift ROADMAP.md -> strict validate catches staleness
        (self.openspec_dir / "changes" / "epic-missing-change").mkdir(parents=True)
        md_path = self.openspec_dir / "roadmap" / "ROADMAP.md"
        drifted = md_path.read_text(encoding="utf-8") + "\nManual edit\n"
        md_path.write_text(drifted, encoding="utf-8")

        val_stale = self.run_cli("validate", "--strict", "--json")
        self.assertNotEqual(val_stale.returncode, 0)
        stale_errors = json.loads(val_stale.stdout)["errors"]
        self.assertTrue(any("Stale ROADMAP.md" in e for e in stale_errors))
        # Ensure validate did not modify ROADMAP.md
        self.assertEqual(md_path.read_text(encoding="utf-8"), drifted)

        # Hand-injecting an epic cycle in YAML is caught by validate
        yaml_path = self.openspec_dir / "roadmap" / "roadmap.yaml"
        raw = yaml_path.read_text(encoding="utf-8")
        raw = raw.replace("    depends_on: []\n    from_milestone: null", "    depends_on:\n      - RE-002\n    from_milestone: null", 1)
        yaml_path.write_text(raw, encoding="utf-8")
        val_cyc = self.run_cli("validate", "--strict", "--json")
        self.assertNotEqual(val_cyc.returncode, 0)
        cyc_errors = json.loads(val_cyc.stdout)["errors"]
        self.assertTrue(any("Epic dependency cycle" in e for e in cyc_errors))

    def test_edge_cases_done_child_on_park_move_promotion_and_validation_invariants(self) -> None:
        self.init_default_roadmap()
        # Use direct in-process main() calls for fast edge-case coverage
        base = ["--openspec-dir", str(self.openspec_dir)]
        self.assertEqual(roadmap.main([*base, "milestone", "add", "--title", "M1"]), 0)
        self.assertEqual(roadmap.main([*base, "milestone", "add", "--title", "M2", "--depends-on", "M-001"]), 0)
        self.assertEqual(roadmap.main([*base, "epic", "add", "--milestone", "M-001", "--title", "Done Epic"]), 0)
        self.assertEqual(roadmap.main([*base, "epic", "add", "--milestone", "M-001", "--title", "Open Epic"]), 0)
        self.assertEqual(roadmap.main([*base, "epic", "add", "--milestone", "M-001", "--title", "Move Me"]), 0)

        # Complete RE-001, leave RE-002 untouched, link RE-003
        (self.openspec_dir / "changes" / "epic-1-done").mkdir(parents=True)
        (self.openspec_dir / "changes" / "epic-3-move").mkdir(parents=True)
        self.assertEqual(roadmap.main([*base, "epic", "link", "RE-001", "--change", "epic-1-done"]), 0)
        self.assertEqual(roadmap.main([*base, "epic", "complete", "RE-001"]), 0)
        self.assertEqual(roadmap.main([*base, "epic", "link", "RE-003", "--change", "epic-3-move"]), 0)

        # Move active RE-003 into planned M-002 -> auto-promotes M-002 to active
        self.assertEqual(roadmap.main([*base, "epic", "move", "RE-003", "--to", "M-002"]), 0)
        data = roadmap.load_roadmap(self.openspec_dir)
        m2 = roadmap.find_milestone(data, "M-002")
        self.assertEqual(m2["status"], "active")

        # Force-park M-001 -> cascades RE-002 (untouched) but preserves RE-001 (done)
        self.assertEqual(
            roadmap.main([*base, "milestone", "park", "M-001", "--force", "--reason", "deferring M1"]),
            0,
        )
        data = roadmap.load_roadmap(self.openspec_dir)
        self.assertEqual(roadmap.find_epic(data, "RE-001")["status"], "done")
        self.assertEqual(roadmap.find_epic(data, "RE-001")["milestone"], "M-001")
        self.assertEqual(roadmap.find_epic(data, "RE-002")["status"], "parked")
        self.assertEqual(roadmap.find_epic(data, "RE-002")["from_milestone"], "M-001")

        # M-002 depends_on parked M-001 -> warning in normal, error in strict
        normal = roadmap.validate_roadmap_data(data, self.openspec_dir, strict=False)
        self.assertTrue(normal["valid"])
        self.assertTrue(any("M-002 -> M-001" in w for w in normal["warnings"]))
        strict = roadmap.validate_roadmap_data(data, self.openspec_dir, strict=True)
        self.assertFalse(strict["valid"])
        self.assertTrue(any("M-002 -> M-001" in e for e in strict["errors"]))

        # Completing an unlinked or parked epic fails; specifying both or neither fails
        self.assertEqual(roadmap.main([*base, "epic", "complete"]), 1)
        self.assertEqual(roadmap.main([*base, "epic", "complete", "RE-002"]), 1)
        self.assertEqual(roadmap.main([*base, "epic", "complete", "RE-001", "--change", "epic-1-done"]), 1)

        # Removing active change for done RE-001 without archiving fails strict validate
        (self.openspec_dir / "changes" / "epic-1-done").rmdir()
        strict_missing_done = roadmap.validate_roadmap_data(data, self.openspec_dir, strict=True)
        self.assertTrue(any("epic-1-done" in e for e in strict_missing_done["errors"]))

        # Text outputs for parking-lot --history
        self.assertEqual(roadmap.main([*base, "parking-lot", "--history"]), 0)


if __name__ == "__main__":
    unittest.main()
