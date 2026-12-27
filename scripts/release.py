#!/usr/bin/env python3
"""Zero-dependency SemVer release automation CLI for openspec-flow."""

from __future__ import annotations

import argparse
from datetime import date
from functools import cmp_to_key
import json
from pathlib import Path
import re
import subprocess
import sys

_SCRIPT_DIR = Path(__file__).resolve().parent
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import _common  # noqa: E402
import package_codex  # noqa: E402
import sync_plugin  # noqa: E402
import validate_plugin  # noqa: E402

_SEMVER_PARTS_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)"
    r"(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)
_CONVENTIONAL_RE = re.compile(
    r"^(?P<type>[a-zA-Z0-9_-]+)(?:\((?P<scope>[^)]+)\))?(?P<breaking>!)?:\s*(?P<desc>.+)$"
)
_BREAKING_FOOTER_RE = re.compile(r"^BREAKING[ -]CHANGE:\s*", re.MULTILINE)
_CHANGELOG_HEADING_RE = re.compile(r"^##\s+\[([^\]]+)\](?:\s|$)", re.MULTILINE)

_RELATIVE_BUMPS: frozenset[str] = frozenset({"patch", "minor", "major"})
_BOOKKEEPING_CHORE_SCOPES: frozenset[str] = frozenset({"openspec", "release"})
_SECTION_ORDER: tuple[str, ...] = (
    "Breaking Changes",
    "Added",
    "Changed",
    "Fixed",
    "Documentation",
)
_TYPE_TO_SECTION: dict[str, str] = {
    "feat": "Added",
    "fix": "Fixed",
    "refactor": "Changed",
    "perf": "Changed",
    "docs": "Documentation",
}

DEFAULT_CHANGELOG_HEADER = (
    "# Changelog\n\n"
    "All notable changes to this project will be documented in this file.\n\n"
    "The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),\n"
    "and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).\n"
)


def parse_semver(version: str) -> tuple[int, int, int, tuple[str, ...], str | None]:
    """Parse a SemVer 2.0.0 string into (major, minor, patch, prerelease_parts, build)."""
    if not _common.is_valid_semver(version):
        raise ValueError(f"Invalid SemVer 2.0.0 version: {version!r}")
    match = _SEMVER_PARTS_RE.fullmatch(version)
    if match is None:
        raise ValueError(f"Invalid SemVer 2.0.0 version: {version!r}")
    major = int(match.group(1))
    minor = int(match.group(2))
    patch = int(match.group(3))
    prerelease = tuple(match.group(4).split(".")) if match.group(4) else ()
    build = match.group(5)
    return major, minor, patch, prerelease, build


def compare_semver(a: str, b: str) -> int:
    """Compare two SemVer 2.0.0 strings per SemVer 2.0.0 precedence (-1, 0, or 1)."""
    ma, mi_a, pa, pre_a, _ = parse_semver(a)
    mb, mi_b, pb, pre_b, _ = parse_semver(b)

    if (ma, mi_a, pa) != (mb, mi_b, pb):
        return -1 if (ma, mi_a, pa) < (mb, mi_b, pb) else 1

    if not pre_a and not pre_b:
        return 0
    if not pre_a:
        return 1
    if not pre_b:
        return -1

    for part_a, part_b in zip(pre_a, pre_b):
        if part_a == part_b:
            continue
        a_num = part_a.isdigit()
        b_num = part_b.isdigit()
        if a_num and b_num:
            return -1 if int(part_a) < int(part_b) else 1
        if a_num != b_num:
            return -1 if a_num else 1
        return -1 if part_a < part_b else 1

    if len(pre_a) != len(pre_b):
        return -1 if len(pre_a) < len(pre_b) else 1
    return 0


def bump_semver(current: str, target: str) -> str:
    """Compute next SemVer from *current* and a relative bump or explicit SemVer string."""
    major, minor, patch, _, _ = parse_semver(current)
    if target == "patch":
        return f"{major}.{minor}.{patch + 1}"
    if target == "minor":
        return f"{major}.{minor + 1}.0"
    if target == "major":
        return f"{major + 1}.0.0"
    if not _common.is_valid_semver(target):
        raise ValueError(
            f"Invalid target version {target!r}; expected patch, minor, major, or SemVer 2.0.0 (e.g. 0.2.0)."
        )
    return target


def resolve_target_version(current: str, target: str, existing_semver_tags: list[str]) -> str:
    """Validate and resolve the target release version against current version and existing tags."""
    resolved = bump_semver(current, target)
    if target in _RELATIVE_BUMPS:
        return resolved

    cmp = compare_semver(resolved, current)
    if cmp > 0:
        return resolved
    if cmp == 0 and not existing_semver_tags:
        return resolved
    if cmp == 0:
        raise ValueError(
            f"Target version {resolved} equals current version {current} "
            f"and release tags already exist (latest: {existing_semver_tags[-1]})."
        )
    raise ValueError(f"Target version {resolved} must be greater than current version {current}.")


def _run_git(root: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(
        ["git", *args],
        cwd=str(root),
        text=True,
        capture_output=True,
        check=False,
    )
    if check and proc.returncode != 0:
        detail = proc.stderr.strip() or proc.stdout.strip() or f"exit code {proc.returncode}"
        raise RuntimeError(f"git {' '.join(args)} failed: {detail}")
    return proc


def _ensure_git_repo(root: Path) -> None:
    proc = _run_git(root, "rev-parse", "--is-inside-work-tree", check=False)
    if proc.returncode != 0 or proc.stdout.strip() != "true":
        raise RuntimeError(f"Not a git repository: {root}")


def _head_exists(root: Path) -> bool:
    proc = _run_git(root, "rev-parse", "--verify", "HEAD", check=False)
    return proc.returncode == 0


def list_semver_tags(root: Path, *, merged_head: bool = False) -> list[str]:
    """Return sorted `v<semver>` tags in *root* (optionally restricted to ancestors of HEAD)."""
    args = ["tag", "--merged", "HEAD"] if merged_head else ["tag", "-l"]
    if merged_head and not _head_exists(root):
        return []
    proc = _run_git(root, *args)
    tags = [
        line.strip()
        for line in proc.stdout.splitlines()
        if line.strip().startswith("v") and _common.is_valid_semver(line.strip()[1:])
    ]
    tags.sort(key=cmp_to_key(lambda a, b: compare_semver(a[1:], b[1:])))
    return tags


def latest_reachable_semver_tag(root: Path) -> str | None:
    """Return the highest `v<semver>` tag reachable from HEAD, or None if none exist."""
    tags = list_semver_tags(root, merged_head=True)
    return tags[-1] if tags else None


def tag_exists(root: Path, tag_name: str) -> bool:
    """Return True if *tag_name* exists in *root*."""
    proc = _run_git(root, "rev-parse", "-q", "--verify", f"refs/tags/{tag_name}", check=False)
    return proc.returncode == 0


def is_working_tree_clean(root: Path) -> bool:
    """Return True when git status --porcelain produces no output."""
    proc = _run_git(root, "status", "--porcelain")
    return proc.stdout.strip() == ""


def current_branch(root: Path) -> str:
    """Return the active branch name (or 'HEAD' when detached)."""
    proc = _run_git(root, "rev-parse", "--abbrev-ref", "HEAD")
    return proc.stdout.strip()


def run_preflight_checks(
    root: Path,
    target_version: str,
    *,
    allow_non_main: bool,
    dry_run: bool,
) -> list[str]:
    """Enforce git preflight safety guards (or report notes during --dry-run)."""
    _ensure_git_repo(root)
    notes: list[str] = []

    clean = is_working_tree_clean(root)
    if not clean:
        msg = "Working tree has uncommitted changes; commit or stash them before releasing."
        if not dry_run:
            raise RuntimeError(msg)
        notes.append(f"[dry-run note] {msg}")

    branch = current_branch(root)
    if not allow_non_main and branch != "main":
        msg = f"Current branch is {branch!r}, expected 'main' (pass --allow-non-main to override)."
        if not dry_run:
            raise RuntimeError(msg)
        notes.append(f"[dry-run note] {msg}")

    tag_name = f"v{target_version}"
    if tag_exists(root, tag_name):
        msg = f"Git tag {tag_name!r} already exists."
        if not dry_run:
            raise RuntimeError(msg)
        notes.append(f"[dry-run note] {msg}")

    return notes


def collect_commits(root: Path, prev_tag: str | None) -> list[dict[str, str]]:
    """Collect commit metadata since *prev_tag* (or full history when *prev_tag* is None)."""
    if not _head_exists(root):
        return []

    rev_range = f"{prev_tag}..HEAD" if prev_tag else "HEAD"
    proc = _run_git(root, "log", rev_range, "--format=%H%x1f%h%x1f%s%x1f%b%x1e")
    commits: list[dict[str, str]] = []
    for record in proc.stdout.split("\x1e"):
        cleaned = record.lstrip("\r\n")
        if not cleaned:
            continue
        fields = cleaned.split("\x1f", 3)
        if len(fields) < 4:
            continue
        sha, short_sha, subject, body = fields
        commits.append(
            {
                "sha": sha.strip(),
                "short_sha": short_sha.strip(),
                "subject": subject.strip(),
                "body": body.strip(),
            }
        )
    return commits


def parse_conventional_commit(subject: str, body: str = "") -> dict[str, object] | None:
    """Parse a Conventional Commit subject/body into structured fields, or None if unmatched."""
    match = _CONVENTIONAL_RE.fullmatch(subject.strip())
    if match is None:
        return None
    ctype = match.group("type").lower()
    scope = (match.group("scope") or "").strip()
    breaking = bool(match.group("breaking")) or bool(_BREAKING_FOOTER_RE.search(body))
    desc = match.group("desc").strip()
    return {
        "type": ctype,
        "scope": scope,
        "breaking": breaking,
        "description": desc,
    }


def is_bookkeeping_commit(parsed: dict[str, object]) -> bool:
    """Return True for internal OpenSpec/release/test commits excluded from release notes."""
    ctype = str(parsed["type"])
    scope = str(parsed["scope"]).lower()
    if ctype == "test":
        return True
    if ctype == "chore" and scope in _BOOKKEEPING_CHORE_SCOPES:
        return True
    return False


def format_changelog_section(
    version: str,
    commits: list[dict[str, str]],
    *,
    prev_tag: str | None = None,
    release_date: str | None = None,
) -> str:
    """Format a Keep a Changelog section from commits for *version*."""
    day = release_date or date.today().isoformat()
    grouped: dict[str, list[str]] = {name: [] for name in _SECTION_ORDER}

    for commit in commits:
        parsed = parse_conventional_commit(commit["subject"], commit.get("body", ""))
        if parsed is None or is_bookkeeping_commit(parsed):
            continue

        scope = str(parsed["scope"])
        desc = str(parsed["description"])
        short_sha = commit["short_sha"]
        prefix = f"**{scope}:** " if scope else ""
        bullet = f"- {prefix}{desc} ({short_sha})"

        if parsed["breaking"]:
            grouped["Breaking Changes"].append(bullet)
            continue

        section = _TYPE_TO_SECTION.get(str(parsed["type"]))
        if section is not None:
            grouped[section].append(bullet)

    lines: list[str] = [f"## [{version}] - {day}"]
    any_entries = False
    for section_name in _SECTION_ORDER:
        items = grouped[section_name]
        if not items:
            continue
        any_entries = True
        lines.append("")
        lines.append(f"### {section_name}")
        lines.append("")
        lines.extend(items)

    if not any_entries:
        range_label = f"{prev_tag}..v{version}" if prev_tag else f"initial history through v{version}"
        lines.append("")
        lines.append("### Changed")
        lines.append("")
        lines.append(f"- Maintenance and release updates ({range_label})")

    return "\n".join(lines) + "\n"


def upsert_changelog_section(existing_text: str, version: str, section_text: str) -> str:
    """Insert or replace *version*'s section in *existing_text* in Keep a Changelog order."""
    section_clean = section_text.strip()
    if not existing_text.strip():
        return f"{DEFAULT_CHANGELOG_HEADER}\n{section_clean}\n"

    matches = list(_CHANGELOG_HEADING_RE.finditer(existing_text))
    for idx, match in enumerate(matches):
        if match.group(1) == version:
            start = match.start()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(existing_text)
            before = existing_text[:start].rstrip()
            after = existing_text[end:].lstrip("\n")
            if after:
                return f"{before}\n\n{section_clean}\n\n{after.rstrip()}\n"
            return f"{before}\n\n{section_clean}\n"

    if matches:
        first = matches[0]
        if first.group(1).lower() == "unreleased":
            insert_pos = matches[1].start() if len(matches) > 1 else len(existing_text)
        else:
            insert_pos = first.start()
        before = existing_text[:insert_pos].rstrip()
        after = existing_text[insert_pos:].lstrip("\n")
        if after:
            return f"{before}\n\n{section_clean}\n\n{after.rstrip()}\n"
        return f"{before}\n\n{section_clean}\n"

    return f"{existing_text.rstrip()}\n\n{section_clean}\n"


def prepend_changelog(changelog_path: Path, version: str, section_text: str) -> None:
    """Update *changelog_path* with *section_text* for *version*."""
    existing = changelog_path.read_text(encoding="utf-8") if changelog_path.is_file() else ""
    updated = upsert_changelog_section(existing, version, section_text)
    changelog_path.write_text(updated, encoding="utf-8")


def extract_release_notes(changelog_path: Path, version: str) -> str:
    """Extract the body of `## [<version>]` from *changelog_path*."""
    normalized = version[1:] if version.startswith("v") else version
    if not changelog_path.is_file():
        raise FileNotFoundError(f"Missing changelog file: {changelog_path}")

    text = changelog_path.read_text(encoding="utf-8")
    matches = list(_CHANGELOG_HEADING_RE.finditer(text))
    for idx, match in enumerate(matches):
        if match.group(1) == normalized:
            body_start = text.find("\n", match.start())
            if body_start == -1:
                body = ""
            else:
                body_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(text)
                body = text[body_start + 1 : body_end].strip()
            if not body:
                raise LookupError(f"Changelog section for version {normalized} is empty.")
            return body + "\n"

    raise LookupError(f"No changelog section found for version {normalized}.")


def _run_unittest_suite(root: Path, suite_rel: str) -> None:
    suite_dir = root / suite_rel
    if not suite_dir.is_dir():
        return
    proc = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", suite_rel, "-p", "test_*.py"],
        cwd=str(root),
        text=True,
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        detail = "\n".join(part for part in (proc.stdout.strip(), proc.stderr.strip()) if part)
        raise RuntimeError(f"Unit test suite {suite_rel!r} failed:\n{detail}")


def _run_verification_gates(root: Path, *, skip_tests: bool) -> None:
    val_result = validate_plugin.validate_plugin(root, strict=True)
    if not val_result["ok"]:
        errors = val_result["errors"]
        lines = [f"ERROR [{e['code']}] {e['path']}: {e['message']}" for e in errors]  # type: ignore[index]
        raise RuntimeError("Strict plugin validation failed:\n" + "\n".join(lines))

    pkg_result = package_codex.package_codex(root, check_only=True)
    if not pkg_result.get("ok"):
        raise RuntimeError("Codex package check failed.")

    if not skip_tests:
        _run_unittest_suite(root, "skills/plan-roadmap/scripts")
        _run_unittest_suite(root, "skills/apply-flow/scripts")
        _run_unittest_suite(root, "tests")


def execute_release(
    root: Path,
    target: str,
    *,
    dry_run: bool = False,
    no_commit: bool = False,
    no_tag: bool = False,
    no_changelog: bool = False,
    allow_non_main: bool = False,
    skip_tests: bool = False,
) -> dict[str, object]:
    """Run the end-to-end release workflow against *root*."""
    root_resolved = Path(root).resolve()
    manifest_path = root_resolved / "agent-plugin.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing canonical manifest: {manifest_path}")

    manifest = _common.load_json(manifest_path)
    current_version = manifest.get("version")
    if not isinstance(current_version, str) or not _common.is_valid_semver(current_version):
        raise ValueError(f"Invalid current version in agent-plugin.json: {current_version!r}")

    _ensure_git_repo(root_resolved)
    all_semver_tags = list_semver_tags(root_resolved)
    target_version = resolve_target_version(current_version, target, all_semver_tags)
    preflight_notes = run_preflight_checks(
        root_resolved,
        target_version,
        allow_non_main=allow_non_main,
        dry_run=dry_run,
    )

    effective_no_tag = no_tag or no_commit
    prev_tag = latest_reachable_semver_tag(root_resolved)
    commits = collect_commits(root_resolved, prev_tag)
    section_text = "" if no_changelog else format_changelog_section(target_version, commits, prev_tag=prev_tag)

    branch = current_branch(root_resolved)
    tag_name = f"v{target_version}"

    if dry_run:
        return {
            "dry_run": True,
            "current_version": current_version,
            "target_version": target_version,
            "tag": None if effective_no_tag else tag_name,
            "prev_tag": prev_tag,
            "branch": branch,
            "changelog_preview": section_text,
            "preflight_notes": preflight_notes,
            "committed": False,
            "tagged": False,
            "push_command": f"git push origin {branch} --follow-tags",
        }

    manifest["version"] = target_version
    _common.write_json(manifest_path, manifest)
    sync_result = sync_plugin.sync_plugin(root_resolved)

    try:
        _run_verification_gates(root_resolved, skip_tests=skip_tests)
    except Exception as exc:
        raise RuntimeError(
            f"{exc}\nRelease aborted before committing or tagging. "
            "Inspect changes or run 'git checkout -- .' to reset tracked files."
        ) from exc

    changelog_updated = False
    if not no_changelog:
        prepend_changelog(root_resolved / "CHANGELOG.md", target_version, section_text)
        changelog_updated = True

    committed = False
    if not no_commit:
        stage_paths = ["agent-plugin.json", *sync_result["written"]]
        if changelog_updated:
            stage_paths.append("CHANGELOG.md")
        unique_paths = list(dict.fromkeys(stage_paths))
        _run_git(root_resolved, "add", "--", *unique_paths)
        diff_proc = _run_git(root_resolved, "diff", "--cached", "--quiet", check=False)
        if diff_proc.returncode != 0:
            _run_git(root_resolved, "commit", "-m", f"chore(release): {tag_name}")
            committed = True

    tagged = False
    if not effective_no_tag:
        _run_git(root_resolved, "tag", "-a", tag_name, "-m", f"Release {tag_name}")
        tagged = True

    return {
        "dry_run": False,
        "current_version": current_version,
        "target_version": target_version,
        "tag": tag_name if tagged else None,
        "prev_tag": prev_tag,
        "branch": branch,
        "changelog_preview": section_text,
        "preflight_notes": preflight_notes,
        "committed": committed,
        "tagged": tagged,
        "push_command": f"git push origin {branch} --follow-tags",
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Bump version, sync manifests, verify plugin gates, update CHANGELOG.md, and create local release tag."
    )
    parser.add_argument(
        "target",
        nargs="?",
        help="Target version bump ('patch', 'minor', 'major') or explicit SemVer 2.0.0 string.",
    )
    parser.add_argument("--root", default=".", help="Path to plugin root directory (default: .)")
    parser.add_argument("--dry-run", action="store_true", help="Preview version, changelog, and git actions without modifying files.")
    parser.add_argument("--no-commit", action="store_true", help="Update files without creating a git commit (also skips tagging).")
    parser.add_argument("--no-tag", action="store_true", help="Commit changes without creating an annotated git tag.")
    parser.add_argument("--no-changelog", action="store_true", help="Skip updating CHANGELOG.md.")
    parser.add_argument("--allow-non-main", action="store_true", help="Allow releasing from a branch other than 'main'.")
    parser.add_argument("--skip-tests", action="store_true", help="Skip unittest suites during verification (debug only).")
    parser.add_argument(
        "--extract-notes",
        metavar="VERSION",
        default=None,
        help="Print the CHANGELOG.md section for VERSION and exit.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()

    if args.extract_notes is not None:
        try:
            notes = extract_release_notes(root / "CHANGELOG.md", args.extract_notes)
        except (FileNotFoundError, LookupError, OSError) as exc:
            sys.stderr.write(f"release error: {exc}\n")
            return 1
        sys.stdout.write(notes)
        return 0

    if not args.target:
        parser.error("target is required unless --extract-notes is specified")

    try:
        result = execute_release(
            root,
            args.target,
            dry_run=args.dry_run,
            no_commit=args.no_commit,
            no_tag=args.no_tag,
            no_changelog=args.no_changelog,
            allow_non_main=args.allow_non_main,
            skip_tests=args.skip_tests,
        )
    except (ValueError, FileNotFoundError, LookupError, RuntimeError, json.JSONDecodeError, OSError) as exc:
        sys.stderr.write(f"release error: {exc}\n")
        return 1

    if result["dry_run"]:
        print(f"[dry-run] Version: {result['current_version']} -> {result['target_version']}")
        print(f"[dry-run] Branch: {result['branch']}")
        print(f"[dry-run] Previous tag: {result['prev_tag'] or 'none'}")
        print(f"[dry-run] Planned tag: {result['tag'] or '(skipped)'}")
        for note in result["preflight_notes"]:  # type: ignore[attr-defined]
            print(note)
        if result["changelog_preview"]:
            print("\n--- CHANGELOG.md preview ---")
            print(str(result["changelog_preview"]).rstrip())
            print("--- end preview ---\n")
        print(f"[dry-run] Planned push command after release: {result['push_command']}")
        return 0

    print(f"Release prepared: {result['current_version']} -> {result['target_version']}")
    if result["committed"]:
        print(f"Created commit: chore(release): v{result['target_version']}")
    if result["tagged"]:
        print(f"Created annotated tag: {result['tag']}")
    print(f"Next step: {result['push_command']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
