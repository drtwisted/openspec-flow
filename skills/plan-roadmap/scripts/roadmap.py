#!/usr/bin/env python3
"""Portable, zero-dependency OpenSpec Tier 0 product roadmap CLI."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any

SCHEMA_VERSION = 1

VALID_MILESTONE_STATUSES = ("planned", "active", "done", "parked")
VALID_EPIC_STATUSES = ("untouched", "active", "done", "parked")
VALID_PARKING_ACTIONS = ("park", "unpark")

MILESTONE_ID_RE = re.compile(r"^M-(\d{3,})$")
EPIC_ID_RE = re.compile(r"^RE-(\d{3,})$")
SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
ARCHIVE_DIR_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-(.+)$")
ISO_UTC_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)$"
)
PLAIN_YAML_TOKEN_RE = re.compile(r"^[A-Za-z0-9_-]+$")
YAML_RESERVED_TOKENS = frozenset(
    {"null", "true", "false", "yes", "no", "on", "off", "y", "n", "~"}
)

TOP_LEVEL_KEYS = (
    "version",
    "project",
    "vision",
    "non_goals",
    "updated_at",
    "milestones",
    "epics",
    "parking_log",
)
ALLOWED_TOP_KEYS = frozenset(TOP_LEVEL_KEYS)

MILESTONE_KEYS = (
    "id",
    "title",
    "status",
    "summary",
    "depends_on",
    "parked_reason",
    "parked_at",
)
ALLOWED_MILESTONE_KEYS = frozenset(MILESTONE_KEYS)

EPIC_KEYS = (
    "id",
    "title",
    "milestone",
    "status",
    "summary",
    "change",
    "depends_on",
    "from_milestone",
    "parked_reason",
    "parked_at",
)
ALLOWED_EPIC_KEYS = frozenset(EPIC_KEYS)

PARKING_LOG_KEYS = (
    "id",
    "action",
    "at",
    "reason",
    "from_milestone",
    "to_milestone",
    "to_status",
)
ALLOWED_PARKING_LOG_KEYS = frozenset(PARKING_LOG_KEYS)

_DOUBLE_QUOTE_ESCAPES = {
    "\\": "\\",
    '"': '"',
    "'": "'",
    "/": "/",
    "b": "\b",
    "f": "\f",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}


class RoadmapError(Exception):
    """Domain or CLI usage error with a user-facing message."""


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def is_valid_iso_utc(value: Any) -> bool:
    if not isinstance(value, str) or not ISO_UTC_RE.match(value):
        return False
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return False
    return parsed.tzinfo is not None


def normalize_milestone_id(raw_id: str) -> str:
    cleaned = raw_id.strip().upper()
    if not MILESTONE_ID_RE.match(cleaned):
        raise RoadmapError(
            f"Invalid milestone ID '{raw_id}'; expected format M-NNN (e.g., M-001)."
        )
    return cleaned


def normalize_epic_id(raw_id: str) -> str:
    cleaned = raw_id.strip().upper()
    if not EPIC_ID_RE.match(cleaned):
        raise RoadmapError(
            f"Invalid epic ID '{raw_id}'; expected format RE-NNN (e.g., RE-001)."
        )
    return cleaned


def milestone_id_number(milestone_id: str) -> int:
    match = MILESTONE_ID_RE.match(milestone_id)
    if not match:
        raise RoadmapError(f"Invalid milestone ID '{milestone_id}'.")
    return int(match.group(1))


def epic_id_number(epic_id: str) -> int:
    match = EPIC_ID_RE.match(epic_id)
    if not match:
        raise RoadmapError(f"Invalid epic ID '{epic_id}'.")
    return int(match.group(1))


def validate_safe_slug(value: str, label: str = "change slug") -> str:
    cleaned = value.strip()
    if (
        not cleaned
        or ".." in cleaned
        or "/" in cleaned
        or "\\" in cleaned
        or not SAFE_NAME_RE.match(cleaned)
    ):
        raise RoadmapError(
            f"Invalid {label} '{value}': must match {SAFE_NAME_RE.pattern} without path separators."
        )
    return cleaned


def validate_non_empty_text(value: str, field_name: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise RoadmapError(f"Field '{field_name}' must not be empty.")
    return cleaned


def parse_id_list(
    raw_values: list[str] | None, normalizer: Any
) -> list[str]:
    if not raw_values:
        return []
    result: list[str] = []
    seen: set[str] = set()
    for chunk in raw_values:
        for part in chunk.split(","):
            token = part.strip()
            if not token:
                continue
            norm = normalizer(token)
            if norm not in seen:
                seen.add(norm)
                result.append(norm)
    return result


def discover_openspec_dir(
    explicit: str | None = None, start_dir: Path | None = None
) -> Path:
    if explicit is not None:
        candidate = Path(explicit).expanduser().resolve()
        if not candidate.exists():
            raise RoadmapError(f"OpenSpec directory does not exist: {candidate}")
        if not candidate.is_dir():
            raise RoadmapError(f"OpenSpec path is not a directory: {candidate}")
        nested = candidate / "openspec"
        if nested.is_dir():
            return nested
        return candidate

    cwd = (start_dir or Path.cwd()).resolve()
    for directory in (cwd, *cwd.parents):
        nested = directory / "openspec"
        if nested.is_dir():
            return nested
    raise RoadmapError(
        f"Could not discover an 'openspec/' directory upward from {cwd}. "
        "Pass --openspec-dir to specify one explicitly."
    )


def roadmap_paths(openspec_dir: Path) -> tuple[Path, Path]:
    roadmap_dir = openspec_dir / "roadmap"
    return roadmap_dir / "roadmap.yaml", roadmap_dir / "ROADMAP.md"


def format_display_path(path: Path, openspec_dir: Path) -> str:
    repo_root = openspec_dir.parent
    try:
        return path.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        return str(path)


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


# ---------------------------------------------------------------------------
# Minimal Zero-Dependency Stdlib YAML Engine (2-space canonical subset)
# ---------------------------------------------------------------------------


def _escape_double_quoted(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\b", "\\b")
        .replace("\f", "\\f")
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )


def _format_yaml_scalar(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    text = str(value)
    if (
        text
        and PLAIN_YAML_TOKEN_RE.match(text)
        and text.lower() not in YAML_RESERVED_TOKENS
        and not re.fullmatch(r"-?[0-9]+", text)
    ):
        return text
    return f'"{_escape_double_quoted(text)}"'


def render_roadmap_yaml(data: dict[str, Any]) -> str:
    """Deterministically serialize a roadmap dict into canonical 2-space YAML."""
    lines: list[str] = [
        f"version: {_format_yaml_scalar(data.get('version', SCHEMA_VERSION))}",
        f"project: {_format_yaml_scalar(data.get('project', ''))}",
        f"vision: {_format_yaml_scalar(data.get('vision', ''))}",
    ]

    non_goals = data.get("non_goals", [])
    if not non_goals:
        lines.append("non_goals: []")
    else:
        lines.append("non_goals:")
        for item in non_goals:
            lines.append(f"  - {_format_yaml_scalar(item)}")

    lines.append(f"updated_at: {_format_yaml_scalar(data.get('updated_at', ''))}")

    def emit_dict_list(section_key: str, records: list[dict[str, Any]], key_order: tuple[str, ...]) -> None:
        if not records:
            lines.append(f"{section_key}: []")
            return
        lines.append(f"{section_key}:")
        for rec in records:
            ordered_keys = [k for k in key_order if k in rec] + [
                k for k in rec.keys() if k not in key_order
            ]
            for idx, key in enumerate(ordered_keys):
                prefix = "  - " if idx == 0 else "    "
                val = rec[key]
                if isinstance(val, list):
                    if not val:
                        lines.append(f"{prefix}{key}: []")
                    else:
                        lines.append(f"{prefix}{key}:")
                        for elem in val:
                            lines.append(f"      - {_format_yaml_scalar(elem)}")
                else:
                    lines.append(f"{prefix}{key}: {_format_yaml_scalar(val)}")

    emit_dict_list("milestones", data.get("milestones", []), MILESTONE_KEYS)
    emit_dict_list("epics", data.get("epics", []), EPIC_KEYS)
    emit_dict_list("parking_log", data.get("parking_log", []), PARKING_LOG_KEYS)

    return "\n".join(lines) + "\n"


def _strip_comment_and_validate_quotes(
    raw: str, source: str, line_no: int
) -> tuple[str, str | None]:
    in_single = False
    in_double = False
    escaped = False
    out: list[str] = []

    i = 0
    length = len(raw)
    while i < length:
        ch = raw[i]
        if in_double:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_double = False
        elif in_single:
            out.append(ch)
            if ch == "'":
                if i + 1 < length and raw[i + 1] == "'":
                    out.append("'")
                    i += 1
                else:
                    in_single = False
        else:
            if ch == "#":
                if i == 0 or raw[i - 1].isspace():
                    break
                out.append(ch)
            elif ch == '"':
                in_double = True
                out.append(ch)
            elif ch == "'":
                in_single = True
                out.append(ch)
            else:
                out.append(ch)
        i += 1

    if in_double or in_single:
        return "", f"{source}:{line_no}: Unclosed quote on line"
    return "".join(out).rstrip(), None


def _parse_double_quoted(raw: str, source: str, line_no: int) -> tuple[str, str | None]:
    if len(raw) < 2 or raw[0] != '"' or raw[-1] != '"':
        return "", f"{source}:{line_no}: Malformed double-quoted string"
    chars: list[str] = []
    i = 1
    end = len(raw) - 1
    while i < end:
        ch = raw[i]
        if ch == "\\":
            i += 1
            if i >= end:
                return "", f"{source}:{line_no}: Dangling escape in double-quoted string"
            esc = raw[i]
            if esc in _DOUBLE_QUOTE_ESCAPES:
                chars.append(_DOUBLE_QUOTE_ESCAPES[esc])
            else:
                return "", f"{source}:{line_no}: Unsupported escape '\\{esc}' in double-quoted string"
        else:
            chars.append(ch)
        i += 1
    return "".join(chars), None


def _parse_single_quoted(raw: str, source: str, line_no: int) -> tuple[str, str | None]:
    if len(raw) < 2 or raw[0] != "'" or raw[-1] != "'":
        return "", f"{source}:{line_no}: Malformed single-quoted string"
    return raw[1:-1].replace("''", "'"), None


def _consume_quoted_token(
    raw: str, start: int, source: str, line_no: int
) -> tuple[str, int, str | None]:
    quote = raw[start]
    i = start + 1
    length = len(raw)
    if quote == '"':
        escaped = False
        while i < length:
            ch = raw[i]
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                val, err = _parse_double_quoted(raw[start : i + 1], source, line_no)
                return val, i + 1, err
            i += 1
        return "", length, f"{source}:{line_no}: Unclosed double quote"

    while i < length:
        if raw[i] == "'":
            if i + 1 < length and raw[i + 1] == "'":
                i += 2
                continue
            val, err = _parse_single_quoted(raw[start : i + 1], source, line_no)
            return val, i + 1, err
        i += 1
    return "", length, f"{source}:{line_no}: Unclosed single quote"


def _parse_scalar(raw: str, source: str, line_no: int) -> tuple[Any, str | None]:
    token = raw.strip()
    if not token:
        return None, f"{source}:{line_no}: Empty scalar value"

    if token[0] in ('"', "'"):
        val, next_idx, err = _consume_quoted_token(token, 0, source, line_no)
        if err:
            return None, err
        if token[next_idx:].strip():
            return None, f"{source}:{line_no}: Unexpected trailing characters after quoted string"
        return val, None

    if token.startswith(("&", "*")):
        return None, f"{source}:{line_no}: YAML anchors and aliases ('&'/'*') are not supported"
    if token.startswith("!"):
        return None, f"{source}:{line_no}: YAML tags ('!') are not supported"
    if token.startswith("{"):
        return None, f"{source}:{line_no}: Inline mappings '{{...}}' are not supported; use 2-space blocks"
    if '"' in token or "'" in token:
        return None, f"{source}:{line_no}: Unexpected quote inside unquoted scalar"

    if token in ("null", "~"):
        return None, None
    if token == "true":
        return True, None
    if token == "false":
        return False, None
    if re.fullmatch(r"-?[0-9]+", token):
        return int(token), None
    return token, None


def _parse_inline_list(raw: str, source: str, line_no: int) -> tuple[list[Any], str | None]:
    text = raw.strip()
    if not text.startswith("["):
        return [], f"{source}:{line_no}: Expected '[' to start inline list"

    items: list[Any] = []
    i = 1
    length = len(text)

    while i < length and text[i].isspace():
        i += 1
    if i < length and text[i] == "]":
        if text[i + 1 :].strip():
            return [], f"{source}:{line_no}: Unexpected trailing characters after inline list"
        return [], None

    expect_item = True
    while i < length:
        while i < length and text[i].isspace():
            i += 1
        if i >= length:
            return [], f"{source}:{line_no}: Unclosed inline list '['"

        if expect_item:
            ch = text[i]
            if ch in (",", "]"):
                return [], f"{source}:{line_no}: Empty element in inline list"
            if ch in ('"', "'"):
                val, next_idx, err = _consume_quoted_token(text, i, source, line_no)
                if err:
                    return [], err
                items.append(val)
                i = next_idx
            else:
                start = i
                while i < length and text[i] not in (",", "]"):
                    if text[i] in ('"', "'"):
                        return [], f"{source}:{line_no}: Unexpected quote in unquoted inline list item"
                    i += 1
                piece = text[start:i].strip()
                if not piece:
                    return [], f"{source}:{line_no}: Empty element in inline list"
                val, err = _parse_scalar(piece, source, line_no)
                if err:
                    return [], err
                items.append(val)
            expect_item = False
        else:
            if text[i] == ",":
                i += 1
                expect_item = True
            elif text[i] == "]":
                if text[i + 1 :].strip():
                    return [], f"{source}:{line_no}: Unexpected trailing characters after inline list"
                return items, None
            else:
                return [], f"{source}:{line_no}: Expected ',' or ']' in inline list"

    return [], f"{source}:{line_no}: Unclosed inline list '['"


def _split_mapping_entry(
    content: str, source: str, line_no: int
) -> tuple[str, str, str | None]:
    if content.startswith('"') or content.startswith("'"):
        key, idx, err = _consume_quoted_token(content, 0, source, line_no)
        if err:
            return "", "", err
        rest = content[idx:].lstrip()
        if not rest.startswith(":"):
            return "", "", f"{source}:{line_no}: Expected ':' after mapping key"
        after_colon = rest[1:]
        if after_colon and not after_colon[0].isspace():
            return "", "", f"{source}:{line_no}: Expected whitespace after ':'"
        return key, after_colon.strip(), None

    colon_idx = content.find(":")
    if colon_idx == -1:
        return "", "", f"{source}:{line_no}: Expected 'key: value' mapping entry"
    key = content[:colon_idx].strip()
    after_colon = content[colon_idx + 1 :]
    if after_colon and not after_colon[0].isspace():
        return "", "", f"{source}:{line_no}: Expected whitespace after ':' in '{key}:'"
    if not key:
        return "", "", f"{source}:{line_no}: Empty mapping key"
    if key == "<<":
        return "", "", f"{source}:{line_no}: YAML merge keys ('<<') are not supported"
    if key.startswith(("&", "*")):
        return "", "", f"{source}:{line_no}: YAML anchors and aliases ('&'/'*') are not supported"
    return key, after_colon.strip(), None


def _looks_like_mapping_entry(content: str) -> bool:
    if not content:
        return False
    if content[0] in ('"', "'"):
        quote = content[0]
        i = 1
        escaped = False
        while i < len(content):
            ch = content[i]
            if quote == '"':
                if escaped:
                    escaped = False
                elif ch == "\\":
                    escaped = True
                elif ch == '"':
                    rest = content[i + 1 :].lstrip()
                    return rest.startswith(":") and (len(rest) == 1 or rest[1].isspace())
            else:
                if ch == "'":
                    if i + 1 < len(content) and content[i + 1] == "'":
                        i += 2
                        continue
                    rest = content[i + 1 :].lstrip()
                    return rest.startswith(":") and (len(rest) == 1 or rest[1].isspace())
            i += 1
        return False
    colon_idx = content.find(":")
    if colon_idx <= 0:
        return False
    after = content[colon_idx + 1 :]
    return not after or after[0].isspace()


def parse_roadmap_yaml(
    text: str, source: str = "<memory>"
) -> tuple[dict[str, Any], list[str]]:
    """Parse canonical 2-space roadmap.yaml with exact `file:line` error diagnostics."""
    errors: list[str] = []
    root: dict[str, Any] = {}

    # Parser state for shallow roadmap.yaml structure:
    # - top-level mapping (indent 0)
    # - top-level list of scalars (indent 2, `- <scalar>`) or list of flat dicts (indent 2, `- k: v`, fields at indent 4)
    # - nested scalar list inside a dict item (indent 6, `- <scalar>`)
    current_top_list_key: str | None = None
    current_item: dict[str, Any] | None = None
    current_item_list_key: str | None = None

    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        if "\t" in raw_line:
            errors.append(
                f"{source}:{line_no}: Tab characters are not allowed; use 2-space indentation"
            )
            continue

        stripped, quote_err = _strip_comment_and_validate_quotes(raw_line, source, line_no)
        if quote_err:
            errors.append(quote_err)
            continue

        if not stripped.strip():
            continue

        indent = len(stripped) - len(stripped.lstrip(" "))
        content = stripped[indent:]

        if content in ("---", "..."):
            errors.append(
                f"{source}:{line_no}: YAML document markers ('{content}') are not supported"
            )
            continue

        if indent % 2 != 0:
            errors.append(
                f"{source}:{line_no}: Invalid indentation ({indent} spaces; expected multiple of 2)"
            )
            continue

        is_list_item = content == "-" or content.startswith("- ")

        if indent == 0:
            current_top_list_key = None
            current_item = None
            current_item_list_key = None
            if is_list_item:
                errors.append(
                    f"{source}:{line_no}: Unexpected top-level list item; expected mapping key"
                )
                continue
            key, raw_val, map_err = _split_mapping_entry(content, source, line_no)
            if map_err:
                errors.append(map_err)
                continue
            if key in root:
                errors.append(f"{source}:{line_no}: Duplicate top-level key '{key}'")
                continue
            if raw_val == "":
                root[key] = []
                current_top_list_key = key
            elif raw_val.startswith("["):
                items, list_err = _parse_inline_list(raw_val, source, line_no)
                if list_err:
                    errors.append(list_err)
                    continue
                root[key] = items
            else:
                val, val_err = _parse_scalar(raw_val, source, line_no)
                if val_err:
                    errors.append(val_err)
                    continue
                root[key] = val
            continue

        if indent == 2:
            current_item_list_key = None
            if current_top_list_key is None or not isinstance(root.get(current_top_list_key), list):
                errors.append(
                    f"{source}:{line_no}: Unexpected indentation (2 spaces) without a parent block list"
                )
                continue
            if not is_list_item:
                errors.append(
                    f"{source}:{line_no}: Expected list item '- ...' under '{current_top_list_key}'"
                )
                continue
            rest = content[1:].strip()
            if not rest:
                new_item: dict[str, Any] = {}
                root[current_top_list_key].append(new_item)
                current_item = new_item
                continue
            if _looks_like_mapping_entry(rest):
                key, raw_val, map_err = _split_mapping_entry(rest, source, line_no)
                if map_err:
                    errors.append(map_err)
                    continue
                new_item = {}
                root[current_top_list_key].append(new_item)
                current_item = new_item
                if raw_val == "":
                    new_item[key] = []
                    current_item_list_key = key
                elif raw_val.startswith("["):
                    items, list_err = _parse_inline_list(raw_val, source, line_no)
                    if list_err:
                        errors.append(list_err)
                        continue
                    new_item[key] = items
                else:
                    val, val_err = _parse_scalar(raw_val, source, line_no)
                    if val_err:
                        errors.append(val_err)
                        continue
                    new_item[key] = val
            else:
                val, val_err = _parse_scalar(rest, source, line_no)
                if val_err:
                    errors.append(val_err)
                    continue
                root[current_top_list_key].append(val)
                current_item = None
            continue

        if indent == 4:
            current_item_list_key = None
            if current_item is None:
                errors.append(
                    f"{source}:{line_no}: Unexpected indentation (4 spaces) outside a list-item mapping"
                )
                continue
            if is_list_item:
                errors.append(
                    f"{source}:{line_no}: Unexpected list item at indent 4; expected mapping field"
                )
                continue
            key, raw_val, map_err = _split_mapping_entry(content, source, line_no)
            if map_err:
                errors.append(map_err)
                continue
            if key in current_item:
                errors.append(f"{source}:{line_no}: Duplicate key '{key}' in list item")
                continue
            if raw_val == "":
                current_item[key] = []
                current_item_list_key = key
            elif raw_val.startswith("["):
                items, list_err = _parse_inline_list(raw_val, source, line_no)
                if list_err:
                    errors.append(list_err)
                    continue
                current_item[key] = items
            else:
                val, val_err = _parse_scalar(raw_val, source, line_no)
                if val_err:
                    errors.append(val_err)
                    continue
                current_item[key] = val
            continue

        if indent == 6:
            if (
                current_item is None
                or current_item_list_key is None
                or not isinstance(current_item.get(current_item_list_key), list)
            ):
                errors.append(
                    f"{source}:{line_no}: Unexpected indentation (6 spaces) without a parent nested list key"
                )
                continue
            if not is_list_item:
                errors.append(
                    f"{source}:{line_no}: Expected list item '- <value>' under '{current_item_list_key}'"
                )
                continue
            rest = content[1:].strip()
            if not rest:
                errors.append(f"{source}:{line_no}: Empty nested list item")
                continue
            val, val_err = _parse_scalar(rest, source, line_no)
            if val_err:
                errors.append(val_err)
                continue
            current_item[current_item_list_key].append(val)
            continue

        errors.append(
            f"{source}:{line_no}: Unsupported indentation depth ({indent} spaces; maximum is 6)"
        )

    return root, errors


def load_roadmap(openspec_dir: Path) -> dict[str, Any]:
    yaml_path, _ = roadmap_paths(openspec_dir)
    if not yaml_path.is_file():
        raise RoadmapError(
            f"Roadmap file not found at {yaml_path}. Run 'roadmap.py init' first."
        )
    try:
        text = yaml_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise RoadmapError(f"Failed to read {yaml_path}: {exc}") from exc
    data, parse_errors = parse_roadmap_yaml(text, source=str(yaml_path))
    if parse_errors:
        raise RoadmapError(
            "Failed to parse roadmap.yaml:\n- " + "\n- ".join(parse_errors)
        )
    return data


# ---------------------------------------------------------------------------
# Deterministic ROADMAP.md Renderer
# ---------------------------------------------------------------------------


def escape_markdown_cell(text: Any) -> str:
    if text is None:
        return "—"
    cleaned = str(text).replace("\r\n", " ").replace("\r", " ").replace("\n", " ")
    cleaned = cleaned.replace("|", "\\|").strip()
    return cleaned if cleaned else "—"


def format_status_badge(status: str) -> str:
    return f"`{status}`"


def render_roadmap_md(data: dict[str, Any]) -> str:
    """Pure, deterministic renderer from canonical roadmap dict to ROADMAP.md."""
    project = str(data.get("project", "")).strip()
    vision = str(data.get("vision", "")).strip()
    non_goals = list(data.get("non_goals", []))
    updated_at = str(data.get("updated_at", "")).strip()
    milestones: list[dict[str, Any]] = list(data.get("milestones", []))
    epics: list[dict[str, Any]] = list(data.get("epics", []))
    parking_log: list[dict[str, Any]] = list(data.get("parking_log", []))

    epics_by_milestone: dict[str, list[dict[str, Any]]] = {}
    for epic in epics:
        m_id = epic.get("milestone")
        if isinstance(m_id, str):
            epics_by_milestone.setdefault(m_id, []).append(epic)

    lines: list[str] = [
        "<!-- Auto-generated by roadmap.py from openspec/roadmap/roadmap.yaml. Do not edit manually. -->",
        f"# {project} Roadmap",
        "",
        f"_Updated: `{updated_at}`_",
        "",
        "## Vision & Non-Goals",
        "",
        vision,
        "",
        "### Non-Goals",
        "",
    ]

    if non_goals:
        for item in non_goals:
            lines.append(f"- {str(item).strip()}")
    else:
        lines.append("_None._")

    lines.extend(["", "## Milestone Summary", ""])

    if not milestones:
        lines.append("_No milestones defined._")
    else:
        lines.extend(
            [
                "| ID | Title | Status | Epics | Depends On | Summary |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
        )
        for m in milestones:
            m_id = str(m.get("id", ""))
            m_epics = epics_by_milestone.get(m_id, [])
            done_count = sum(1 for e in m_epics if e.get("status") == "done")
            total_count = len(m_epics)
            deps = m.get("depends_on") or []
            deps_cell = ", ".join(f"`{d}`" for d in deps) if deps else "—"
            lines.append(
                f"| `{m_id}` | {escape_markdown_cell(m.get('title'))} | "
                f"{format_status_badge(str(m.get('status', '')))} | "
                f"{done_count}/{total_count} done | {deps_cell} | "
                f"{escape_markdown_cell(m.get('summary'))} |"
            )

    active_milestones = [m for m in milestones if m.get("status") != "parked"]
    if active_milestones:
        lines.extend(["", "## Milestones"])
        for m in active_milestones:
            m_id = str(m.get("id", ""))
            m_title = str(m.get("title", "")).strip()
            m_status = str(m.get("status", ""))
            m_summary = str(m.get("summary", "")).strip()
            m_deps = m.get("depends_on") or []
            lines.extend(["", f"### {m_id}: {m_title} ({format_status_badge(m_status)})", ""])
            if m_summary:
                lines.append(m_summary)
                lines.append("")
            if m_deps:
                deps_str = ", ".join(f"`{d}`" for d in m_deps)
                lines.append(f"_Depends on: {deps_str}_")
                lines.append("")
            m_epics = epics_by_milestone.get(m_id, [])
            if not m_epics:
                lines.append("_No epics assigned._")
            else:
                lines.extend(
                    [
                        "| ID | Title | Status | OpenSpec Change | Depends On |",
                        "| --- | --- | --- | --- | --- |",
                    ]
                )
                for e in m_epics:
                    e_id = str(e.get("id", ""))
                    e_change = e.get("change")
                    change_cell = f"`{e_change}`" if e_change else "—"
                    e_deps = e.get("depends_on") or []
                    e_deps_cell = ", ".join(f"`{d}`" for d in e_deps) if e_deps else "—"
                    lines.append(
                        f"| `{e_id}` | {escape_markdown_cell(e.get('title'))} | "
                        f"{format_status_badge(str(e.get('status', '')))} | "
                        f"{change_cell} | {e_deps_cell} |"
                    )

    lines.extend(["", "## Parking Lot", ""])
    parked_rows: list[tuple[str, str, str, str, str, str]] = []
    for m in milestones:
        if m.get("status") == "parked":
            parked_rows.append(
                (
                    f"`{m.get('id', '')}`",
                    "milestone",
                    escape_markdown_cell(m.get("title")),
                    "—",
                    f"`{m.get('parked_at')}`" if m.get("parked_at") else "—",
                    escape_markdown_cell(m.get("parked_reason")),
                )
            )
    for e in epics:
        if e.get("status") == "parked":
            from_m = e.get("from_milestone")
            parked_rows.append(
                (
                    f"`{e.get('id', '')}`",
                    "epic",
                    escape_markdown_cell(e.get("title")),
                    f"`{from_m}`" if from_m else "—",
                    f"`{e.get('parked_at')}`" if e.get("parked_at") else "—",
                    escape_markdown_cell(e.get("parked_reason")),
                )
            )

    if not parked_rows:
        lines.append("_No parked items._")
    else:
        lines.extend(
            [
                "| ID | Type | Title | From | Parked At | Reason |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
        )
        for row in parked_rows:
            lines.append(f"| {row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]} | {row[5]} |")

    lines.extend(["", "## Parking Log", ""])
    if not parking_log:
        lines.append("_No parking history._")
    else:
        lines.extend(
            [
                "| At | Action | ID | From | To | Status | Reason |",
                "| --- | --- | --- | --- | --- | --- | --- |",
            ]
        )
        for entry in parking_log:
            at_val = entry.get("at")
            from_m = entry.get("from_milestone")
            to_m = entry.get("to_milestone")
            lines.append(
                f"| `{at_val}` | `{entry.get('action', '')}` | `{entry.get('id', '')}` | "
                f"{f'`{from_m}`' if from_m else '—'} | "
                f"{f'`{to_m}`' if to_m else '—'} | "
                f"{format_status_badge(str(entry.get('to_status', '')))} | "
                f"{escape_markdown_cell(entry.get('reason'))} |"
            )

    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Validation Engine (Schema, State Machine, DAG Cycles, Interlinks, Freshness)
# ---------------------------------------------------------------------------


def _detect_cycles(graph: dict[str, list[str]]) -> list[list[str]]:
    """Deterministic DFS cycle detector returning each distinct cycle path."""
    state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=visited
    path: list[str] = []
    cycles: list[list[str]] = []
    seen_cycles: set[tuple[str, ...]] = set()

    def dfs(node: str) -> None:
        state[node] = 1
        path.append(node)
        for dep in graph.get(node, []):
            if dep not in graph:
                continue
            dep_state = state.get(dep, 0)
            if dep_state == 1:
                idx = path.index(dep)
                cycle = path[idx:] + [dep]
                # Canonicalize cycle rotation to avoid duplicate reports
                core = cycle[:-1]
                min_pos = core.index(min(core))
                canonical = tuple(core[min_pos:] + core[:min_pos])
                if canonical not in seen_cycles:
                    seen_cycles.add(canonical)
                    cycles.append(cycle)
            elif dep_state == 0:
                dfs(dep)
        path.pop()
        state[node] = 2

    for node in graph:
        if state.get(node, 0) == 0:
            dfs(node)
    return cycles


def validate_roadmap_data(
    data: dict[str, Any],
    openspec_dir: Path | None = None,
    *,
    strict: bool = False,
    check_filesystem: bool = True,
) -> dict[str, Any]:
    """Validate roadmap structure, invariants, cycles, interlinks, and ROADMAP.md freshness."""
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(data, dict):
        return {"valid": False, "strict": strict, "errors": ["Root YAML value must be a mapping."], "warnings": []}

    # Top-level keys
    for key in TOP_LEVEL_KEYS:
        if key not in data:
            errors.append(f"Missing required top-level key '{key}'.")
    for key in data:
        if key not in ALLOWED_TOP_KEYS:
            errors.append(f"Unknown top-level key '{key}'.")

    if data.get("version") != SCHEMA_VERSION or isinstance(data.get("version"), bool):
        errors.append(f"Invalid 'version': expected integer {SCHEMA_VERSION}.")
    if not isinstance(data.get("project"), str) or not data["project"].strip():
        errors.append("Field 'project' must be a non-empty string.")
    if not isinstance(data.get("vision"), str) or not data["vision"].strip():
        errors.append("Field 'vision' must be a non-empty string.")
    if not isinstance(data.get("non_goals"), list) or not all(
        isinstance(x, str) and x.strip() for x in data.get("non_goals", [])
    ):
        errors.append("Field 'non_goals' must be a list of non-empty strings.")
    if not is_valid_iso_utc(data.get("updated_at")):
        errors.append(
            f"Invalid 'updated_at': '{data.get('updated_at')}'; expected ISO-8601 UTC timestamp."
        )

    milestones_raw = data.get("milestones")
    epics_raw = data.get("epics")
    parking_log_raw = data.get("parking_log")

    if not isinstance(milestones_raw, list):
        errors.append("Field 'milestones' must be a list.")
        milestones_raw = []
    if not isinstance(epics_raw, list):
        errors.append("Field 'epics' must be a list.")
        epics_raw = []
    if not isinstance(parking_log_raw, list):
        errors.append("Field 'parking_log' must be a list.")
        parking_log_raw = []

    # Validate milestones
    milestone_by_id: dict[str, dict[str, Any]] = {}
    for idx, m in enumerate(milestones_raw):
        label = f"milestones[{idx}]"
        if not isinstance(m, dict):
            errors.append(f"{label} must be a mapping.")
            continue
        for k in MILESTONE_KEYS:
            if k not in m:
                errors.append(f"{label}: missing required key '{k}'.")
        for k in m:
            if k not in ALLOWED_MILESTONE_KEYS:
                errors.append(f"{label}: unknown key '{k}'.")
        m_id = m.get("id")
        if not isinstance(m_id, str) or not MILESTONE_ID_RE.match(m_id):
            errors.append(f"{label}: invalid milestone id '{m_id}'; expected M-NNN.")
        elif m_id in milestone_by_id:
            errors.append(f"Duplicate milestone ID '{m_id}'.")
        else:
            milestone_by_id[m_id] = m
            label = m_id

        if not isinstance(m.get("title"), str) or not m["title"].strip():
            errors.append(f"{label}: 'title' must be a non-empty string.")
        status = m.get("status")
        if status not in VALID_MILESTONE_STATUSES:
            errors.append(
                f"{label}: invalid status '{status}'; expected one of {', '.join(VALID_MILESTONE_STATUSES)}."
            )
        if not isinstance(m.get("summary"), str):
            errors.append(f"{label}: 'summary' must be a string.")
        deps = m.get("depends_on")
        if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
            errors.append(f"{label}: 'depends_on' must be a list of milestone IDs.")
        else:
            if len(set(deps)) != len(deps):
                errors.append(f"{label}: duplicate entries in 'depends_on'.")
            if isinstance(m_id, str) and m_id in deps:
                errors.append(f"{label}: milestone cannot depend on itself.")

        if status == "parked":
            if not isinstance(m.get("parked_reason"), str) or not m["parked_reason"].strip():
                errors.append(f"{label}: parked milestone requires non-empty 'parked_reason'.")
            if not is_valid_iso_utc(m.get("parked_at")):
                errors.append(f"{label}: parked milestone requires valid ISO-8601 UTC 'parked_at'.")
        elif status in VALID_MILESTONE_STATUSES:
            if m.get("parked_reason") is not None:
                errors.append(f"{label}: non-parked milestone must have 'parked_reason: null'.")
            if m.get("parked_at") is not None:
                errors.append(f"{label}: non-parked milestone must have 'parked_at: null'.")

    # Validate epics
    epic_by_id: dict[str, dict[str, Any]] = {}
    change_owner: dict[str, str] = {}
    for idx, e in enumerate(epics_raw):
        label = f"epics[{idx}]"
        if not isinstance(e, dict):
            errors.append(f"{label} must be a mapping.")
            continue
        for k in EPIC_KEYS:
            if k not in e:
                errors.append(f"{label}: missing required key '{k}'.")
        for k in e:
            if k not in ALLOWED_EPIC_KEYS:
                errors.append(f"{label}: unknown key '{k}'.")
        e_id = e.get("id")
        if not isinstance(e_id, str) or not EPIC_ID_RE.match(e_id):
            errors.append(f"{label}: invalid epic id '{e_id}'; expected RE-NNN.")
        elif e_id in epic_by_id:
            errors.append(f"Duplicate epic ID '{e_id}'.")
        else:
            epic_by_id[e_id] = e
            label = e_id

        if not isinstance(e.get("title"), str) or not e["title"].strip():
            errors.append(f"{label}: 'title' must be a non-empty string.")
        status = e.get("status")
        if status not in VALID_EPIC_STATUSES:
            errors.append(
                f"{label}: invalid status '{status}'; expected one of {', '.join(VALID_EPIC_STATUSES)}."
            )
        if not isinstance(e.get("summary"), str):
            errors.append(f"{label}: 'summary' must be a string.")

        m_ref = e.get("milestone")
        from_m = e.get("from_milestone")
        if status == "parked":
            if m_ref is not None:
                errors.append(f"{label}: parked epic must have 'milestone: null'.")
            if from_m is not None and (not isinstance(from_m, str) or from_m not in milestone_by_id):
                errors.append(f"{label}: 'from_milestone' references unknown milestone '{from_m}'.")
            if not isinstance(e.get("parked_reason"), str) or not e["parked_reason"].strip():
                errors.append(f"{label}: parked epic requires non-empty 'parked_reason'.")
            if not is_valid_iso_utc(e.get("parked_at")):
                errors.append(f"{label}: parked epic requires valid ISO-8601 UTC 'parked_at'.")
        elif status in VALID_EPIC_STATUSES:
            if not isinstance(m_ref, str) or m_ref not in milestone_by_id:
                errors.append(
                    f"{label}: non-parked epic must reference an existing milestone (got '{m_ref}')."
                )
            if from_m is not None:
                errors.append(f"{label}: non-parked epic must have 'from_milestone: null'.")
            if e.get("parked_reason") is not None:
                errors.append(f"{label}: non-parked epic must have 'parked_reason: null'.")
            if e.get("parked_at") is not None:
                errors.append(f"{label}: non-parked epic must have 'parked_at: null'.")

        change = e.get("change")
        if change is not None:
            if not isinstance(change, str) or not SAFE_NAME_RE.match(change):
                errors.append(f"{label}: invalid 'change' slug '{change}'.")
            else:
                if change in change_owner and isinstance(e_id, str):
                    errors.append(
                        f"{label}: duplicate OpenSpec change link '{change}' (already linked by {change_owner[change]})."
                    )
                elif isinstance(e_id, str):
                    change_owner[change] = e_id
        if status in ("active", "done") and not change:
            errors.append(f"{label}: epic with status '{status}' requires a non-null 'change' link.")
        if status == "untouched" and change is not None:
            errors.append(f"{label}: 'untouched' epic must have 'change: null'.")

        deps = e.get("depends_on")
        if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
            errors.append(f"{label}: 'depends_on' must be a list of epic IDs.")
        else:
            if len(set(deps)) != len(deps):
                errors.append(f"{label}: duplicate entries in 'depends_on'.")
            if isinstance(e_id, str) and e_id in deps:
                errors.append(f"{label}: epic cannot depend on itself.")

    # Cross-reference checks: milestone-vs-epic consistency
    for e_id, e in epic_by_id.items():
        m_ref = e.get("milestone")
        e_status = e.get("status")
        if isinstance(m_ref, str) and m_ref in milestone_by_id:
            m_status = milestone_by_id[m_ref].get("status")
            if m_status == "done" and e_status in ("untouched", "active"):
                errors.append(
                    f"Status mismatch: done milestone '{m_ref}' has {e_status} epic '{e_id}'."
                )
            if m_status == "parked" and e_status in ("untouched", "active"):
                errors.append(
                    f"Status mismatch: parked milestone '{m_ref}' has {e_status} epic '{e_id}'."
                )
            if m_status == "planned" and e_status == "active":
                errors.append(
                    f"Status mismatch: planned milestone '{m_ref}' has active epic '{e_id}'."
                )

    # Dependency reference & parked-dependency checks
    m_graph: dict[str, list[str]] = {}
    for m_id, m in milestone_by_id.items():
        deps = m.get("depends_on") if isinstance(m.get("depends_on"), list) else []
        valid_deps: list[str] = []
        for dep in deps:
            if dep not in milestone_by_id:
                errors.append(f"{m_id}: 'depends_on' references unknown milestone '{dep}'.")
            else:
                valid_deps.append(dep)
                if m.get("status") != "parked" and milestone_by_id[dep].get("status") == "parked":
                    msg = f"Parked dependency: milestone {m_id} -> {dep} (parked)."
                    if strict:
                        errors.append(msg)
                    else:
                        warnings.append(msg)
        m_graph[m_id] = valid_deps

    e_graph: dict[str, list[str]] = {}
    for e_id, e in epic_by_id.items():
        deps = e.get("depends_on") if isinstance(e.get("depends_on"), list) else []
        valid_deps = []
        for dep in deps:
            if dep not in epic_by_id:
                errors.append(f"{e_id}: 'depends_on' references unknown epic '{dep}'.")
            else:
                valid_deps.append(dep)
                if e.get("status") != "parked" and epic_by_id[dep].get("status") == "parked":
                    msg = f"Parked dependency: epic {e_id} -> {dep} (parked)."
                    if strict:
                        errors.append(msg)
                    else:
                        warnings.append(msg)
        e_graph[e_id] = valid_deps

    for cycle in _detect_cycles(m_graph):
        errors.append(f"Milestone dependency cycle detected: {' -> '.join(cycle)}.")
    for cycle in _detect_cycles(e_graph):
        errors.append(f"Epic dependency cycle detected: {' -> '.join(cycle)}.")

    # Validate parking_log
    for idx, entry in enumerate(parking_log_raw):
        label = f"parking_log[{idx}]"
        if not isinstance(entry, dict):
            errors.append(f"{label} must be a mapping.")
            continue
        for k in PARKING_LOG_KEYS:
            if k not in entry:
                errors.append(f"{label}: missing required key '{k}'.")
        for k in entry:
            if k not in ALLOWED_PARKING_LOG_KEYS:
                errors.append(f"{label}: unknown key '{k}'.")
        item_id = entry.get("id")
        if not isinstance(item_id, str) or (
            not MILESTONE_ID_RE.match(item_id) and not EPIC_ID_RE.match(item_id)
        ):
            errors.append(f"{label}: invalid id '{item_id}'; expected M-NNN or RE-NNN.")
        if entry.get("action") not in VALID_PARKING_ACTIONS:
            errors.append(
                f"{label}: invalid action '{entry.get('action')}'; expected park or unpark."
            )
        if not is_valid_iso_utc(entry.get("at")):
            errors.append(f"{label}: invalid 'at' timestamp '{entry.get('at')}'.")
        if not isinstance(entry.get("reason"), str) or not entry["reason"].strip():
            errors.append(f"{label}: 'reason' must be a non-empty string.")
        for fk in ("from_milestone", "to_milestone"):
            fk_val = entry.get(fk)
            if fk_val is not None and (not isinstance(fk_val, str) or not MILESTONE_ID_RE.match(fk_val)):
                errors.append(f"{label}: invalid '{fk}' value '{fk_val}'.")
        to_status = entry.get("to_status")
        if to_status not in set(VALID_MILESTONE_STATUSES) | set(VALID_EPIC_STATUSES):
            errors.append(f"{label}: invalid 'to_status' '{to_status}'.")

    # Filesystem checks: live OpenSpec interlinks & ROADMAP.md freshness
    if check_filesystem and openspec_dir is not None:
        changes_root = openspec_dir / "changes"
        for e_id, e in epic_by_id.items():
            e_status = e.get("status")
            change = e.get("change")
            if not isinstance(change, str) or not change:
                continue
            active_dir = changes_root / change
            if e_status == "active":
                if not active_dir.is_dir():
                    msg = (
                        f"Broken OpenSpec link: active epic {e_id} references missing change "
                        f"'openspec/changes/{change}/'."
                    )
                    if strict:
                        errors.append(msg)
                    else:
                        warnings.append(msg)
            elif e_status == "done":
                archived_dir = find_archived_change_dir(openspec_dir, change)
                if not active_dir.is_dir() and archived_dir is None:
                    msg = (
                        f"Broken OpenSpec link: done epic {e_id} references missing change "
                        f"'{change}' (not found in openspec/changes/ or openspec/changes/archive/)."
                    )
                    if strict:
                        errors.append(msg)
                    else:
                        warnings.append(msg)

        _, md_path = roadmap_paths(openspec_dir)
        expected_md = render_roadmap_md(data)
        if not md_path.is_file():
            msg = f"Missing rendered ROADMAP.md at {format_display_path(md_path, openspec_dir)}; run 'roadmap.py render'."
            if strict:
                errors.append(msg)
            else:
                warnings.append(msg)
        else:
            try:
                actual_md = md_path.read_text(encoding="utf-8")
            except OSError as exc:
                errors.append(f"Failed to read {md_path}: {exc}")
            else:
                if actual_md != expected_md:
                    msg = (
                        f"Stale ROADMAP.md at {format_display_path(md_path, openspec_dir)}: "
                        "does not match canonical roadmap.yaml; run 'roadmap.py render'."
                    )
                    if strict:
                        errors.append(msg)
                    else:
                        warnings.append(msg)

    return {
        "valid": len(errors) == 0,
        "strict": strict,
        "errors": errors,
        "warnings": warnings,
    }


def save_roadmap(openspec_dir: Path, data: dict[str, Any]) -> tuple[Path, Path]:
    """Validate in-memory roadmap, update timestamp, and atomically write YAML + ROADMAP.md."""
    data["updated_at"] = now_utc_iso()
    check = validate_roadmap_data(
        data, openspec_dir=openspec_dir, strict=False, check_filesystem=False
    )
    if not check["valid"]:
        raise RoadmapError(
            "Refusing to write invalid roadmap state:\n- " + "\n- ".join(check["errors"])
        )
    yaml_path, md_path = roadmap_paths(openspec_dir)
    yaml_text = render_roadmap_yaml(data)
    md_text = render_roadmap_md(data)
    atomic_write_text(yaml_path, yaml_text)
    atomic_write_text(md_path, md_text)
    return yaml_path, md_path


# ---------------------------------------------------------------------------
# Helpers for Lookup & ID Allocation
# ---------------------------------------------------------------------------


def find_milestone(data: dict[str, Any], milestone_id: str) -> dict[str, Any]:
    norm = normalize_milestone_id(milestone_id)
    for m in data.get("milestones", []):
        if m.get("id") == norm:
            return m
    raise RoadmapError(f"Milestone '{norm}' not found.")


def find_epic(data: dict[str, Any], epic_id: str) -> dict[str, Any]:
    norm = normalize_epic_id(epic_id)
    for e in data.get("epics", []):
        if e.get("id") == norm:
            return e
    raise RoadmapError(f"Epic '{norm}' not found.")


def allocate_milestone_id(data: dict[str, Any]) -> str:
    max_num = 0
    for m in data.get("milestones", []):
        m_id = m.get("id", "")
        if isinstance(m_id, str) and MILESTONE_ID_RE.match(m_id):
            max_num = max(max_num, milestone_id_number(m_id))
    return f"M-{max_num + 1:03d}"


def allocate_epic_id(data: dict[str, Any]) -> str:
    max_num = 0
    for e in data.get("epics", []):
        e_id = e.get("id", "")
        if isinstance(e_id, str) and EPIC_ID_RE.match(e_id):
            max_num = max(max_num, epic_id_number(e_id))
    return f"RE-{max_num + 1:03d}"


def emit_output(payload: Any, text: str, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(text)


# ---------------------------------------------------------------------------
# Command Implementations
# ---------------------------------------------------------------------------


def cmd_init(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    yaml_path, md_path = roadmap_paths(openspec_dir)
    if yaml_path.exists() and not args.force:
        raise RoadmapError(
            f"Roadmap already exists at {format_display_path(yaml_path, openspec_dir)}. "
            "Pass --force to overwrite."
        )
    project = validate_non_empty_text(args.project, "project")
    vision = validate_non_empty_text(args.vision, "vision")
    non_goals = [
        validate_non_empty_text(g, "non-goal") for g in (args.non_goal or [])
    ]
    data: dict[str, Any] = {
        "version": SCHEMA_VERSION,
        "project": project,
        "vision": vision,
        "non_goals": non_goals,
        "updated_at": now_utc_iso(),
        "milestones": [],
        "epics": [],
        "parking_log": [],
    }
    yaml_path, md_path = save_roadmap(openspec_dir, data)
    payload = {
        "action": "init",
        "roadmap_yaml": str(yaml_path),
        "roadmap_md": str(md_path),
        "roadmap": data,
    }
    text = (
        f"Initialized roadmap for '{project}' at "
        f"{format_display_path(yaml_path, openspec_dir)} and "
        f"{format_display_path(md_path, openspec_dir)}"
    )
    emit_output(payload, text, as_json)
    return 0


def cmd_show(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    data = load_roadmap(openspec_dir)
    yaml_path, md_path = roadmap_paths(openspec_dir)
    milestones = data.get("milestones", [])
    epics = data.get("epics", [])
    payload = {
        "roadmap_yaml": str(yaml_path),
        "roadmap_md": str(md_path),
        "summary": {
            "milestones": len(milestones),
            "epics": len(epics),
            "parked_milestones": sum(1 for m in milestones if m.get("status") == "parked"),
            "parked_epics": sum(1 for e in epics if e.get("status") == "parked"),
            "parking_log": len(data.get("parking_log", [])),
        },
        "roadmap": data,
    }
    lines = [
        f"Project: {data.get('project')}",
        f"Vision: {data.get('vision')}",
        f"Updated: {data.get('updated_at')}",
    ]
    if data.get("non_goals"):
        lines.append("Non-Goals:")
        for ng in data["non_goals"]:
            lines.append(f"  - {ng}")
    lines.append(f"Milestones ({len(milestones)}):")
    epics_by_m: dict[str, list[dict[str, Any]]] = {}
    for e in epics:
        if e.get("milestone"):
            epics_by_m.setdefault(e["milestone"], []).append(e)
    for m in milestones:
        deps = f" [depends_on: {', '.join(m['depends_on'])}]" if m.get("depends_on") else ""
        lines.append(f"  {m['id']} [{m['status']}] {m['title']}{deps}")
        for e in epics_by_m.get(m["id"], []):
            chg = f" -> {e['change']}" if e.get("change") else ""
            e_deps = f" [depends_on: {', '.join(e['depends_on'])}]" if e.get("depends_on") else ""
            lines.append(f"    {e['id']} [{e['status']}] {e['title']}{chg}{e_deps}")
    parked_epics = [e for e in epics if e.get("status") == "parked"]
    if parked_epics:
        lines.append(f"Parked Epics ({len(parked_epics)}):")
        for e in parked_epics:
            lines.append(
                f"  {e['id']} [from {e.get('from_milestone') or '—'}] {e['title']} — {e.get('parked_reason')}"
            )
    emit_output(payload, "\n".join(lines), as_json)
    return 0


def cmd_parking_lot(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    data = load_roadmap(openspec_dir)
    parked_milestones = [
        {
            "id": m["id"],
            "type": "milestone",
            "title": m["title"],
            "from_milestone": None,
            "parked_at": m["parked_at"],
            "parked_reason": m["parked_reason"],
        }
        for m in data.get("milestones", [])
        if m.get("status") == "parked"
    ]
    parked_epics = [
        {
            "id": e["id"],
            "type": "epic",
            "title": e["title"],
            "from_milestone": e.get("from_milestone"),
            "parked_at": e["parked_at"],
            "parked_reason": e["parked_reason"],
            "change": e.get("change"),
        }
        for e in data.get("epics", [])
        if e.get("status") == "parked"
    ]
    parking_log = list(data.get("parking_log", []))
    payload: dict[str, Any] = {
        "parked_milestones": parked_milestones,
        "parked_epics": parked_epics,
        "history_count": len(parking_log),
    }
    if args.history:
        payload["parking_log"] = parking_log

    lines: list[str] = ["Parking Lot:"]
    if not parked_milestones and not parked_epics:
        lines.append("  (empty)")
    else:
        for item in parked_milestones:
            lines.append(
                f"  {item['id']} (milestone) {item['title']} | at={item['parked_at']} | reason={item['parked_reason']}"
            )
        for item in parked_epics:
            lines.append(
                f"  {item['id']} (epic) {item['title']} | from={item['from_milestone'] or '—'} "
                f"| at={item['parked_at']} | reason={item['parked_reason']}"
            )
    if args.history:
        lines.append(f"Parking Log ({len(parking_log)}):")
        if not parking_log:
            lines.append("  (empty)")
        else:
            for entry in parking_log:
                lines.append(
                    f"  {entry['at']} {entry['action']} {entry['id']} "
                    f"(from={entry.get('from_milestone') or '—'}, to={entry.get('to_milestone') or '—'}, "
                    f"status={entry['to_status']}): {entry['reason']}"
                )
    emit_output(payload, "\n".join(lines), as_json)
    return 0


def cmd_render(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    data = load_roadmap(openspec_dir)
    _, md_path = roadmap_paths(openspec_dir)
    md_text = render_roadmap_md(data)
    atomic_write_text(md_path, md_text)
    payload = {
        "action": "render",
        "roadmap_md": str(md_path),
        "bytes": len(md_text.encode("utf-8")),
    }
    text = f"Rendered {format_display_path(md_path, openspec_dir)} ({payload['bytes']} bytes)"
    emit_output(payload, text, as_json)
    return 0


def cmd_validate(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    yaml_path, _ = roadmap_paths(openspec_dir)
    if not yaml_path.is_file():
        result = {
            "valid": False,
            "strict": bool(args.strict),
            "errors": [f"Roadmap file not found: {yaml_path}"],
            "warnings": [],
        }
    else:
        try:
            text = yaml_path.read_text(encoding="utf-8")
        except OSError as exc:
            result = {
                "valid": False,
                "strict": bool(args.strict),
                "errors": [f"Failed to read {yaml_path}: {exc}"],
                "warnings": [],
            }
        else:
            data, parse_errors = parse_roadmap_yaml(text, source=str(yaml_path))
            if parse_errors:
                result = {
                    "valid": False,
                    "strict": bool(args.strict),
                    "errors": parse_errors,
                    "warnings": [],
                }
            else:
                result = validate_roadmap_data(
                    data,
                    openspec_dir=openspec_dir,
                    strict=bool(args.strict),
                    check_filesystem=True,
                )

    if as_json:
        print(json.dumps(result, indent=2))
    else:
        if result["valid"]:
            mode = "strict" if result["strict"] else "standard"
            print(f"Roadmap validation passed ({mode}).")
        else:
            print("Roadmap validation failed:", file=sys.stderr)
            for err in result["errors"]:
                print(f"  ERROR: {err}", file=sys.stderr)
        for warn in result["warnings"]:
            print(f"  WARNING: {warn}", file=sys.stderr)

    return 0 if result["valid"] else 1


# ---------------------------------------------------------------------------
# Milestone Subcommands
# ---------------------------------------------------------------------------


def cmd_milestone_add(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    data = load_roadmap(openspec_dir)
    m_id = allocate_milestone_id(data)
    title = validate_non_empty_text(args.title, "title")
    summary = (args.summary or "").strip()
    deps = parse_id_list(args.depends_on, normalize_milestone_id)

    milestone = {
        "id": m_id,
        "title": title,
        "status": args.status,
        "summary": summary,
        "depends_on": deps,
        "parked_reason": None,
        "parked_at": None,
    }
    data["milestones"].append(milestone)
    save_roadmap(openspec_dir, data)
    payload = {"action": "milestone add", "milestone": milestone}
    text = f"Added milestone {m_id} [{milestone['status']}]: {title}"
    emit_output(payload, text, as_json)
    return 0


def cmd_milestone_update(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    data = load_roadmap(openspec_dir)
    m = find_milestone(data, args.milestone_id)
    if (
        args.title is None
        and args.summary is None
        and args.depends_on is None
        and not args.clear_depends_on
    ):
        raise RoadmapError(
            "Provide at least one field to update (--title, --summary, --depends-on, or --clear-depends-on)."
        )
    if args.depends_on is not None and args.clear_depends_on:
        raise RoadmapError("Flags --depends-on and --clear-depends-on are mutually exclusive.")
    if args.title is not None:
        m["title"] = validate_non_empty_text(args.title, "title")
    if args.summary is not None:
        m["summary"] = args.summary.strip()
    if args.clear_depends_on:
        m["depends_on"] = []
    elif args.depends_on is not None:
        m["depends_on"] = parse_id_list(args.depends_on, normalize_milestone_id)

    save_roadmap(openspec_dir, data)
    payload = {"action": "milestone update", "milestone": m}
    text = f"Updated milestone {m['id']}: {m['title']}"
    emit_output(payload, text, as_json)
    return 0


def cmd_milestone_status(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    data = load_roadmap(openspec_dir)
    m = find_milestone(data, args.milestone_id)
    if m["status"] == "parked":
        raise RoadmapError(
            f"Milestone {m['id']} is currently parked. Use 'milestone unpark {m['id']} --status {args.new_status} --reason ...' first."
        )
    new_status = args.new_status
    child_epics = [e for e in data.get("epics", []) if e.get("milestone") == m["id"]]
    if new_status == "done":
        open_epics = [e["id"] for e in child_epics if e.get("status") in ("untouched", "active")]
        if open_epics:
            raise RoadmapError(
                f"Cannot mark milestone {m['id']} as done while child epics are still open: {', '.join(open_epics)}."
            )
    if new_status == "planned":
        active_epics = [e["id"] for e in child_epics if e.get("status") == "active"]
        if active_epics:
            raise RoadmapError(
                f"Cannot set milestone {m['id']} to planned while it has active child epics: {', '.join(active_epics)}."
            )
    prev_status = m["status"]
    m["status"] = new_status
    save_roadmap(openspec_dir, data)
    payload = {
        "action": "milestone status",
        "milestone": m,
        "previous_status": prev_status,
    }
    text = f"Milestone {m['id']} status: {prev_status} -> {new_status}"
    emit_output(payload, text, as_json)
    return 0


def cmd_milestone_park(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    data = load_roadmap(openspec_dir)
    m = find_milestone(data, args.milestone_id)
    reason = validate_non_empty_text(args.reason, "reason")

    if m["status"] == "parked":
        raise RoadmapError(f"Milestone {m['id']} is already parked.")
    if m["status"] == "done":
        raise RoadmapError(f"Cannot park completed milestone {m['id']}.")

    child_epics = [e for e in data.get("epics", []) if e.get("milestone") == m["id"]]
    active_children = [e["id"] for e in child_epics if e.get("status") == "active"]
    if (m["status"] == "active" or active_children) and not args.force:
        detail = (
            f"milestone {m['id']} is active"
            if m["status"] == "active"
            else f"milestone {m['id']} contains active epics ({', '.join(active_children)})"
        )
        raise RoadmapError(
            f"Refusing to park because {detail}. Re-run with --force --reason \"<why>\" to override."
        )

    now = now_utc_iso()
    m["status"] = "parked"
    m["parked_reason"] = reason
    m["parked_at"] = now
    data["parking_log"].append(
        {
            "id": m["id"],
            "action": "park",
            "at": now,
            "reason": reason,
            "from_milestone": None,
            "to_milestone": None,
            "to_status": "parked",
        }
    )

    cascaded: list[str] = []
    for e in child_epics:
        if e.get("status") not in ("done", "parked"):
            e["status"] = "parked"
            e["milestone"] = None
            e["from_milestone"] = m["id"]
            e["parked_reason"] = reason
            e["parked_at"] = now
            data["parking_log"].append(
                {
                    "id": e["id"],
                    "action": "park",
                    "at": now,
                    "reason": reason,
                    "from_milestone": m["id"],
                    "to_milestone": None,
                    "to_status": "parked",
                }
            )
            cascaded.append(e["id"])

    save_roadmap(openspec_dir, data)
    payload = {
        "action": "milestone park",
        "milestone": m,
        "cascaded_epics": cascaded,
    }
    text = f"Parked milestone {m['id']} (reason: {reason})"
    if cascaded:
        text += f"; cascaded {len(cascaded)} epic(s): {', '.join(cascaded)}"
    emit_output(payload, text, as_json)
    return 0


def cmd_milestone_unpark(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    data = load_roadmap(openspec_dir)
    m = find_milestone(data, args.milestone_id)
    reason = validate_non_empty_text(args.reason, "reason")
    if m["status"] != "parked":
        raise RoadmapError(f"Milestone {m['id']} is not parked (current status: {m['status']}).")

    target_status = args.status
    now = now_utc_iso()
    m["status"] = target_status
    m["parked_reason"] = None
    m["parked_at"] = None
    data["parking_log"].append(
        {
            "id": m["id"],
            "action": "unpark",
            "at": now,
            "reason": reason,
            "from_milestone": None,
            "to_milestone": None,
            "to_status": target_status,
        }
    )
    save_roadmap(openspec_dir, data)
    payload = {"action": "milestone unpark", "milestone": m}
    text = f"Unparked milestone {m['id']} -> {target_status} (reason: {reason})"
    emit_output(payload, text, as_json)
    return 0


# ---------------------------------------------------------------------------
# Epic Subcommands
# ---------------------------------------------------------------------------


def cmd_epic_add(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    data = load_roadmap(openspec_dir)
    m = find_milestone(data, args.milestone)
    if m["status"] in ("parked", "done"):
        raise RoadmapError(
            f"Cannot add an epic to {m['status']} milestone {m['id']}."
        )
    e_id = allocate_epic_id(data)
    title = validate_non_empty_text(args.title, "title")
    summary = (args.summary or "").strip()
    deps = parse_id_list(args.depends_on, normalize_epic_id)

    epic = {
        "id": e_id,
        "title": title,
        "milestone": m["id"],
        "status": "untouched",
        "summary": summary,
        "change": None,
        "depends_on": deps,
        "from_milestone": None,
        "parked_reason": None,
        "parked_at": None,
    }
    data["epics"].append(epic)
    save_roadmap(openspec_dir, data)
    payload = {"action": "epic add", "epic": epic}
    text = f"Added epic {e_id} under {m['id']}: {title}"
    emit_output(payload, text, as_json)
    return 0


def cmd_epic_update(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    data = load_roadmap(openspec_dir)
    e = find_epic(data, args.epic_id)
    if (
        args.title is None
        and args.summary is None
        and args.depends_on is None
        and not args.clear_depends_on
    ):
        raise RoadmapError(
            "Provide at least one field to update (--title, --summary, --depends-on, or --clear-depends-on)."
        )
    if args.depends_on is not None and args.clear_depends_on:
        raise RoadmapError("Flags --depends-on and --clear-depends-on are mutually exclusive.")
    if args.title is not None:
        e["title"] = validate_non_empty_text(args.title, "title")
    if args.summary is not None:
        e["summary"] = args.summary.strip()
    if args.clear_depends_on:
        e["depends_on"] = []
    elif args.depends_on is not None:
        e["depends_on"] = parse_id_list(args.depends_on, normalize_epic_id)

    save_roadmap(openspec_dir, data)
    payload = {"action": "epic update", "epic": e}
    text = f"Updated epic {e['id']}: {e['title']}"
    emit_output(payload, text, as_json)
    return 0


def cmd_epic_move(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    data = load_roadmap(openspec_dir)
    e = find_epic(data, args.epic_id)
    if e["status"] == "parked":
        raise RoadmapError(
            f"Epic {e['id']} is parked. Use 'epic unpark {e['id']} --milestone <M-ID> --reason ...' instead."
        )
    target_m = find_milestone(data, args.to_milestone)
    if target_m["status"] in ("parked", "done") and e["status"] != "done":
        raise RoadmapError(
            f"Cannot move {e['status']} epic {e['id']} into {target_m['status']} milestone {target_m['id']}."
        )
    prev_m = e["milestone"]
    e["milestone"] = target_m["id"]
    if e["status"] == "active" and target_m["status"] == "planned":
        target_m["status"] = "active"
    save_roadmap(openspec_dir, data)
    payload = {
        "action": "epic move",
        "epic": e,
        "from_milestone": prev_m,
        "to_milestone": target_m["id"],
    }
    text = f"Moved epic {e['id']}: {prev_m} -> {target_m['id']}"
    emit_output(payload, text, as_json)
    return 0


def cmd_epic_park(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    data = load_roadmap(openspec_dir)
    e = find_epic(data, args.epic_id)
    reason = validate_non_empty_text(args.reason, "reason")

    if e["status"] == "parked":
        raise RoadmapError(f"Epic {e['id']} is already parked.")
    if e["status"] == "done":
        raise RoadmapError(f"Cannot park completed epic {e['id']}.")
    if e["status"] == "active" and not args.force:
        raise RoadmapError(
            f"Refusing to park active epic {e['id']}. Re-run with --force --reason \"<why>\" to override."
        )

    now = now_utc_iso()
    prev_milestone = e["milestone"]
    e["status"] = "parked"
    e["milestone"] = None
    e["from_milestone"] = prev_milestone
    e["parked_reason"] = reason
    e["parked_at"] = now
    data["parking_log"].append(
        {
            "id": e["id"],
            "action": "park",
            "at": now,
            "reason": reason,
            "from_milestone": prev_milestone,
            "to_milestone": None,
            "to_status": "parked",
        }
    )
    save_roadmap(openspec_dir, data)
    payload = {"action": "epic park", "epic": e}
    text = f"Parked epic {e['id']} (from {prev_milestone}; reason: {reason})"
    emit_output(payload, text, as_json)
    return 0


def cmd_epic_unpark(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    data = load_roadmap(openspec_dir)
    e = find_epic(data, args.epic_id)
    reason = validate_non_empty_text(args.reason, "reason")
    if e["status"] != "parked":
        raise RoadmapError(f"Epic {e['id']} is not parked (current status: {e['status']}).")

    target_m = find_milestone(data, args.milestone)
    if target_m["status"] in ("parked", "done"):
        raise RoadmapError(
            f"Cannot unpark epic {e['id']} into {target_m['status']} milestone {target_m['id']}."
        )

    now = now_utc_iso()
    prev_from = e.get("from_milestone")
    new_status = "active" if e.get("change") else "untouched"
    if new_status == "active" and target_m["status"] == "planned":
        target_m["status"] = "active"

    e["milestone"] = target_m["id"]
    e["status"] = new_status
    e["from_milestone"] = None
    e["parked_reason"] = None
    e["parked_at"] = None
    data["parking_log"].append(
        {
            "id": e["id"],
            "action": "unpark",
            "at": now,
            "reason": reason,
            "from_milestone": prev_from,
            "to_milestone": target_m["id"],
            "to_status": new_status,
        }
    )
    save_roadmap(openspec_dir, data)
    payload = {"action": "epic unpark", "epic": e}
    text = f"Unparked epic {e['id']} -> {target_m['id']} [{new_status}] (reason: {reason})"
    emit_output(payload, text, as_json)
    return 0


def cmd_epic_link(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    data = load_roadmap(openspec_dir)
    e = find_epic(data, args.epic_id)
    change_slug = validate_safe_slug(args.change, "change slug")

    if e["status"] == "done":
        raise RoadmapError(f"Cannot link completed epic {e['id']}.")
    if e["status"] == "parked":
        raise RoadmapError(
            f"Cannot link parked epic {e['id']}. Unpark it first with 'epic unpark'."
        )
    for other in data.get("epics", []):
        if other["id"] != e["id"] and other.get("change") == change_slug:
            raise RoadmapError(
                f"OpenSpec change '{change_slug}' is already linked to epic {other['id']}."
            )

    m = find_milestone(data, e["milestone"])
    promoted_milestone = False
    if m["status"] == "planned":
        m["status"] = "active"
        promoted_milestone = True

    e["change"] = change_slug
    e["status"] = "active"
    save_roadmap(openspec_dir, data)
    payload = {
        "action": "epic link",
        "epic": e,
        "promoted_milestone": m["id"] if promoted_milestone else None,
    }
    text = f"Linked epic {e['id']} -> {change_slug} [active]"
    if promoted_milestone:
        text += f" (activated milestone {m['id']})"
    emit_output(payload, text, as_json)
    return 0


def cmd_epic_complete(args: argparse.Namespace, openspec_dir: Path, as_json: bool) -> int:
    if args.epic_id and args.change:
        raise RoadmapError(
            "Specify either positional <RE-ID> or --change <epic-slug>, not both."
        )
    if not args.epic_id and not args.change:
        raise RoadmapError(
            "Specify either positional <RE-ID> or --change <epic-slug>."
        )

    data = load_roadmap(openspec_dir)
    target: dict[str, Any] | None = None
    if args.change:
        change_slug = validate_safe_slug(args.change, "change slug")
        for e in data.get("epics", []):
            if e.get("change") == change_slug:
                target = e
                break
        if target is None:
            payload = {
                "action": "epic complete",
                "matched": False,
                "change": change_slug,
            }
            text = f"No roadmap epic linked to change '{change_slug}'; no-op."
            emit_output(payload, text, as_json)
            return 0
    else:
        target = find_epic(data, args.epic_id)

    if target["status"] == "parked":
        raise RoadmapError(
            f"Cannot complete parked epic {target['id']}. Unpark it first."
        )
    if not target.get("change"):
        raise RoadmapError(
            f"Cannot complete unlinked epic {target['id']}. Link it to an OpenSpec change first."
        )
    if target["status"] == "done":
        payload = {
            "action": "epic complete",
            "matched": True,
            "already_done": True,
            "epic": target,
        }
        text = f"Epic {target['id']} is already done."
        emit_output(payload, text, as_json)
        return 0

    target["status"] = "done"
    save_roadmap(openspec_dir, data)
    payload = {
        "action": "epic complete",
        "matched": True,
        "already_done": False,
        "epic": target,
    }
    text = f"Completed epic {target['id']} (change: {target['change']})"
    emit_output(payload, text, as_json)
    return 0


# ---------------------------------------------------------------------------
# Argument Parser
# ---------------------------------------------------------------------------


def add_common_flags(
    parser: argparse.ArgumentParser, *, suppress_defaults: bool = False
) -> None:
    default_dir = argparse.SUPPRESS if suppress_defaults else None
    default_json = argparse.SUPPRESS if suppress_defaults else False
    parser.add_argument(
        "--openspec-dir",
        default=default_dir,
        help="Path to openspec/ directory or repo root containing openspec/.",
    )
    parser.add_argument(
        "--json",
        dest="as_json",
        action="store_true",
        default=default_json,
        help="Emit machine-readable JSON output.",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="roadmap.py",
        description="Manage canonical openspec/roadmap/roadmap.yaml and auto-rendered ROADMAP.md.",
    )
    add_common_flags(parser, suppress_defaults=False)
    sub = parser.add_subparsers(dest="command", required=True)

    # init
    p_init = sub.add_parser("init", help="Initialize openspec/roadmap/roadmap.yaml and ROADMAP.md.")
    add_common_flags(p_init, suppress_defaults=True)
    p_init.add_argument("--project", required=True, help="Project name.")
    p_init.add_argument("--vision", required=True, help="Product vision statement.")
    p_init.add_argument(
        "--non-goal",
        action="append",
        default=None,
        help="Explicit non-goal (repeatable).",
    )
    p_init.add_argument(
        "--force",
        action="store_true",
        help="Overwrite an existing roadmap.yaml.",
    )

    # show
    p_show = sub.add_parser("show", help="Display current roadmap overview.")
    add_common_flags(p_show, suppress_defaults=True)

    # parking-lot
    p_park = sub.add_parser(
        "parking-lot", help="List currently parked milestones/epics and optional history."
    )
    add_common_flags(p_park, suppress_defaults=True)
    p_park.add_argument(
        "--history",
        action="store_true",
        help="Include append-only parking_log history.",
    )

    # render
    p_render = sub.add_parser("render", help="Deterministically render openspec/roadmap/ROADMAP.md.")
    add_common_flags(p_render, suppress_defaults=True)

    # validate
    p_val = sub.add_parser("validate", help="Validate roadmap schema, DAGs, interlinks, and freshness.")
    add_common_flags(p_val, suppress_defaults=True)
    p_val.add_argument(
        "--strict",
        action="store_true",
        help="Fail on parked dependencies, broken OpenSpec links, and stale ROADMAP.md.",
    )

    # milestone
    p_m = sub.add_parser("milestone", help="Manage roadmap milestones (M-NNN).")
    add_common_flags(p_m, suppress_defaults=True)
    m_sub = p_m.add_subparsers(dest="milestone_command", required=True)

    p_m_add = m_sub.add_parser("add", help="Add a new milestone.")
    add_common_flags(p_m_add, suppress_defaults=True)
    p_m_add.add_argument("--title", required=True, help="Milestone title.")
    p_m_add.add_argument("--summary", default="", help="Milestone summary.")
    p_m_add.add_argument(
        "--status",
        choices=("planned", "active"),
        default="planned",
        help="Initial milestone status (default: planned).",
    )
    p_m_add.add_argument(
        "--depends-on",
        action="append",
        default=None,
        help="Milestone dependency ID(s) (repeatable or comma-separated).",
    )

    p_m_upd = m_sub.add_parser("update", help="Update an existing milestone.")
    add_common_flags(p_m_upd, suppress_defaults=True)
    p_m_upd.add_argument("milestone_id", help="Milestone ID (e.g., M-001).")
    p_m_upd.add_argument("--title", default=None, help="New milestone title.")
    p_m_upd.add_argument("--summary", default=None, help="New milestone summary.")
    p_m_upd.add_argument(
        "--depends-on",
        action="append",
        default=None,
        help="Replace milestone dependencies (repeatable or comma-separated).",
    )
    p_m_upd.add_argument(
        "--clear-depends-on",
        action="store_true",
        help="Clear all milestone dependencies.",
    )

    p_m_status = m_sub.add_parser("status", help="Transition milestone status.")
    add_common_flags(p_m_status, suppress_defaults=True)
    p_m_status.add_argument("milestone_id", help="Milestone ID (e.g., M-001).")
    p_m_status.add_argument(
        "new_status",
        choices=("planned", "active", "done"),
        help="Target milestone status.",
    )

    p_m_park = m_sub.add_parser(
        "park", help="Park a milestone and cascade non-done child epics to Parking Lot."
    )
    add_common_flags(p_m_park, suppress_defaults=True)
    p_m_park.add_argument("milestone_id", help="Milestone ID (e.g., M-001).")
    p_m_park.add_argument("--reason", required=True, help="Why the milestone is being parked.")
    p_m_park.add_argument(
        "--force",
        action="store_true",
        help="Required when parking an active milestone or a milestone with active epics.",
    )

    p_m_unpark = m_sub.add_parser("unpark", help="Unpark a milestone into planned or active status.")
    add_common_flags(p_m_unpark, suppress_defaults=True)
    p_m_unpark.add_argument("milestone_id", help="Milestone ID (e.g., M-001).")
    p_m_unpark.add_argument(
        "--status",
        choices=("planned", "active"),
        default="planned",
        help="Restored milestone status (default: planned).",
    )
    p_m_unpark.add_argument("--reason", required=True, help="Why the milestone is being unparked.")

    # epic
    p_e = sub.add_parser("epic", help="Manage roadmap epics (RE-NNN).")
    add_common_flags(p_e, suppress_defaults=True)
    e_sub = p_e.add_subparsers(dest="epic_command", required=True)

    p_e_add = e_sub.add_parser("add", help="Add a new roadmap epic under a milestone.")
    add_common_flags(p_e_add, suppress_defaults=True)
    p_e_add.add_argument("--milestone", required=True, help="Parent milestone ID (e.g., M-001).")
    p_e_add.add_argument("--title", required=True, help="Epic title.")
    p_e_add.add_argument("--summary", default="", help="Epic summary.")
    p_e_add.add_argument(
        "--depends-on",
        action="append",
        default=None,
        help="Epic dependency ID(s) (repeatable or comma-separated).",
    )

    p_e_upd = e_sub.add_parser("update", help="Update an existing roadmap epic.")
    add_common_flags(p_e_upd, suppress_defaults=True)
    p_e_upd.add_argument("epic_id", help="Epic ID (e.g., RE-001).")
    p_e_upd.add_argument("--title", default=None, help="New epic title.")
    p_e_upd.add_argument("--summary", default=None, help="New epic summary.")
    p_e_upd.add_argument(
        "--depends-on",
        action="append",
        default=None,
        help="Replace epic dependencies (repeatable or comma-separated).",
    )
    p_e_upd.add_argument(
        "--clear-depends-on",
        action="store_true",
        help="Clear all epic dependencies.",
    )

    p_e_move = e_sub.add_parser("move", help="Move an epic to a different milestone.")
    add_common_flags(p_e_move, suppress_defaults=True)
    p_e_move.add_argument("epic_id", help="Epic ID (e.g., RE-001).")
    p_e_move.add_argument("--to", dest="to_milestone", required=True, help="Destination milestone ID.")

    p_e_park = e_sub.add_parser("park", help="Park an epic into the Parking Lot.")
    add_common_flags(p_e_park, suppress_defaults=True)
    p_e_park.add_argument("epic_id", help="Epic ID (e.g., RE-001).")
    p_e_park.add_argument("--reason", required=True, help="Why the epic is being parked.")
    p_e_park.add_argument(
        "--force",
        action="store_true",
        help="Required when parking an active epic.",
    )

    p_e_unpark = e_sub.add_parser("unpark", help="Unpark an epic into a target milestone.")
    add_common_flags(p_e_unpark, suppress_defaults=True)
    p_e_unpark.add_argument("epic_id", help="Epic ID (e.g., RE-001).")
    p_e_unpark.add_argument("--milestone", required=True, help="Destination milestone ID.")
    p_e_unpark.add_argument("--reason", required=True, help="Why the epic is being unparked.")

    p_e_link = e_sub.add_parser("link", help="Link an epic to an OpenSpec change and activate it.")
    add_common_flags(p_e_link, suppress_defaults=True)
    p_e_link.add_argument("epic_id", help="Epic ID (e.g., RE-001).")
    p_e_link.add_argument("--change", required=True, help="OpenSpec epic change slug.")

    p_e_comp = e_sub.add_parser(
        "complete", help="Mark an epic done by RE-ID or by linked --change slug (silent no-op if unlinked)."
    )
    add_common_flags(p_e_comp, suppress_defaults=True)
    p_e_comp.add_argument("epic_id", nargs="?", default=None, help="Epic ID (e.g., RE-001).")
    p_e_comp.add_argument("--change", default=None, help="Linked OpenSpec change slug.")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    as_json = bool(getattr(args, "as_json", False))
    try:
        openspec_dir = discover_openspec_dir(getattr(args, "openspec_dir", None))
        if args.command == "init":
            return cmd_init(args, openspec_dir, as_json)
        if args.command == "show":
            return cmd_show(args, openspec_dir, as_json)
        if args.command == "parking-lot":
            return cmd_parking_lot(args, openspec_dir, as_json)
        if args.command == "render":
            return cmd_render(args, openspec_dir, as_json)
        if args.command == "validate":
            return cmd_validate(args, openspec_dir, as_json)
        if args.command == "milestone":
            if args.milestone_command == "add":
                return cmd_milestone_add(args, openspec_dir, as_json)
            if args.milestone_command == "update":
                return cmd_milestone_update(args, openspec_dir, as_json)
            if args.milestone_command == "status":
                return cmd_milestone_status(args, openspec_dir, as_json)
            if args.milestone_command == "park":
                return cmd_milestone_park(args, openspec_dir, as_json)
            if args.milestone_command == "unpark":
                return cmd_milestone_unpark(args, openspec_dir, as_json)
        if args.command == "epic":
            if args.epic_command == "add":
                return cmd_epic_add(args, openspec_dir, as_json)
            if args.epic_command == "update":
                return cmd_epic_update(args, openspec_dir, as_json)
            if args.epic_command == "move":
                return cmd_epic_move(args, openspec_dir, as_json)
            if args.epic_command == "park":
                return cmd_epic_park(args, openspec_dir, as_json)
            if args.epic_command == "unpark":
                return cmd_epic_unpark(args, openspec_dir, as_json)
            if args.epic_command == "link":
                return cmd_epic_link(args, openspec_dir, as_json)
            if args.epic_command == "complete":
                return cmd_epic_complete(args, openspec_dir, as_json)
        raise RoadmapError(f"Unknown command: {args.command}")
    except RoadmapError as exc:
        if as_json:
            print(json.dumps({"error": str(exc)}, indent=2), file=sys.stderr)
        else:
            print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
