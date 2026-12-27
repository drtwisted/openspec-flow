#!/usr/bin/env python3
"""Portable, zero-dependency OpenSpec decision tracking CLI."""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any

VALID_MODES = ("attended", "unattended")
VALID_ACTORS = ("human", "agent", "joint")
VALID_STAGES = (
    "explore",
    "planning",
    "dispatch",
    "implementation",
    "verification",
    "archive",
    "commit",
    "general",
)
VALID_STATUSES = ("active", "superseded", "reverted")

REQUIRED_FRONTMATTER_KEYS = (
    "id",
    "title",
    "mode",
    "actor",
    "stage",
    "status",
    "scope",
    "created_at",
)
OPTIONAL_FRONTMATTER_KEYS = ("supersedes", "tags")
ALLOWED_FRONTMATTER_KEYS = set(REQUIRED_FRONTMATTER_KEYS) | set(OPTIONAL_FRONTMATTER_KEYS)

REQUIRED_SECTIONS = ("Choice", "Why")
OPTIONAL_SECTIONS = ("Alternatives", "Impact")
ALLOWED_SECTIONS = set(REQUIRED_SECTIONS) | set(OPTIONAL_SECTIONS)

DECISION_ID_RE = re.compile(r"^D-(\d{3,})$")
DECISION_FILENAME_RE = re.compile(r"^(D-\d{3,})-([a-z0-9-]+)\.md$")
SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
ARCHIVE_DIR_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-(.+)$")
SECTION_HEADING_RE = re.compile(r"^##\s+(.+?)\s*$")
ISO_UTC_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)$"
)
AUTO_COMPACT_THRESHOLD = 10


class DecisionError(Exception):
    """Domain or CLI usage error with a user-facing message."""


@dataclass(frozen=True)
class ScopeInfo:
    kind: str  # "change" | "session" | "general"
    name: str | None
    label: str  # "change:<name>" | "session:<id>" | "general"
    directory: Path
    is_archived_target: bool = False


@dataclass
class DecisionRecord:
    id: str
    title: str
    mode: str
    actor: str
    stage: str
    status: str
    scope: str
    created_at: str
    choice: str
    why: str
    alternatives: str | None = None
    impact: str | None = None
    supersedes: str | None = None
    tags: list[str] = field(default_factory=list)
    path: Path | None = None

    def to_dict(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "id": self.id,
            "title": self.title,
            "mode": self.mode,
            "actor": self.actor,
            "stage": self.stage,
            "status": self.status,
            "scope": self.scope,
            "created_at": self.created_at,
            "supersedes": self.supersedes,
            "tags": list(self.tags),
            "choice": self.choice,
            "why": self.why,
            "alternatives": self.alternatives,
            "impact": self.impact,
        }
        if self.path is not None:
            data["file"] = str(self.path)
        return data


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def is_valid_iso_utc(value: str) -> bool:
    if not ISO_UTC_RE.match(value):
        return False
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return False
    return parsed.tzinfo is not None


def decision_id_number(decision_id: str) -> int:
    match = DECISION_ID_RE.match(decision_id)
    if not match:
        raise DecisionError(f"Invalid decision ID '{decision_id}'; expected format D-NNN.")
    return int(match.group(1))


def normalize_decision_id(raw_id: str) -> str:
    cleaned = raw_id.strip().upper()
    if not DECISION_ID_RE.match(cleaned):
        raise DecisionError(
            f"Invalid decision ID '{raw_id}'; expected format like D-001."
        )
    return cleaned


def slugify(text: str, max_len: int = 60) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if len(slug) > max_len:
        slug = slug[:max_len].rstrip("-")
    return slug or "decision"


def parse_tags(raw_tags: list[str] | str | None) -> list[str]:
    if raw_tags is None:
        return []
    items: list[str] = []
    if isinstance(raw_tags, str):
        raw_list = [raw_tags]
    else:
        raw_list = list(raw_tags)
    seen: set[str] = set()
    for chunk in raw_list:
        for part in chunk.split(","):
            tag = part.strip()
            if not tag:
                continue
            if "\n" in tag or "\r" in tag:
                raise DecisionError("Tags must be single-line values.")
            if tag not in seen:
                seen.add(tag)
                items.append(tag)
    return items


def validate_safe_name(value: str, label: str) -> str:
    cleaned = value.strip()
    if (
        not cleaned
        or ".." in cleaned
        or "/" in cleaned
        or "\\" in cleaned
        or not SAFE_NAME_RE.match(cleaned)
    ):
        raise DecisionError(
            f"Invalid {label} '{value}': must match {SAFE_NAME_RE.pattern} without path separators."
        )
    return cleaned


def validate_single_line(value: str, field_name: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise DecisionError(f"Field '{field_name}' must not be empty.")
    if "\n" in cleaned or "\r" in cleaned:
        raise DecisionError(f"Frontmatter field '{field_name}' must be a single line.")
    return cleaned


def validate_record_fields(record: DecisionRecord) -> list[str]:
    errors: list[str] = []
    if not DECISION_ID_RE.match(record.id):
        errors.append(f"Invalid id '{record.id}'; expected D-NNN.")
    if not record.title.strip() or "\n" in record.title or "\r" in record.title:
        errors.append("Field 'title' must be a non-empty single-line string.")
    if record.mode not in VALID_MODES:
        errors.append(f"Invalid mode '{record.mode}'; expected one of {', '.join(VALID_MODES)}.")
    if record.actor not in VALID_ACTORS:
        errors.append(f"Invalid actor '{record.actor}'; expected one of {', '.join(VALID_ACTORS)}.")
    if record.mode == "unattended" and record.actor != "agent":
        errors.append("Mode/actor mismatch: mode 'unattended' requires actor 'agent'.")
    if record.mode == "attended" and record.actor not in ("human", "joint"):
        errors.append("Mode/actor mismatch: mode 'attended' requires actor 'human' or 'joint'.")
    if record.stage not in VALID_STAGES:
        errors.append(f"Invalid stage '{record.stage}'; expected one of {', '.join(VALID_STAGES)}.")
    if record.status not in VALID_STATUSES:
        errors.append(f"Invalid status '{record.status}'; expected one of {', '.join(VALID_STATUSES)}.")
    if not record.scope.strip() or "\n" in record.scope or "\r" in record.scope:
        errors.append("Field 'scope' must be a non-empty single-line string.")
    if not is_valid_iso_utc(record.created_at):
        errors.append(f"Invalid created_at '{record.created_at}'; expected ISO-8601 UTC timestamp.")
    if record.supersedes is not None:
        if not DECISION_ID_RE.match(record.supersedes):
            errors.append(f"Invalid supersedes '{record.supersedes}'; expected D-NNN.")
        elif record.supersedes == record.id:
            errors.append(f"Decision '{record.id}' cannot supersede itself.")
    if not record.choice.strip():
        errors.append("Required section '## Choice' must not be empty.")
    if not record.why.strip():
        errors.append("Required section '## Why' must not be empty.")
    if record.alternatives is not None and not record.alternatives.strip():
        errors.append("Optional section '## Alternatives' is present but empty.")
    if record.impact is not None and not record.impact.strip():
        errors.append("Optional section '## Impact' is present but empty.")
    return errors


def discover_openspec_dir(explicit: str | None = None, start_dir: Path | None = None) -> Path:
    if explicit is not None:
        candidate = Path(explicit).expanduser().resolve()
        if not candidate.exists():
            raise DecisionError(f"OpenSpec directory does not exist: {candidate}")
        if not candidate.is_dir():
            raise DecisionError(f"OpenSpec path is not a directory: {candidate}")
        nested = candidate / "openspec"
        if nested.is_dir():
            return nested
        return candidate

    cwd = (start_dir or Path.cwd()).resolve()
    for directory in (cwd, *cwd.parents):
        nested = directory / "openspec"
        if nested.is_dir():
            return nested
    raise DecisionError(
        f"Could not discover an 'openspec/' directory upward from {cwd}. "
        "Pass --openspec-dir to specify one explicitly."
    )


def find_archived_change_dir(openspec_dir: Path, change_name: str) -> Path | None:
    archive_root = openspec_dir / "changes" / "archive"
    if not archive_root.is_dir():
        return None
    matches: list[Path] = []
    for entry in archive_root.iterdir():
        if not entry.is_dir():
            continue
        match = ARCHIVE_DIR_RE.match(entry.name)
        if match and match.group(1) == change_name:
            matches.append(entry)
    if not matches:
        return None
    matches.sort(key=lambda p: p.name, reverse=True)
    return matches[0]


def resolve_change_scope(openspec_dir: Path, change_name: str) -> ScopeInfo:
    safe_name = validate_safe_name(change_name, "change name")
    active_change_dir = openspec_dir / "changes" / safe_name
    durable_decisions_dir = openspec_dir / "decisions" / safe_name

    if active_change_dir.is_dir():
        return ScopeInfo(
            kind="change",
            name=safe_name,
            label=f"change:{safe_name}",
            directory=active_change_dir / "decisions",
            is_archived_target=False,
        )

    if durable_decisions_dir.is_dir() or find_archived_change_dir(openspec_dir, safe_name) is not None:
        return ScopeInfo(
            kind="change",
            name=safe_name,
            label=f"change:{safe_name}",
            directory=durable_decisions_dir,
            is_archived_target=True,
        )

    raise DecisionError(
        f"Change '{safe_name}' was not found under {openspec_dir / 'changes'}, "
        f"{openspec_dir / 'changes' / 'archive'}, or {openspec_dir / 'decisions'}."
    )


def resolve_session_scope(openspec_dir: Path, session_id: str) -> ScopeInfo:
    safe_id = validate_safe_name(session_id, "session id")
    return ScopeInfo(
        kind="session",
        name=safe_id,
        label=f"session:{safe_id}",
        directory=openspec_dir / "decisions" / "_sessions" / safe_id,
    )


def resolve_general_scope(openspec_dir: Path) -> ScopeInfo:
    return ScopeInfo(
        kind="general",
        name=None,
        label="general",
        directory=openspec_dir / "decisions" / "_general",
    )


def discover_all_scopes(openspec_dir: Path) -> list[ScopeInfo]:
    scopes: list[ScopeInfo] = []

    changes_root = openspec_dir / "changes"
    if changes_root.is_dir():
        for entry in sorted(changes_root.iterdir(), key=lambda p: p.name):
            if not entry.is_dir() or entry.name == "archive" or entry.name.startswith("."):
                continue
            decisions_dir = entry / "decisions"
            if decisions_dir.is_dir():
                scopes.append(
                    ScopeInfo(
                        kind="change",
                        name=entry.name,
                        label=f"change:{entry.name}",
                        directory=decisions_dir,
                        is_archived_target=False,
                    )
                )

    decisions_root = openspec_dir / "decisions"
    if decisions_root.is_dir():
        for entry in sorted(decisions_root.iterdir(), key=lambda p: p.name):
            if not entry.is_dir() or entry.name in ("_sessions", "_general") or entry.name.startswith("."):
                continue
            scopes.append(
                ScopeInfo(
                    kind="change",
                    name=entry.name,
                    label=f"change:{entry.name}",
                    directory=entry,
                    is_archived_target=True,
                )
            )

        sessions_root = decisions_root / "_sessions"
        if sessions_root.is_dir():
            for entry in sorted(sessions_root.iterdir(), key=lambda p: p.name):
                if not entry.is_dir() or entry.name.startswith("."):
                    continue
                scopes.append(
                    ScopeInfo(
                        kind="session",
                        name=entry.name,
                        label=f"session:{entry.name}",
                        directory=entry,
                    )
                )

        general_dir = decisions_root / "_general"
        if general_dir.is_dir():
            scopes.append(
                ScopeInfo(
                    kind="general",
                    name=None,
                    label="general",
                    directory=general_dir,
                )
            )

    return scopes


def atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            prefix=f".{path.name}.tmp-",
            delete=False,
        ) as handle:
            tmp_path = Path(handle.name)
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
        raise


def serialize_decision(record: DecisionRecord) -> str:
    lines = [
        "---",
        f"id: {record.id}",
        f"title: {record.title.strip()}",
        f"mode: {record.mode}",
        f"actor: {record.actor}",
        f"stage: {record.stage}",
        f"status: {record.status}",
        f"scope: {record.scope}",
        f"created_at: {record.created_at}",
    ]
    if record.supersedes:
        lines.append(f"supersedes: {record.supersedes}")
    if record.tags:
        lines.append(f"tags: {', '.join(record.tags)}")
    lines.append("---")

    body_parts = [
        f"## Choice\n{record.choice.strip()}",
        f"## Why\n{record.why.strip()}",
    ]
    if record.alternatives is not None and record.alternatives.strip():
        body_parts.append(f"## Alternatives\n{record.alternatives.strip()}")
    if record.impact is not None and record.impact.strip():
        body_parts.append(f"## Impact\n{record.impact.strip()}")

    return "\n".join(lines) + "\n\n" + "\n\n".join(body_parts) + "\n"


def parse_decision_text(text: str, path: Path | None = None) -> tuple[DecisionRecord | None, list[str]]:
    errors: list[str] = []
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, ["Missing opening frontmatter delimiter '---' on line 1."]

    closing_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            closing_idx = idx
            break
    if closing_idx is None:
        return None, ["Missing closing frontmatter delimiter '---'."]

    frontmatter: dict[str, str] = {}
    for line_num, raw_line in enumerate(lines[1:closing_idx], start=2):
        if not raw_line.strip():
            errors.append(f"Blank line in frontmatter at line {line_num}.")
            continue
        if ":" not in raw_line:
            errors.append(f"Malformed frontmatter line {line_num}: expected 'key: value'.")
            continue
        key, _, raw_value = raw_line.partition(":")
        key = key.strip()
        value = raw_value.strip()
        if not key:
            errors.append(f"Empty frontmatter key at line {line_num}.")
            continue
        if key not in ALLOWED_FRONTMATTER_KEYS:
            errors.append(f"Unknown frontmatter key '{key}' at line {line_num}.")
            continue
        if key in frontmatter:
            errors.append(f"Duplicate frontmatter key '{key}' at line {line_num}.")
            continue
        frontmatter[key] = value

    for req_key in REQUIRED_FRONTMATTER_KEYS:
        if req_key not in frontmatter or not frontmatter[req_key]:
            errors.append(f"Missing required frontmatter field '{req_key}'.")

    body_lines = lines[closing_idx + 1 :]
    sections: dict[str, str] = {}
    current_section: str | None = None
    buffer: list[str] = []
    preamble_lines: list[str] = []

    def flush_section() -> None:
        if current_section is not None:
            sections[current_section] = "\n".join(buffer).strip()

    for line_num, raw_line in enumerate(body_lines, start=closing_idx + 2):
        match = SECTION_HEADING_RE.match(raw_line)
        if match:
            flush_section()
            heading = match.group(1).strip()
            if heading not in ALLOWED_SECTIONS:
                errors.append(f"Unknown section heading '## {heading}' at line {line_num}.")
                current_section = None
                buffer = []
                continue
            if heading in sections:
                errors.append(f"Duplicate section heading '## {heading}' at line {line_num}.")
                current_section = None
                buffer = []
                continue
            current_section = heading
            buffer = []
        else:
            if current_section is None:
                if raw_line.strip():
                    preamble_lines.append(raw_line)
            else:
                buffer.append(raw_line)
    flush_section()

    if preamble_lines:
        errors.append("Unexpected content outside '## <Section>' headings.")

    for req_sec in REQUIRED_SECTIONS:
        if req_sec not in sections:
            errors.append(f"Missing required section '## {req_sec}'.")

    tags_raw = frontmatter.get("tags")
    tags = parse_tags(tags_raw) if tags_raw else []
    supersedes_raw = frontmatter.get("supersedes")
    supersedes = supersedes_raw if supersedes_raw else None

    record = DecisionRecord(
        id=frontmatter.get("id", ""),
        title=frontmatter.get("title", ""),
        mode=frontmatter.get("mode", ""),
        actor=frontmatter.get("actor", ""),
        stage=frontmatter.get("stage", ""),
        status=frontmatter.get("status", ""),
        scope=frontmatter.get("scope", ""),
        created_at=frontmatter.get("created_at", ""),
        choice=sections.get("Choice", ""),
        why=sections.get("Why", ""),
        alternatives=sections.get("Alternatives"),
        impact=sections.get("Impact"),
        supersedes=supersedes,
        tags=tags,
        path=path,
    )

    errors.extend(validate_record_fields(record))
    return record, errors


def parse_decision_file(path: Path) -> tuple[DecisionRecord | None, list[str]]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return None, [f"Failed to read {path}: {exc}"]
    return parse_decision_text(text, path=path)


def list_decision_files(directory: Path) -> list[Path]:
    if not directory.is_dir():
        return []
    files = [
        p
        for p in directory.iterdir()
        if p.is_file() and p.suffix == ".md" and p.name != "INDEX.md"
    ]
    files.sort(key=lambda p: p.name)
    return files


def load_scope_records(scope: ScopeInfo) -> list[DecisionRecord]:
    records: list[DecisionRecord] = []
    for path in list_decision_files(scope.directory):
        record, errors = parse_decision_file(path)
        if record is None or errors:
            detail = "; ".join(errors) if errors else "unreadable decision file"
            raise DecisionError(f"Invalid decision file {path}: {detail}")
        records.append(record)
    records.sort(key=lambda r: (decision_id_number(r.id), r.id))
    return records


def allocate_next_id(scope: ScopeInfo) -> str:
    max_num = 0
    for path in list_decision_files(scope.directory):
        match = DECISION_FILENAME_RE.match(path.name)
        if match:
            max_num = max(max_num, decision_id_number(match.group(1)))
        else:
            record, _ = parse_decision_file(path)
            if record and DECISION_ID_RE.match(record.id):
                max_num = max(max_num, decision_id_number(record.id))
    return f"D-{max_num + 1:03d}"


def escape_markdown_cell(text: str) -> str:
    return text.replace("|", "\\|").strip()


def safe_id_sort_key(decision_id: str) -> tuple[int, str]:
    match = DECISION_ID_RE.match(decision_id)
    if match:
        return (int(match.group(1)), decision_id)
    return (10**9, decision_id)


def render_index(scope_label: str, records: list[DecisionRecord]) -> str:
    sorted_records = sorted(records, key=lambda r: safe_id_sort_key(r.id))
    lines = [
        "# Decisions Index",
        "",
        f"Scope: `{scope_label}`",
        "",
    ]
    if not sorted_records:
        lines.append("_No decisions recorded._")
        lines.append("")
        return "\n".join(lines)

    lines.extend(
        [
            "| ID | Mode | Actor | Stage | Status | Title |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for rec in sorted_records:
        filename = rec.path.name if rec.path is not None else f"{rec.id}-{slugify(rec.title)}.md"
        lines.append(
            f"| [{rec.id}]({filename}) | {rec.mode} | {rec.actor} | {rec.stage} | {rec.status} | {escape_markdown_cell(rec.title)} |"
        )
    lines.append("")
    return "\n".join(lines)


def write_scope_index(scope: ScopeInfo, records: list[DecisionRecord]) -> Path:
    index_path = scope.directory / "INDEX.md"
    atomic_write_text(index_path, render_index(scope.label, records))
    return index_path


def find_record_by_id(records: list[DecisionRecord], decision_id: str) -> DecisionRecord | None:
    for rec in records:
        if rec.id == decision_id:
            return rec
    return None


def resolve_single_scope_from_args(args: argparse.Namespace, openspec_dir: Path) -> ScopeInfo:
    selected = sum(
        1 for flag in (args.change is not None, args.session is not None, bool(args.general)) if flag
    )
    if selected != 1:
        raise DecisionError("Specify exactly one scope: --change <name>, --session <id>, or --general.")
    if args.change is not None:
        return resolve_change_scope(openspec_dir, args.change)
    if args.session is not None:
        return resolve_session_scope(openspec_dir, args.session)
    return resolve_general_scope(openspec_dir)


def resolve_multi_scopes_from_args(args: argparse.Namespace, openspec_dir: Path) -> list[ScopeInfo]:
    selected = sum(
        1
        for flag in (
            args.change is not None,
            args.session is not None,
            bool(args.general),
            bool(args.all),
        )
        if flag
    )
    if selected > 1:
        raise DecisionError(
            "Scope flags --change, --session, --general, and --all are mutually exclusive."
        )
    if args.change is not None:
        return [resolve_change_scope(openspec_dir, args.change)]
    if args.session is not None:
        return [resolve_session_scope(openspec_dir, args.session)]
    if args.general:
        return [resolve_general_scope(openspec_dir)]
    return discover_all_scopes(openspec_dir)


def resolve_target_id(args: argparse.Namespace) -> str:
    positional = getattr(args, "decision_id", None)
    flagged = getattr(args, "id_opt", None)
    if positional and flagged and positional.upper() != flagged.upper():
        raise DecisionError("Conflicting decision IDs provided via positional argument and --id.")
    raw = positional or flagged
    if not raw:
        raise DecisionError("A decision ID is required (e.g., D-001 or --id D-001).")
    return normalize_decision_id(raw)


def emit_output(payload: Any, text: str, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(text)


def format_display_path(path: Path, openspec_dir: Path) -> str:
    """Return repo-relative POSIX path when under openspec_dir.parent, else str(path)."""
    repo_root = openspec_dir.parent
    try:
        return path.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        return str(path)


def validate_limit(limit: int | None) -> int | None:
    """Ensure optional --limit is >= 1."""
    if limit is not None and limit < 1:
        raise DecisionError(f"Invalid --limit '{limit}'; expected an integer >= 1.")
    return limit


def resolve_status_filter(args: argparse.Namespace) -> str | None:
    """Resolve --status and --active-only with mutual-exclusion check."""
    status = getattr(args, "status", None)
    active_only = bool(getattr(args, "active_only", False))
    if active_only and status is not None:
        raise DecisionError("Flags --active-only and --status are mutually exclusive.")
    return "active" if active_only else status


def cmd_add(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    scope = resolve_single_scope_from_args(args, openspec_dir)
    existing = load_scope_records(scope)
    new_id = allocate_next_id(scope)

    supersedes: str | None = None
    superseded_record: DecisionRecord | None = None
    if args.supersedes:
        supersedes = normalize_decision_id(args.supersedes)
        superseded_record = find_record_by_id(existing, supersedes)
        if superseded_record is None:
            raise DecisionError(
                f"Cannot supersede '{supersedes}': decision not found in scope '{scope.label}'."
            )

    title = validate_single_line(args.title, "title")
    tags = parse_tags(args.tags)
    record = DecisionRecord(
        id=new_id,
        title=title,
        mode=args.mode,
        actor=args.actor,
        stage=args.stage,
        status=args.status,
        scope=scope.label,
        created_at=now_utc_iso(),
        choice=args.choice.strip(),
        why=args.why.strip(),
        alternatives=args.alternatives.strip() if args.alternatives is not None else None,
        impact=args.impact.strip() if args.impact is not None else None,
        supersedes=supersedes,
        tags=tags,
    )

    errors = validate_record_fields(record)
    if errors:
        raise DecisionError("Invalid decision data:\n- " + "\n- ".join(errors))

    filename = f"{record.id}-{slugify(record.title)}.md"
    record.path = scope.directory / filename

    if superseded_record is not None and superseded_record.path is not None:
        superseded_record.status = "superseded"
        atomic_write_text(superseded_record.path, serialize_decision(superseded_record))

    atomic_write_text(record.path, serialize_decision(record))
    updated_records = existing + [record]
    index_path = write_scope_index(scope, updated_records)

    validated = bool(getattr(args, "validate", False))
    if validated:
        validation = validate_scope_directory(scope, strict=True)
        if not validation["valid"]:
            raise DecisionError(
                "Post-add strict validation failed:\n- "
                + "\n- ".join(validation["violations"])
            )

    payload: dict[str, Any] = {
        "action": "add",
        "scope": scope.label,
        "decision": record.to_dict(),
        "superseded": superseded_record.id if superseded_record else None,
        "index": str(index_path),
    }
    if validated:
        payload["validated"] = True
    display_path = format_display_path(record.path, openspec_dir)
    text = f"Recorded {record.id} ({record.mode}/{record.actor}/{record.stage}) in {display_path}"
    if superseded_record:
        text += f" [superseded {superseded_record.id}]"
    if validated:
        text += " [valid]"
    emit_output(payload, text, as_json)
    return 0


def cmd_get(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    scope = resolve_single_scope_from_args(args, openspec_dir)
    target_id = resolve_target_id(args)
    records = load_scope_records(scope)
    record = find_record_by_id(records, target_id)
    if record is None:
        raise DecisionError(f"Decision '{target_id}' not found in scope '{scope.label}'.")

    text = serialize_decision(record).rstrip("\n")
    emit_output(record.to_dict(), text, as_json)
    return 0


def filter_records(
    records: list[DecisionRecord],
    mode: str | None = None,
    actor: str | None = None,
    stage: str | None = None,
    status: str | None = None,
    tag: str | None = None,
) -> list[DecisionRecord]:
    result: list[DecisionRecord] = []
    for rec in records:
        if mode and rec.mode != mode:
            continue
        if actor and rec.actor != actor:
            continue
        if stage and rec.stage != stage:
            continue
        if status and rec.status != status:
            continue
        if tag and tag not in rec.tags:
            continue
        result.append(rec)
    return result


def cmd_list(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    limit = validate_limit(getattr(args, "limit", None))
    status_filter = resolve_status_filter(args)
    compact = bool(getattr(args, "compact", False))

    scopes = resolve_multi_scopes_from_args(args, openspec_dir)
    multi_scope = bool(args.all) or (
        args.change is None and args.session is None and not args.general
    )
    collected: list[DecisionRecord] = []
    for scope in scopes:
        collected.extend(load_scope_records(scope))

    filtered = filter_records(
        collected,
        mode=args.mode,
        actor=args.actor,
        stage=args.stage,
        status=status_filter,
        tag=args.tag,
    )
    displayed = filtered[:limit] if limit is not None else filtered
    omitted = len(filtered) - len(displayed)

    payload = {
        "count": len(displayed),
        "decisions": [rec.to_dict() for rec in displayed],
    }
    if not displayed:
        text = "No decisions found."
    else:
        lines: list[str] = []
        if not multi_scope:
            lines.append(f"Scope: `{scopes[0].label}` ({len(filtered)})")
        for rec in displayed:
            title = escape_markdown_cell(rec.title)
            status_tag = f" [{rec.status}]" if rec.status != "active" else ""
            scope_prefix = f"{rec.scope} | " if multi_scope else ""
            if compact:
                lines.append(f"{scope_prefix}{rec.id} ({rec.stage}){status_tag} {title}")
            else:
                lines.append(
                    f"{scope_prefix}{rec.id} | {rec.stage} | {rec.mode}/{rec.actor} | {title}{status_tag}"
                )
        if omitted > 0:
            lines.append(
                f"... {omitted} more decision(s) omitted (showing {len(displayed)} of {len(filtered)})."
            )
        text = "\n".join(lines)
    emit_output(payload, text, as_json)
    return 0


def cmd_update(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    scope = resolve_single_scope_from_args(args, openspec_dir)
    target_id = resolve_target_id(args)
    records = load_scope_records(scope)
    record = find_record_by_id(records, target_id)
    if record is None or record.path is None:
        raise DecisionError(f"Decision '{target_id}' not found in scope '{scope.label}'.")

    mutated = False
    if args.title is not None:
        record.title = validate_single_line(args.title, "title")
        mutated = True
    if args.mode is not None:
        record.mode = args.mode
        mutated = True
    if args.actor is not None:
        record.actor = args.actor
        mutated = True
    if args.stage is not None:
        record.stage = args.stage
        mutated = True
    if args.status is not None:
        record.status = args.status
        mutated = True
    if args.choice is not None:
        record.choice = args.choice.strip()
        mutated = True
    if args.why is not None:
        record.why = args.why.strip()
        mutated = True
    if args.clear_alternatives:
        record.alternatives = None
        mutated = True
    elif args.alternatives is not None:
        record.alternatives = args.alternatives.strip()
        mutated = True
    if args.clear_impact:
        record.impact = None
        mutated = True
    elif args.impact is not None:
        record.impact = args.impact.strip()
        mutated = True
    if args.clear_tags:
        record.tags = []
        mutated = True
    elif args.tags is not None:
        record.tags = parse_tags(args.tags)
        mutated = True

    superseded_target: DecisionRecord | None = None
    if args.clear_supersedes:
        record.supersedes = None
        mutated = True
    elif args.supersedes is not None:
        sup_id = normalize_decision_id(args.supersedes)
        if sup_id == record.id:
            raise DecisionError(f"Decision '{record.id}' cannot supersede itself.")
        superseded_target = find_record_by_id(records, sup_id)
        if superseded_target is None:
            raise DecisionError(
                f"Cannot supersede '{sup_id}': decision not found in scope '{scope.label}'."
            )
        record.supersedes = sup_id
        mutated = True

    if not mutated:
        raise DecisionError("No fields specified to update.")

    errors = validate_record_fields(record)
    if errors:
        raise DecisionError("Updated decision is invalid:\n- " + "\n- ".join(errors))

    if superseded_target is not None and superseded_target.path is not None:
        superseded_target.status = "superseded"
        atomic_write_text(superseded_target.path, serialize_decision(superseded_target))

    atomic_write_text(record.path, serialize_decision(record))
    index_path = write_scope_index(scope, records)

    payload = {
        "action": "update",
        "scope": scope.label,
        "decision": record.to_dict(),
        "index": str(index_path),
    }
    text = f"Updated {record.id} in {format_display_path(record.path, openspec_dir)}"
    emit_output(payload, text, as_json)
    return 0


def cmd_delete(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    scope = resolve_single_scope_from_args(args, openspec_dir)
    target_id = resolve_target_id(args)
    records = load_scope_records(scope)
    record = find_record_by_id(records, target_id)
    if record is None or record.path is None:
        raise DecisionError(f"Decision '{target_id}' not found in scope '{scope.label}'.")

    dependents = [rec.id for rec in records if rec.supersedes == target_id]
    if dependents and not args.force:
        raise DecisionError(
            f"Cannot delete '{target_id}' because it is referenced in 'supersedes' by: "
            f"{', '.join(dependents)}. Pass --force to delete anyway."
        )

    deleted_path = record.path
    deleted_path.unlink()
    remaining = [rec for rec in records if rec.id != target_id]
    index_path = write_scope_index(scope, remaining)

    payload = {
        "action": "delete",
        "scope": scope.label,
        "deleted_id": target_id,
        "deleted_file": str(deleted_path),
        "index": str(index_path),
    }
    text = f"Deleted {target_id} ({format_display_path(deleted_path, openspec_dir)})"
    emit_output(payload, text, as_json)
    return 0


def validate_scope_directory(scope: ScopeInfo, strict: bool = True) -> dict[str, Any]:
    violations: list[str] = []
    if not scope.directory.is_dir():
        return {
            "scope": scope.label,
            "directory": str(scope.directory),
            "decision_count": 0,
            "valid": True,
            "violations": [],
        }

    records: list[DecisionRecord] = []
    id_to_files: dict[str, list[str]] = {}
    decision_files: list[Path] = []

    for entry in sorted(scope.directory.iterdir(), key=lambda p: p.name):
        if entry.name.startswith("."):
            continue
        if entry.is_dir():
            if strict:
                violations.append(
                    f"[{scope.label}] Unexpected subdirectory '{entry.name}' in {scope.directory}."
                )
            continue
        if entry.name == "INDEX.md":
            continue
        if entry.suffix != ".md":
            if strict:
                violations.append(
                    f"[{scope.label}] Unexpected non-Markdown file '{entry.name}' in {scope.directory}."
                )
            continue
        decision_files.append(entry)

    for path in decision_files:
        fn_match = DECISION_FILENAME_RE.match(path.name)
        if not fn_match:
            violations.append(
                f"[{scope.label}] {path.name}: Invalid decision filename; "
                f"expected pattern {DECISION_FILENAME_RE.pattern}."
            )
        record, parse_errors = parse_decision_file(path)
        for err in parse_errors:
            violations.append(f"[{scope.label}] {path.name}: {err}")
        if record is None:
            continue
        records.append(record)
        if fn_match and record.id and fn_match.group(1) != record.id:
            violations.append(
                f"[{scope.label}] {path.name}: Filename ID '{fn_match.group(1)}' "
                f"does not match frontmatter id '{record.id}'."
            )
        if record.scope and record.scope != scope.label:
            violations.append(
                f"[{scope.label}] {path.name}: Scope mismatch; expected '{scope.label}', "
                f"found '{record.scope}'."
            )
        if record.id:
            id_to_files.setdefault(record.id, []).append(path.name)

    for rec_id, filenames in sorted(id_to_files.items()):
        if len(filenames) > 1:
            violations.append(
                f"[{scope.label}] Duplicate decision ID '{rec_id}' found in: {', '.join(filenames)}."
            )

    seen_ids = set(id_to_files.keys())
    for rec in records:
        if rec.supersedes and rec.supersedes != rec.id and DECISION_ID_RE.match(rec.supersedes):
            if rec.supersedes not in seen_ids:
                fname = rec.path.name if rec.path else rec.id
                violations.append(
                    f"[{scope.label}] {fname}: Field 'supersedes' references unknown decision "
                    f"'{rec.supersedes}' in scope '{scope.label}'."
                )

    index_path = scope.directory / "INDEX.md"
    if strict or index_path.is_file():
        if not index_path.is_file():
            violations.append(f"[{scope.label}] Missing INDEX.md in {scope.directory}.")
        else:
            expected_index = render_index(scope.label, records)
            try:
                actual_index = index_path.read_text(encoding="utf-8")
            except OSError as exc:
                violations.append(f"[{scope.label}] Failed to read INDEX.md: {exc}")
            else:
                if actual_index != expected_index:
                    violations.append(
                        f"[{scope.label}] Stale INDEX.md in {scope.directory}: "
                        "does not match current decision files."
                    )

    return {
        "scope": scope.label,
        "directory": str(scope.directory),
        "decision_count": len(decision_files),
        "valid": len(violations) == 0,
        "violations": violations,
    }


def cmd_validate(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    scopes = resolve_multi_scopes_from_args(args, openspec_dir)
    strict = bool(args.strict)
    scope_results = [validate_scope_directory(scope, strict=strict) for scope in scopes]
    all_violations: list[str] = []
    for res in scope_results:
        all_violations.extend(res["violations"])

    valid = len(all_violations) == 0
    payload = {
        "valid": valid,
        "strict": strict,
        "checked_scopes": len(scope_results),
        "scopes": scope_results,
        "violations": all_violations,
    }
    if valid:
        total_decisions = sum(r["decision_count"] for r in scope_results)
        text = (
            f"Validation passed ({total_decisions} decision(s) across "
            f"{len(scope_results)} scope(s){', strict' if strict else ''})."
        )
    else:
        lines = [f"Validation failed with {len(all_violations)} violation(s):"]
        for item in all_violations:
            lines.append(f"- {item}")
        text = "\n".join(lines)

    emit_output(payload, text, as_json)
    return 0 if valid else 1


def parse_id_selection(raw_ids: list[str] | None) -> list[str]:
    if not raw_ids:
        return []
    result: list[str] = []
    seen: set[str] = set()
    for chunk in raw_ids:
        for part in chunk.split(","):
            cleaned = part.strip()
            if not cleaned:
                continue
            norm = normalize_decision_id(cleaned)
            if norm not in seen:
                seen.add(norm)
                result.append(norm)
    return result


def cmd_promote(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    source_scope = resolve_session_scope(openspec_dir, args.from_session)
    if not source_scope.directory.is_dir():
        raise DecisionError(
            f"Source session '{args.from_session}' does not exist at {source_scope.directory}."
        )

    source_validation = validate_scope_directory(source_scope, strict=True)
    if not source_validation["valid"]:
        raise DecisionError(
            "Source session failed strict validation:\n- "
            + "\n- ".join(source_validation["violations"])
        )

    source_records = load_scope_records(source_scope)
    if not source_records:
        raise DecisionError(f"Source session '{args.from_session}' has no decisions to promote.")

    if args.promote_all:
        selected = list(source_records)
    else:
        requested_ids = parse_id_selection(args.ids)
        if not requested_ids:
            raise DecisionError("Specify --all or at least one decision ID via --ids.")
        source_by_id = {rec.id: rec for rec in source_records}
        missing = [req_id for req_id in requested_ids if req_id not in source_by_id]
        if missing:
            raise DecisionError(
                f"Requested decision ID(s) not found in session '{args.from_session}': "
                f"{', '.join(missing)}."
            )
        selected = [source_by_id[req_id] for req_id in requested_ids]
        selected.sort(key=lambda r: safe_id_sort_key(r.id))

    selected_ids = {rec.id for rec in selected}
    for rec in selected:
        if rec.supersedes and rec.supersedes not in selected_ids:
            raise DecisionError(
                f"Cannot promote '{rec.id}' without also promoting superseded decision "
                f"'{rec.supersedes}'."
            )

    remaining_source = [rec for rec in source_records if rec.id not in selected_ids]
    if not args.keep_session:
        for rem in remaining_source:
            if rem.supersedes and rem.supersedes in selected_ids:
                raise DecisionError(
                    f"Cannot remove '{rem.supersedes}' from session '{args.from_session}' "
                    f"because remaining decision '{rem.id}' supersedes it. Promote both or pass --keep-session."
                )

    if args.to_change is not None:
        target_scope = resolve_change_scope(openspec_dir, args.to_change)
    else:
        target_scope = resolve_general_scope(openspec_dir)

    if target_scope.directory.is_dir():
        target_validation = validate_scope_directory(target_scope, strict=True)
        if not target_validation["valid"]:
            raise DecisionError(
                f"Target scope '{target_scope.label}' failed strict validation:\n- "
                + "\n- ".join(target_validation["violations"])
            )

    existing_target = load_scope_records(target_scope)
    next_num = max((decision_id_number(r.id) for r in existing_target), default=0) + 1

    id_map: dict[str, str] = {}
    for rec in selected:
        id_map[rec.id] = f"D-{next_num:03d}"
        next_num += 1

    promoted_records: list[DecisionRecord] = []
    mappings: list[dict[str, str]] = []
    for rec in selected:
        new_id = id_map[rec.id]
        new_supersedes = id_map[rec.supersedes] if rec.supersedes else None
        new_rec = DecisionRecord(
            id=new_id,
            title=rec.title,
            mode=rec.mode,
            actor=rec.actor,
            stage=rec.stage,
            status=rec.status,
            scope=target_scope.label,
            created_at=rec.created_at,
            choice=rec.choice,
            why=rec.why,
            alternatives=rec.alternatives,
            impact=rec.impact,
            supersedes=new_supersedes,
            tags=list(rec.tags),
        )
        new_rec.path = target_scope.directory / f"{new_id}-{slugify(new_rec.title)}.md"
        atomic_write_text(new_rec.path, serialize_decision(new_rec))
        promoted_records.append(new_rec)
        mappings.append(
            {
                "from_id": rec.id,
                "to_id": new_id,
                "file": str(new_rec.path),
            }
        )

    target_index = write_scope_index(target_scope, existing_target + promoted_records)

    if not args.keep_session:
        for rec in selected:
            if rec.path is not None and rec.path.exists():
                rec.path.unlink()
        source_index = write_scope_index(source_scope, remaining_source)
    else:
        source_index = write_scope_index(source_scope, source_records)

    payload = {
        "action": "promote",
        "from_scope": source_scope.label,
        "to_scope": target_scope.label,
        "kept_session": bool(args.keep_session),
        "promoted": mappings,
        "target_index": str(target_index),
        "source_index": str(source_index),
    }
    id_pairs = ", ".join(f"{item['from_id']}->{item['to_id']}" for item in mappings)
    kept_note = " [kept session]" if args.keep_session else ""
    text = (
        f"Promoted {len(mappings)} decision(s) {source_scope.label} -> {target_scope.label} "
        f"({id_pairs}){kept_note}."
    )
    emit_output(payload, text, as_json)
    return 0


def cmd_sync(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    change_name = validate_safe_name(args.change, "change name")
    scope_label = f"change:{change_name}"
    dest_scope = ScopeInfo(
        kind="change",
        name=change_name,
        label=scope_label,
        directory=openspec_dir / "decisions" / change_name,
        is_archived_target=True,
    )

    src_dir: Path | None = None
    if args.from_archived is not None:
        explicit_path = Path(args.from_archived).expanduser().resolve()
        if not explicit_path.is_dir():
            raise DecisionError(f"Archived source path does not exist: {explicit_path}")
        nested_decisions = explicit_path / "decisions"
        src_dir = nested_decisions if nested_decisions.is_dir() else explicit_path
    else:
        active_change_dir = openspec_dir / "changes" / change_name
        archived_change_dir = find_archived_change_dir(openspec_dir, change_name)
        if active_change_dir.is_dir() and (active_change_dir / "decisions").is_dir():
            src_dir = active_change_dir / "decisions"
        elif archived_change_dir is not None and (archived_change_dir / "decisions").is_dir():
            src_dir = archived_change_dir / "decisions"
        elif dest_scope.directory.is_dir():
            dest_validation = validate_scope_directory(dest_scope, strict=True)
            if not dest_validation["valid"]:
                raise DecisionError(
                    "Durable decision store failed strict validation:\n- "
                    + "\n- ".join(dest_validation["violations"])
                )
            existing_durable = load_scope_records(dest_scope)
            payload = {
                "action": "sync",
                "change": change_name,
                "source": None,
                "destination": str(dest_scope.directory),
                "copied": [],
                "updated": [],
                "unchanged": [r.id for r in existing_durable],
                "total": len(existing_durable),
            }
            dest_rel = format_display_path(dest_scope.directory, openspec_dir)
            text = (
                f"Already synced '{change_name}' -> {dest_rel} "
                f"({len(existing_durable)} decision(s))."
            )
            emit_output(payload, text, as_json)
            return 0
        elif active_change_dir.is_dir() or archived_change_dir is not None:
            payload = {
                "action": "sync",
                "change": change_name,
                "source": None,
                "destination": str(dest_scope.directory),
                "copied": [],
                "updated": [],
                "unchanged": [],
                "total": 0,
            }
            text = f"No staged decisions found for '{change_name}'; nothing to sync."
            emit_output(payload, text, as_json)
            return 0
        else:
            raise DecisionError(
                f"Change '{change_name}' was not found under active changes, archive, or durable decisions."
            )

    src_scope = ScopeInfo(
        kind="change",
        name=change_name,
        label=scope_label,
        directory=src_dir,
        is_archived_target=False,
    )
    src_validation = validate_scope_directory(src_scope, strict=True)
    if not src_validation["valid"]:
        raise DecisionError(
            f"Pre-sync strict validation failed for {src_dir}:\n- "
            + "\n- ".join(src_validation["violations"])
        )

    src_records = load_scope_records(src_scope)

    if dest_scope.directory.is_dir():
        dest_validation = validate_scope_directory(dest_scope, strict=True)
        if not dest_validation["valid"]:
            raise DecisionError(
                f"Destination {dest_scope.directory} failed strict validation:\n- "
                + "\n- ".join(dest_validation["violations"])
            )
    dest_records = load_scope_records(dest_scope)
    dest_by_id = {rec.id: rec for rec in dest_records}

    copied: list[str] = []
    updated: list[str] = []
    unchanged: list[str] = []

    for src_rec in src_records:
        assert src_rec.path is not None
        src_text = serialize_decision(src_rec)
        target_path = dest_scope.directory / src_rec.path.name
        existing = dest_by_id.get(src_rec.id)
        if existing is None:
            atomic_write_text(target_path, src_text)
            copied.append(src_rec.id)
        else:
            assert existing.path is not None
            existing_text = existing.path.read_text(encoding="utf-8")
            if existing.path.name == target_path.name and existing_text == src_text:
                unchanged.append(src_rec.id)
            else:
                if existing.path.name != target_path.name and existing.path.exists():
                    existing.path.unlink()
                atomic_write_text(target_path, src_text)
                updated.append(src_rec.id)

    final_records = load_scope_records(dest_scope)
    index_path = write_scope_index(dest_scope, final_records)

    payload = {
        "action": "sync",
        "change": change_name,
        "source": str(src_dir),
        "destination": str(dest_scope.directory),
        "copied": copied,
        "updated": updated,
        "unchanged": unchanged,
        "total": len(final_records),
        "index": str(index_path),
    }
    dest_rel = format_display_path(dest_scope.directory, openspec_dir)
    text = (
        f"Synced '{change_name}' -> {dest_rel} "
        f"(copied={len(copied)}, updated={len(updated)}, unchanged={len(unchanged)}, total={len(final_records)})."
    )
    emit_output(payload, text, as_json)
    return 0


def render_summary_markdown(
    records: list[DecisionRecord],
    scope_desc: str,
    mode_filter: str | None = None,
    multi_scope: bool = False,
    compact: bool = False,
    full: bool = False,
    limit: int | None = None,
) -> str:
    if compact and full:
        raise DecisionError("Flags --compact and --full are mutually exclusive.")
    validate_limit(limit)

    heading = (
        "## Unattended Decisions Digest"
        if mode_filter == "unattended"
        else "## Decisions Summary"
    )
    if not records:
        label = f"{mode_filter} " if mode_filter else ""
        return "\n".join(
            [
                heading,
                "",
                f"**Scope:** `{scope_desc}`",
                "",
                f"_No {label}decisions recorded for `{scope_desc}`._",
            ]
        )

    is_compact = compact or (not full and len(records) > AUTO_COMPACT_THRESHOLD)
    displayed = records[:limit] if limit is not None else records
    omitted = len(records) - len(displayed)

    if is_compact:
        scope_line = (
            f"**Scope:** `{scope_desc}` ({len(records)}; compact; pass --full for rationale)"
        )
    else:
        scope_line = f"**Scope:** `{scope_desc}`"

    lines = [heading, "", scope_line, ""]
    for rec in displayed:
        scope_prefix = f"{rec.scope} | " if multi_scope else ""
        status_tag = f" [{rec.status}]" if rec.status != "active" else ""
        if is_compact:
            lines.append(
                f"- {scope_prefix}{rec.id} ({rec.stage}){status_tag} {rec.title}: {rec.choice}"
            )
        else:
            actor_meta = rec.actor if mode_filter else f"{rec.mode}/{rec.actor}"
            lines.append(
                f"- {scope_prefix}{rec.id} ({rec.stage}, {actor_meta}){status_tag} "
                f"**{rec.title}**: {rec.choice} — Why: {rec.why}"
            )

    if omitted > 0:
        lines.append(
            f"\n_... {omitted} more decision(s) omitted (showing {len(displayed)} of {len(records)})._"
        )
    return "\n".join(lines)


def cmd_summary(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    compact = bool(getattr(args, "compact", False))
    full = bool(getattr(args, "full", False))
    if compact and full:
        raise DecisionError("Flags --compact and --full are mutually exclusive.")
    limit = validate_limit(getattr(args, "limit", None))
    status_filter = resolve_status_filter(args)
    run_validate = bool(getattr(args, "validate", False))

    scopes = resolve_multi_scopes_from_args(args, openspec_dir)
    if run_validate:
        all_violations: list[str] = []
        for scope in scopes:
            val = validate_scope_directory(scope, strict=True)
            all_violations.extend(val["violations"])
        if all_violations:
            raise DecisionError(
                "Pre-summary strict validation failed:\n- " + "\n- ".join(all_violations)
            )

    multi_scope = args.all or (
        args.change is None and args.session is None and not args.general
    )
    scope_desc = "all" if multi_scope else scopes[0].label

    collected: list[DecisionRecord] = []
    for scope in scopes:
        collected.extend(load_scope_records(scope))

    filtered = filter_records(
        collected,
        mode=args.mode,
        actor=args.actor,
        stage=args.stage,
        status=status_filter,
        tag=args.tag,
    )
    displayed = filtered[:limit] if limit is not None else filtered

    payload = {
        "scope": scope_desc,
        "filters": {
            "mode": args.mode,
            "actor": args.actor,
            "stage": args.stage,
            "status": status_filter,
            "tag": args.tag,
        },
        "count": len(displayed),
        "decisions": [rec.to_dict() for rec in displayed],
    }
    markdown = render_summary_markdown(
        filtered,
        scope_desc=scope_desc,
        mode_filter=args.mode,
        multi_scope=multi_scope,
        compact=compact,
        full=full,
        limit=limit,
    )
    emit_output(payload, markdown, as_json)
    return 0


def add_common_flags(parser: argparse.ArgumentParser, suppress_defaults: bool = False) -> None:
    default_dir: Any = argparse.SUPPRESS if suppress_defaults else None
    default_json: Any = argparse.SUPPRESS if suppress_defaults else False
    parser.add_argument(
        "--openspec-dir",
        default=default_dir,
        help="Explicit path to openspec/ directory (or repo root containing openspec/).",
    )
    parser.add_argument(
        "--json",
        dest="as_json",
        action="store_true",
        default=default_json,
        help="Emit machine-readable JSON output.",
    )


def add_single_scope_flags(parser: argparse.ArgumentParser) -> None:
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--change", help="Target active or archived/durable change name.")
    group.add_argument("--session", help="Target outside-of-change session ID.")
    group.add_argument("--general", action="store_true", help="Target standalone general scope.")


def add_multi_scope_flags(parser: argparse.ArgumentParser) -> None:
    group = parser.add_mutually_exclusive_group(required=False)
    group.add_argument("--change", help="Target active or archived/durable change name.")
    group.add_argument("--session", help="Target outside-of-change session ID.")
    group.add_argument("--general", action="store_true", help="Target standalone general scope.")
    group.add_argument("--all", action="store_true", help="Target all discovered decision scopes.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="decisions.py",
        description="Portable, schema-independent OpenSpec decision tracking CLI.",
    )
    add_common_flags(parser, suppress_defaults=False)

    subparsers = parser.add_subparsers(dest="command", required=True)

    # add
    p_add = subparsers.add_parser("add", help="Record a new decision.")
    add_common_flags(p_add, suppress_defaults=True)
    add_single_scope_flags(p_add)
    p_add.add_argument("--title", required=True, help="Concise decision title (single line).")
    p_add.add_argument("--mode", required=True, choices=VALID_MODES, help="attended or unattended.")
    p_add.add_argument("--actor", required=True, choices=VALID_ACTORS, help="human, agent, or joint.")
    p_add.add_argument("--stage", required=True, choices=VALID_STAGES, help="Workflow stage.")
    p_add.add_argument("--status", default="active", choices=VALID_STATUSES, help="Decision status.")
    p_add.add_argument("--choice", required=True, help="What was chosen.")
    p_add.add_argument("--why", required=True, help="Why this choice was made.")
    p_add.add_argument("--alternatives", default=None, help="Alternatives considered.")
    p_add.add_argument("--impact", default=None, help="Expected impact or follow-up.")
    p_add.add_argument("--supersedes", default=None, help="Existing decision ID superseded by this decision.")
    p_add.add_argument("--tags", action="append", default=None, help="Comma-separated tags (repeatable).")
    p_add.add_argument(
        "--validate",
        action="store_true",
        help="Run strict in-process scope validation immediately after recording.",
    )

    # get
    p_get = subparsers.add_parser("get", help="Read a single decision by ID.")
    add_common_flags(p_get, suppress_defaults=True)
    add_single_scope_flags(p_get)
    p_get.add_argument("decision_id", nargs="?", help="Decision ID (e.g., D-001).")
    p_get.add_argument("--id", dest="id_opt", default=None, help="Decision ID (e.g., D-001).")

    # list
    p_list = subparsers.add_parser("list", help="List decisions with optional filters.")
    add_common_flags(p_list, suppress_defaults=True)
    add_multi_scope_flags(p_list)
    p_list.add_argument("--mode", choices=VALID_MODES, default=None)
    p_list.add_argument("--actor", choices=VALID_ACTORS, default=None)
    p_list.add_argument("--stage", choices=VALID_STAGES, default=None)
    list_status_group = p_list.add_mutually_exclusive_group()
    list_status_group.add_argument("--status", choices=VALID_STATUSES, default=None)
    list_status_group.add_argument(
        "--active-only",
        action="store_true",
        help="Show only active decisions (shorthand for --status active).",
    )
    p_list.add_argument("--tag", default=None)
    p_list.add_argument(
        "--compact",
        action="store_true",
        help="Render compact 1-line entries (ID (stage) Title).",
    )
    p_list.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Cap rendered decisions to the first K items.",
    )

    # update
    p_update = subparsers.add_parser("update", help="Update an existing decision.")
    add_common_flags(p_update, suppress_defaults=True)
    add_single_scope_flags(p_update)
    p_update.add_argument("decision_id", nargs="?", help="Decision ID (e.g., D-001).")
    p_update.add_argument("--id", dest="id_opt", default=None, help="Decision ID (e.g., D-001).")
    p_update.add_argument("--title", default=None)
    p_update.add_argument("--mode", choices=VALID_MODES, default=None)
    p_update.add_argument("--actor", choices=VALID_ACTORS, default=None)
    p_update.add_argument("--stage", choices=VALID_STAGES, default=None)
    p_update.add_argument("--status", choices=VALID_STATUSES, default=None)
    p_update.add_argument("--choice", default=None)
    p_update.add_argument("--why", default=None)
    p_update.add_argument("--alternatives", default=None)
    p_update.add_argument("--clear-alternatives", action="store_true")
    p_update.add_argument("--impact", default=None)
    p_update.add_argument("--clear-impact", action="store_true")
    p_update.add_argument("--supersedes", default=None)
    p_update.add_argument("--clear-supersedes", action="store_true")
    p_update.add_argument("--tags", action="append", default=None)
    p_update.add_argument("--clear-tags", action="store_true")

    # delete
    p_delete = subparsers.add_parser("delete", help="Delete a decision by ID.")
    add_common_flags(p_delete, suppress_defaults=True)
    add_single_scope_flags(p_delete)
    p_delete.add_argument("decision_id", nargs="?", help="Decision ID (e.g., D-001).")
    p_delete.add_argument("--id", dest="id_opt", default=None, help="Decision ID (e.g., D-001).")
    p_delete.add_argument(
        "--force",
        action="store_true",
        help="Delete even if referenced by another decision's supersedes field.",
    )

    # validate
    p_validate = subparsers.add_parser("validate", help="Validate decision records and INDEX.md.")
    add_common_flags(p_validate, suppress_defaults=True)
    add_multi_scope_flags(p_validate)
    p_validate.add_argument(
        "--strict",
        action="store_true",
        help="Enforce strict validation including INDEX.md freshness and unexpected files.",
    )

    # promote
    p_promote = subparsers.add_parser(
        "promote", help="Promote session decisions into a change or general scope."
    )
    add_common_flags(p_promote, suppress_defaults=True)
    p_promote.add_argument("--from-session", required=True, help="Source session ID.")
    target_group = p_promote.add_mutually_exclusive_group(required=True)
    target_group.add_argument("--to-change", help="Destination change name.")
    target_group.add_argument("--to-general", action="store_true", help="Promote into _general scope.")
    select_group = p_promote.add_mutually_exclusive_group(required=True)
    select_group.add_argument(
        "--all", dest="promote_all", action="store_true", help="Promote all session decisions."
    )
    select_group.add_argument(
        "--ids",
        action="append",
        default=None,
        help="Comma-separated decision IDs to promote (repeatable).",
    )
    p_promote.add_argument(
        "--keep-session",
        action="store_true",
        help="Keep promoted decisions in the source session instead of removing them.",
    )

    # sync
    p_sync = subparsers.add_parser(
        "sync", help="Sync staged or archived change decisions into openspec/decisions/<change>/."
    )
    add_common_flags(p_sync, suppress_defaults=True)
    p_sync.add_argument("--change", required=True, help="Target change name.")
    p_sync.add_argument(
        "--from-archived",
        default=None,
        help="Explicit path to an archived change directory or its decisions/ folder.",
    )

    # summary
    p_summary = subparsers.add_parser(
        "summary", help="Render a Markdown or JSON digest of decisions."
    )
    add_common_flags(p_summary, suppress_defaults=True)
    add_multi_scope_flags(p_summary)
    p_summary.add_argument("--mode", choices=VALID_MODES, default=None)
    p_summary.add_argument("--actor", choices=VALID_ACTORS, default=None)
    p_summary.add_argument("--stage", choices=VALID_STAGES, default=None)
    summary_status_group = p_summary.add_mutually_exclusive_group()
    summary_status_group.add_argument("--status", choices=VALID_STATUSES, default=None)
    summary_status_group.add_argument(
        "--active-only",
        action="store_true",
        help="Show only active decisions (shorthand for --status active).",
    )
    p_summary.add_argument("--tag", default=None)
    p_summary.add_argument(
        "--markdown",
        action="store_true",
        help="Render concise Markdown digest (default unless --json is passed).",
    )
    summary_verbosity_group = p_summary.add_mutually_exclusive_group()
    summary_verbosity_group.add_argument(
        "--compact",
        action="store_true",
        help="Force compact 1-line bullets (omits rationale).",
    )
    summary_verbosity_group.add_argument(
        "--full",
        action="store_true",
        help="Force full 1-line bullets with rationale even when N > 10.",
    )
    p_summary.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Cap rendered decisions to the first K items.",
    )
    p_summary.add_argument(
        "--validate",
        action="store_true",
        help="Strictly validate target scope(s) in-process before rendering summary.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    as_json = bool(getattr(args, "as_json", False))
    try:
        openspec_dir = discover_openspec_dir(getattr(args, "openspec_dir", None))
        if args.command == "add":
            return cmd_add(args, openspec_dir, as_json)
        if args.command == "get":
            return cmd_get(args, openspec_dir, as_json)
        if args.command == "list":
            return cmd_list(args, openspec_dir, as_json)
        if args.command == "update":
            return cmd_update(args, openspec_dir, as_json)
        if args.command == "delete":
            return cmd_delete(args, openspec_dir, as_json)
        if args.command == "validate":
            return cmd_validate(args, openspec_dir, as_json)
        if args.command == "promote":
            return cmd_promote(args, openspec_dir, as_json)
        if args.command == "sync":
            return cmd_sync(args, openspec_dir, as_json)
        if args.command == "summary":
            return cmd_summary(args, openspec_dir, as_json)
        raise DecisionError(f"Unknown command: {args.command}")
    except DecisionError as exc:
        if as_json:
            print(json.dumps({"error": str(exc)}, indent=2), file=sys.stderr)
        else:
            print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
