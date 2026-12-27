#!/usr/bin/env python3
"""Unit and CLI subprocess tests for skills/apply-flow/scripts/flow_config.py."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT_DIR = Path(__file__).resolve().parent
SCRIPT_PATH = SCRIPT_DIR / "flow_config.py"
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import flow_config  # noqa: E402


class FlowConfigUnitTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.openspec_dir = self.root / "openspec"
        self.openspec_dir.mkdir(parents=True)
        (self.root / "nested" / "deep").mkdir(parents=True)
        self._saved_env = {
            "OPENSPEC_FLOW_CONFIG_GLOBAL": os.environ.get("OPENSPEC_FLOW_CONFIG_GLOBAL"),
            "XDG_CONFIG_HOME": os.environ.get("XDG_CONFIG_HOME"),
        }
        self.global_path = (self.root / "global" / "flow-config.yaml").resolve()
        os.environ["OPENSPEC_FLOW_CONFIG_GLOBAL"] = str(self.global_path)
        os.environ["XDG_CONFIG_HOME"] = str(self.root / "xdg")

    def tearDown(self) -> None:
        for key, prev in self._saved_env.items():
            if prev is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = prev
        self._tmp.cleanup()

    def test_default_schema_and_yaml_round_trip(self) -> None:
        default = flow_config.DEFAULT_CONFIG
        self.assertEqual(default["version"], 1)
        self.assertEqual(
            default["docs"],
            {
                "capture": "ask",
                "manual_dir": "docs/manual",
                "template_path": "openspec/docs-template.md",
                "index_file": "INDEX.md",
                "exclude_internal": True,
                "writer_band": "routine",
            },
        )
        rendered = flow_config.render_default_yaml()
        parsed, line_map, parse_errors = flow_config.parse_config_yaml(rendered, source="default.yaml")
        self.assertEqual(parse_errors, [])
        self.assertEqual(parsed, default)
        self.assertEqual(
            flow_config.validate_config_layer(
                parsed, source="default.yaml", line_map=line_map, require_complete=True
            ),
            [],
        )

    def test_parser_rejects_syntax_errors_with_file_and_line(self) -> None:
        cases = [
            ("tab indent", "version: 1\ndocs:\n\tcapture: ask\n", "bad.yaml:3:", "Tab"),
            ("odd indent", "version: 1\ndocs:\n   capture: ask\n", "bad.yaml:3:", "multiple of 2"),
            ("indent jump", "version: 1\ndocs:\n    capture: ask\n", "bad.yaml:3:", "jump"),
            ("anchor", "version: 1\ndocs:\n  capture: &ref ask\n", "bad.yaml:3:", "anchors"),
            ("alias", "version: 1\ndocs:\n  capture: *ref\n", "bad.yaml:3:", "anchors"),
            ("merge key", "version: 1\ndocs:\n  <<: *base\n", "bad.yaml:3:", "merge"),
            ("duplicate key", "version: 1\ndocs:\n  capture: ask\n  capture: off\n", "bad.yaml:4:", "Duplicate key"),
            ("missing colon", "version: 1\nnot_a_mapping\n", "bad.yaml:2:", "Expected 'key: value'"),
            ("missing space after colon", "version: 1\ncapture:ask\n", "bad.yaml:2:", "whitespace after ':'"),
            ("unclosed quote", 'version: 1\ndocs:\n  manual_dir: "docs/manual\n', "bad.yaml:3:", "Unclosed quote"),
            ("inline dict", "version: 1\ndocs: {capture: ask}\n", "bad.yaml:2:", "Inline mappings"),
            ("document marker", "---\nversion: 1\n", "bad.yaml:1:", "document markers"),
        ]
        for label, content, expected_prefix, expected_substr in cases:
            with self.subTest(label=label):
                _, _, errors = flow_config.parse_config_yaml(content, source="bad.yaml")
                self.assertTrue(errors, f"Expected parse errors for {label}")
                self.assertTrue(
                    any(e.startswith(expected_prefix) and expected_substr in e for e in errors),
                    f"Expected '{expected_prefix}' + '{expected_substr}' in {errors}",
                )

    def test_schema_validation_rejects_invalid_values_bands_and_paths(self) -> None:
        bad_yaml = (
            "version: true\n"
            "unknown_top: 1\n"
            "docs:\n"
            "  capture: invalid\n"
            "  writer_band: verifier\n"
            '  exclude_internal: "yes"\n'
            "  manual_dir: ../outside\n"
            "  template_path: /etc/passwd\n"
            "  index_file: nested/INDEX.md\n"
            "  unknown_doc_key: foo\n"
        )
        data, line_map, parse_errors = flow_config.parse_config_yaml(bad_yaml, source="bad.yaml")
        self.assertEqual(parse_errors, [])
        errors = flow_config.validate_config_layer(data, source="bad.yaml", line_map=line_map)
        expected = [
            ("bad.yaml:1:", "Invalid 'version'"),
            ("bad.yaml:2:", "Unknown top-level key 'unknown_top'"),
            ("bad.yaml:4:", "Invalid 'docs.capture'"),
            ("bad.yaml:5:", "Invalid 'docs.writer_band'"),
            ("bad.yaml:5:", "verifier/ceiling are disallowed"),
            ("bad.yaml:6:", "must be a boolean"),
            ("bad.yaml:7:", "path traversal"),
            ("bad.yaml:8:", "absolute paths are disallowed"),
            ("bad.yaml:9:", "single filename without directory separators"),
            ("bad.yaml:10:", "Unknown key 'docs.unknown_doc_key'"),
        ]
        for prefix, substr in expected:
            self.assertTrue(
                any(err.startswith(prefix) and substr in err for err in errors),
                f"Missing diagnostic ({prefix}, {substr}) in {errors}",
            )

        # Ceiling band is also disallowed
        ceiling_errs = flow_config.validate_config_layer(
            {"version": 1, "docs": {"writer_band": "ceiling"}}, source="c.yaml"
        )
        self.assertTrue(any("verifier/ceiling are disallowed" in e for e in ceiling_errs))

        # Backslashes, empty strings, and trailing slashes are rejected
        for bad_path in ("", "  ", "docs\\manual", "docs//manual", "docs/manual/", "./docs", "C:/docs"):
            errs = flow_config.validate_safe_relative_path(
                bad_path, field_name="docs.manual_dir", allow_subdirs=True
            )
            self.assertTrue(errs, f"Expected path error for {bad_path!r}")

    def test_global_path_resolution_and_layered_merge_provenance(self) -> None:
        # 1. Explicit path wins over env vars
        explicit = self.root / "explicit" / "flow-config.yaml"
        self.assertEqual(flow_config.resolve_global_config_path(explicit), explicit.resolve())

        # 2. OPENSPEC_FLOW_CONFIG_GLOBAL wins over XDG_CONFIG_HOME
        self.assertEqual(flow_config.resolve_global_config_path(), self.global_path)

        # 3. XDG_CONFIG_HOME used when OPENSPEC_FLOW_CONFIG_GLOBAL is unset
        os.environ.pop("OPENSPEC_FLOW_CONFIG_GLOBAL", None)
        self.assertEqual(
            flow_config.resolve_global_config_path(),
            (self.root / "xdg" / "openspec-flow" / "flow-config.yaml").resolve(),
        )
        os.environ["OPENSPEC_FLOW_CONFIG_GLOBAL"] = str(self.global_path)

        # 4. Layered merge: default < global < sparse project
        self.global_path.parent.mkdir(parents=True, exist_ok=True)
        self.global_path.write_text(
            "version: 1\ndocs:\n  capture: implicit\n  writer_band: complex\n",
            encoding="utf-8",
        )
        project_path = self.openspec_dir / "flow-config.yaml"
        project_path.write_text(
            "version: 1\ndocs:\n  manual_dir: docs/guide\n",
            encoding="utf-8",
        )

        discovered = flow_config.discover_openspec_dir(cwd=self.root / "nested" / "deep")
        self.assertEqual(discovered, self.openspec_dir.resolve())

        effective = flow_config.load_effective_config(discovered)
        self.assertEqual(effective.errors, [])
        self.assertTrue(effective.configured)
        self.assertEqual(effective.active_sources, [self.global_path, project_path.resolve()])
        self.assertEqual(effective.config["docs"]["capture"], "implicit")
        self.assertEqual(effective.config["docs"]["writer_band"], "complex")
        self.assertEqual(effective.config["docs"]["manual_dir"], "docs/guide")
        self.assertEqual(effective.config["docs"]["index_file"], "INDEX.md")
        self.assertEqual(
            effective.provenance,
            {
                "docs.capture": "global",
                "docs.manual_dir": "project",
                "docs.template_path": "default",
                "docs.index_file": "default",
                "docs.exclude_internal": "default",
                "docs.writer_band": "global",
            },
        )


class FlowConfigCliTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.openspec_dir = self.root / "openspec"
        self.openspec_dir.mkdir(parents=True)
        (self.root / "nested" / "sub").mkdir(parents=True)
        self.global_config = self.root / "isolated_global" / "flow-config.yaml"
        self.xdg_home = self.root / "isolated_xdg"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _build_env(self, use_xdg_only: bool = False) -> dict[str, str]:
        env = os.environ.copy()
        env["XDG_CONFIG_HOME"] = str(self.xdg_home)
        if use_xdg_only:
            env.pop("OPENSPEC_FLOW_CONFIG_GLOBAL", None)
        else:
            env["OPENSPEC_FLOW_CONFIG_GLOBAL"] = str(self.global_config)
        return env

    def run_cli(
        self,
        *args: str,
        cwd: Path | None = None,
        expect_ok: bool = True,
        use_xdg_only: bool = False,
    ) -> subprocess.CompletedProcess[str]:
        proc = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), *args],
            cwd=str(cwd or self.root),
            env=self._build_env(use_xdg_only=use_xdg_only),
            text=True,
            capture_output=True,
            check=False,
        )
        if expect_ok and proc.returncode != 0:
            self.fail(
                f"CLI failed unexpectedly (rc={proc.returncode}): {' '.join(args)}\n"
                f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
            )
        if not expect_ok and proc.returncode == 0:
            self.fail(f"CLI succeeded unexpectedly: {' '.join(args)}\nSTDOUT:\n{proc.stdout}")
        return proc

    def test_show_layers_and_resolve_override_capture_non_mutation(self) -> None:
        # Global sets docs.capture: implicit; sparse project overrides only docs.manual_dir: docs/guide
        self.run_cli("set", "--global", "docs.capture", "implicit")
        self.run_cli("set", "--project", "docs.manual_dir", "docs/guide")

        show_proc = self.run_cli("show", "--layers", "--json")
        show_data = json.loads(show_proc.stdout)
        self.assertTrue(show_data["configured"])
        self.assertEqual(show_data["docs"]["capture"], "implicit")
        self.assertEqual(show_data["docs"]["manual_dir"], "docs/guide")
        self.assertEqual(show_data["provenance"]["docs.manual_dir"], "project")
        self.assertEqual(show_data["provenance"]["docs.capture"], "global")
        self.assertEqual(show_data["provenance"]["docs.template_path"], "default")
        self.assertEqual(show_data["provenance"]["docs.index_file"], "default")
        self.assertEqual(show_data["provenance"]["docs.exclude_internal"], "default")
        self.assertEqual(show_data["provenance"]["docs.writer_band"], "default")

        # Snapshot YAML bytes before resolve --override-capture
        global_before = self.global_config.read_text(encoding="utf-8")
        project_file = self.openspec_dir / "flow-config.yaml"
        project_before = project_file.read_text(encoding="utf-8")

        resolve_proc = self.run_cli("resolve", "--override-capture", "off", "--json")
        res_data = json.loads(resolve_proc.stdout)
        self.assertEqual(res_data["capture"], "off")
        self.assertEqual(res_data["capture_source"], "session")
        self.assertEqual(res_data["manual_dir"], "docs/guide")
        self.assertEqual(res_data["writer_band"], "routine")
        self.assertEqual(res_data["provenance"]["docs.capture"], "session")

        # Verify disk files are completely untouched
        self.assertEqual(self.global_config.read_text(encoding="utf-8"), global_before)
        self.assertEqual(project_file.read_text(encoding="utf-8"), project_before)

        # Invalid --override-capture fails cleanly
        bad_override = self.run_cli("resolve", "--override-capture", "always", expect_ok=False)
        self.assertIn("Invalid --override-capture", bad_override.stderr)

    def test_init_force_and_dry_run(self) -> None:
        # Dry-run creates nothing
        dry_proc = self.run_cli("init", "--global", "--dry-run", "--json")
        dry_data = json.loads(dry_proc.stdout)
        self.assertTrue(dry_data["dry_run"])
        self.assertTrue(dry_data["valid"])
        self.assertFalse(self.global_config.exists())

        # Real global init
        init_proc = self.run_cli("init", "--global", "--json")
        init_data = json.loads(init_proc.stdout)
        self.assertTrue(init_data["created"])
        self.assertTrue(self.global_config.is_file())

        # Overwrite guard refuses without --force
        self.global_config.write_text("# custom\nversion: 1\ndocs:\n  capture: off\n", encoding="utf-8")
        self.run_cli("init", "--global", expect_ok=False)
        self.assertIn("# custom", self.global_config.read_text(encoding="utf-8"))

        # --force overwrites cleanly
        self.run_cli("init", "--global", "--force")
        self.assertNotIn("# custom", self.global_config.read_text(encoding="utf-8"))

        # Project init from nested subdir
        proj_proc = self.run_cli("init", "--project", "--json", cwd=self.root / "nested" / "sub")
        proj_data = json.loads(proj_proc.stdout)
        self.assertEqual(Path(proj_data["path"]), (self.openspec_dir / "flow-config.yaml").resolve())
        self.assertTrue((self.openspec_dir / "flow-config.yaml").is_file())

    def test_set_validation_rejects_bad_inputs_before_writing(self) -> None:
        project_file = self.openspec_dir / "flow-config.yaml"
        self.assertFalse(project_file.exists())

        bad_calls = [
            ("docs.capture", "invalid"),
            ("docs.writer_band", "verifier"),
            ("docs.writer_band", "ceiling"),
            ("docs.manual_dir", "../outside"),
            ("docs.template_path", "/abs/template.md"),
            ("docs.index_file", "sub/INDEX.md"),
            ("docs.exclude_internal", "maybe"),
            ("docs.unknown_key", "foo"),
            ("capture", "ask"),
        ]
        for key, val in bad_calls:
            with self.subTest(key=key, val=val):
                proc = self.run_cli("set", "--project", key, val, expect_ok=False)
                self.assertTrue(proc.stderr.strip(), f"Expected diagnostic for {key}={val}")
                self.assertFalse(project_file.exists(), f"Should not write on invalid {key}={val}")

        # Dry-run valid set does not write
        dry = self.run_cli("set", "--project", "docs.exclude_internal", "false", "--dry-run", "--json")
        dry_data = json.loads(dry.stdout)
        self.assertTrue(dry_data["dry_run"])
        self.assertFalse(dry_data["value"])
        self.assertFalse(project_file.exists())

        # Valid set writes sparse file
        self.run_cli("set", "--project", "docs.exclude_internal", "false")
        self.assertTrue(project_file.is_file())
        content_before = project_file.read_text(encoding="utf-8")
        self.assertIn("exclude_internal: false", content_before)
        self.assertNotIn("writer_band:", content_before)

        # Subsequent invalid set leaves existing file untouched
        self.run_cli("set", "--project", "docs.manual_dir", "../escape", expect_ok=False)
        self.assertEqual(project_file.read_text(encoding="utf-8"), content_before)

    def test_unset_and_reset_sparse_cleanup(self) -> None:
        project_file = self.openspec_dir / "flow-config.yaml"
        self.run_cli("set", "--project", "docs.manual_dir", "docs/guide")
        self.run_cli("set", "--project", "docs.writer_band", "complex")

        # Unset one of two keys -> file updated, still exists
        u1 = json.loads(self.run_cli("unset", "--project", "docs.writer_band", "--json").stdout)
        self.assertTrue(u1["changed"])
        self.assertFalse(u1["deleted"])
        self.assertEqual(u1["action"], "updated")
        self.assertTrue(project_file.is_file())

        # Dry-run unset of final key -> reports deleted but keeps file on disk
        u_dry = json.loads(
            self.run_cli("unset", "--project", "docs.manual_dir", "--dry-run", "--json").stdout
        )
        self.assertTrue(u_dry["deleted"])
        self.assertTrue(u_dry["dry_run"])
        self.assertTrue(project_file.is_file())

        # Real unset of final key -> deletes empty sparse openspec/flow-config.yaml cleanly
        u2 = json.loads(self.run_cli("unset", "--project", "docs.manual_dir", "--json").stdout)
        self.assertTrue(u2["changed"])
        self.assertTrue(u2["deleted"])
        self.assertEqual(u2["action"], "deleted")
        self.assertFalse(project_file.exists())

        # Unset on missing file -> noop exit 0
        u3 = json.loads(self.run_cli("unset", "--project", "docs.manual_dir", "--json").stdout)
        self.assertFalse(u3["changed"])
        self.assertEqual(u3["action"], "noop")

        # Reset --project deletes file; reset --global resets to defaults; reset --global --delete removes it
        self.run_cli("set", "--project", "docs.capture", "off")
        self.assertTrue(project_file.is_file())
        r_proj = json.loads(self.run_cli("reset", "--project", "--json").stdout)
        self.assertTrue(r_proj["deleted"])
        self.assertFalse(project_file.exists())

        self.run_cli("set", "--global", "docs.capture", "implicit")
        r_glob = json.loads(self.run_cli("reset", "--global", "--json").stdout)
        self.assertEqual(r_glob["action"], "reset")
        self.assertEqual(
            json.loads(self.run_cli("resolve", "--json").stdout)["capture"],
            "ask",
        )

        r_del = json.loads(self.run_cli("reset", "--global", "--delete", "--json").stdout)
        self.assertTrue(r_del["deleted"])
        self.assertFalse(self.global_config.exists())

    def test_validate_path_and_all_strict(self) -> None:
        # Unconfigured repo validates cleanly
        v0 = json.loads(self.run_cli("validate", "--all", "--strict", "--json").stdout)
        self.assertTrue(v0["ok"])
        self.assertFalse(v0["configured"])
        self.assertEqual(v0["checked_paths"], [])

        # Broken explicit --path reports file:line
        bad_file = self.root / "broken.yaml"
        bad_file.write_text("version: 1\ndocs:\n  writer_band: verifier\n", encoding="utf-8")
        v_bad = self.run_cli("validate", "--path", str(bad_file), "--strict", "--json", expect_ok=False)
        bad_data = json.loads(v_bad.stdout)
        self.assertFalse(bad_data["ok"])
        self.assertTrue(any(":3:" in e and "verifier" in e for e in bad_data["errors"]))

        # Global --openspec-dir and --global-path flags work before subcommand
        custom_global = self.root / "custom_global.yaml"
        custom_global.write_text("version: 1\ndocs:\n  capture: implicit\n", encoding="utf-8")
        v_ok = json.loads(
            self.run_cli(
                "--openspec-dir",
                str(self.openspec_dir),
                "--global-path",
                str(custom_global),
                "--json",
                "validate",
                "--all",
                "--strict",
            ).stdout
        )
        self.assertTrue(v_ok["ok"])
        self.assertTrue(v_ok["configured"])
        self.assertEqual(len(v_ok["checked_paths"]), 1)

    def test_detect_docs_greenfield_ignores_benchmarks_and_readme(self) -> None:
        # Repo has README.md and docs/benchmarks/token-baseline.json + docs/benchmarks/notes.md ONLY
        (self.root / "README.md").write_text("# My Repo\n", encoding="utf-8")
        bench_dir = self.root / "docs" / "benchmarks"
        bench_dir.mkdir(parents=True)
        (bench_dir / "token-baseline.json").write_text("{}", encoding="utf-8")
        (bench_dir / "BENCHMARKS.md").write_text("# Benchmarks\n## Results\n", encoding="utf-8")

        proc = self.run_cli("detect-docs", "--json")
        data = json.loads(proc.stdout)
        self.assertEqual(data["mode"], "greenfield")
        self.assertTrue(data["has_readme"])
        self.assertEqual(data["discovered_files"], [])
        self.assertEqual(
            data["recommended"],
            {
                "manual_dir": "docs/manual",
                "index_file": "INDEX.md",
                "template_path": "openspec/docs-template.md",
            },
        )
        self.assertEqual(
            data["headings"],
            ["Overview", "Usage", "Configuration", "Examples", "Troubleshooting", "See Also"],
        )
        for heading in data["headings"]:
            self.assertIn(f"## {heading}", data["template_preview"])
        self.assertFalse(data["template_written"])
        self.assertFalse((self.openspec_dir / "docs-template.md").exists())

        # Explicit --write-template writes starter template cleanly
        write_proc = self.run_cli(
            "detect-docs", "--write-template", "openspec/docs-template.md", "--json"
        )
        write_data = json.loads(write_proc.stdout)
        self.assertTrue(write_data["template_written"])
        written_file = self.openspec_dir / "docs-template.md"
        self.assertTrue(written_file.is_file())
        self.assertEqual(written_file.read_text(encoding="utf-8"), write_data["template_preview"])

        # Traversal in --write-template fails before writing
        self.run_cli("detect-docs", "--write-template", "../escape.md", expect_ok=False)

    def test_detect_docs_brownfield_infers_manual_dir_index_and_headings(self) -> None:
        # Benchmarks must be ignored while docs/guide/getting-started.md triggers brownfield
        bench_dir = self.root / "docs" / "benchmarks"
        bench_dir.mkdir(parents=True)
        (bench_dir / "token-baseline.json").write_text("{}", encoding="utf-8")

        guide_dir = self.root / "docs" / "guide"
        guide_dir.mkdir(parents=True)
        (guide_dir / "README.md").write_text("# Guide Index\n", encoding="utf-8")
        (guide_dir / "getting-started.md").write_text(
            "# Getting Started\n\n## Prerequisites\n\n## Quickstart\n\n## FAQ\n",
            encoding="utf-8",
        )

        proc = self.run_cli("detect-docs", "--json")
        data = json.loads(proc.stdout)
        self.assertEqual(data["mode"], "brownfield")
        self.assertEqual(data["recommended"]["manual_dir"], "docs/guide")
        self.assertEqual(data["recommended"]["index_file"], "README.md")
        self.assertEqual(data["headings"], ["Prerequisites", "Quickstart", "FAQ"])
        self.assertIn("docs/guide/getting-started.md", data["discovered_files"])
        self.assertFalse(any("benchmarks" in f for f in data["discovered_files"]))
        self.assertFalse(data["template_written"])

    def test_detect_docs_brownfield_static_site_marker(self) -> None:
        (self.root / "mkdocs.yml").write_text("site_name: Demo\n", encoding="utf-8")
        (self.root / "docs").mkdir(exist_ok=True)
        proc = self.run_cli("detect-docs", "--json")
        data = json.loads(proc.stdout)
        self.assertEqual(data["mode"], "brownfield")
        self.assertIn("mkdocs.yml", data["static_site_markers"])
        self.assertEqual(data["recommended"]["manual_dir"], "docs")


if __name__ == "__main__":
    unittest.main()
