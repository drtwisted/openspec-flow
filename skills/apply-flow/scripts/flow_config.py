#!/usr/bin/env python3
"""Portable, zero-dependency OpenSpec flow-config schema, layered parser, and CLI."""

from __future__ import annotations

import argparse
from collections import Counter
import copy
from dataclasses import dataclass, field
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tempfile
from typing import Any

SCHEMA_VERSION = 1

VALID_CAPTURE_MODES = ("implicit", "ask", "off")
VALID_WRITER_BANDS = ("mechanical", "routine", "complex", "complex_high")
DISALLOWED_WRITER_BANDS = ("verifier", "ceiling")

DOCS_FIELD_ORDER = (
    "capture",
    "manual_dir",
    "template_path",
    "index_file",
    "exclude_internal",
    "writer_band",
)

SUBAGENT_ROLES = ("all", "implementer", "doc_writer", "verifier")
DISPATCH_ROLES = ("implementer", "doc_writer", "verifier")
SUBAGENT_FIELD_ORDER = ("instructions", "files")

ALLOWED_TOP_KEYS = frozenset({"version", "docs", "subagents"})
ALLOWED_DOCS_KEYS = frozenset(DOCS_FIELD_ORDER)
ALLOWED_SUBAGENT_ROLES = frozenset(SUBAGENT_ROLES)
ALLOWED_SUBAGENT_FIELDS = frozenset(SUBAGENT_FIELD_ORDER)

DEFAULT_CONFIG: dict[str, Any] = {
    "version": SCHEMA_VERSION,
    "docs": {
        "capture": "ask",
        "manual_dir": "docs/manual",
        "template_path": "openspec/docs-template.md",
        "index_file": "INDEX.md",
        "exclude_internal": True,
        "writer_band": "routine",
    },
}

GREENFIELD_HEADINGS = (
    "Overview",
    "Usage",
    "Configuration",
    "Examples",
    "Troubleshooting",
    "See Also",
)

GREENFIELD_SECTION_HINTS: dict[str, str] = {
    "Overview": "Summarize what this feature lets end users accomplish and when to use it (no internal implementation details).",
    "Usage": "Document user-facing commands, workflows, and expected outcomes.",
    "Configuration": "List user-facing flags, config keys, defaults, and overrides.",
    "Examples": "Provide concrete, copy-pasteable end-to-end user examples.",
    "Troubleshooting": "Document common user-facing errors, diagnostics, and recovery steps.",
    "See Also": "Link related User's Manual topics and end-user reference guides.",
}

CANDIDATE_DOC_DIRS = ("docs", "documentation", "manual", "wiki")
PREFERRED_MANUAL_DIRS = ("docs/manual", "docs/guide", "manual", "documentation", "docs", "wiki")
INDEX_FILE_CANDIDATES = ("INDEX.md", "README.md", "index.md")
STATIC_SITE_FILES = (
    "mkdocs.yml",
    "mkdocs.yaml",
    "book.toml",
    "docusaurus.config.js",
    "docusaurus.config.ts",
    "docusaurus.config.mjs",
    "docusaurus.config.cjs",
)
STATIC_SITE_DIRS = (".vitepress", "docs/.vitepress")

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

_PLAIN_YAML_SAFE_RE = re.compile(r"^[A-Za-z0-9._/@+-]+$")
_WINDOWS_DRIVE_RE = re.compile(r"^[A-Za-z]:")
_H2_HEADING_RE = re.compile(r"^##\s+(.+?)\s*#*\s*$")


class FlowConfigError(Exception):
    """Domain or CLI usage error with an actionable user-facing message."""


@dataclass
class EffectiveConfig:
    config: dict[str, Any]
    configured: bool
    active_sources: list[Path]
    global_path: Path
    project_path: Path | None
    errors: list[str] = field(default_factory=list)
    checked_paths: list[Path] = field(default_factory=list)
    provenance: dict[str, str] = field(default_factory=dict)
    global_layer: dict[str, Any] | None = None
    project_layer: dict[str, Any] | None = None
    global_lines: dict[str, int] = field(default_factory=dict)
    project_lines: dict[str, int] = field(default_factory=dict)
    openspec_dir: Path | None = None


@dataclass
class _MapFrame:
    indent: int
    mapping: dict[str, Any]
    path_prefix: str
    pending_key: str | None = None
    pending_line: int = 0
    pending_path: str = ""
    last_scalar_key: str | None = None


@dataclass
class _ListFrame:
    indent: int
    items: list[Any]
    path_prefix: str
    flush: bool = False


# ---------------------------------------------------------------------------
# Path discovery & atomic writes
# ---------------------------------------------------------------------------


def resolve_global_config_path(explicit_global_path: str | Path | None = None) -> Path:
    """Resolve global flow-config.yaml path with test/env isolation support."""
    if explicit_global_path is not None:
        return Path(explicit_global_path).expanduser().resolve()
    env_override = os.environ.get("OPENSPEC_FLOW_CONFIG_GLOBAL", "").strip()
    if env_override:
        return Path(env_override).expanduser().resolve()
    xdg_home = os.environ.get("XDG_CONFIG_HOME", "").strip()
    if xdg_home:
        return (Path(xdg_home).expanduser() / "openspec-flow" / "flow-config.yaml").resolve()
    return (Path.home() / ".config" / "openspec-flow" / "flow-config.yaml").resolve()


def discover_openspec_dir(
    explicit: str | Path | None = None,
    cwd: Path | None = None,
) -> Path | None:
    """Discover the nearest openspec/ directory or validate an explicit path."""
    if explicit is not None:
        candidate = Path(explicit).expanduser()
        if candidate.name == "openspec" and candidate.is_dir():
            return candidate.resolve()
        nested = candidate / "openspec"
        if nested.is_dir():
            return nested.resolve()
        if candidate.is_dir():
            return candidate.resolve()
        raise FlowConfigError(f"OpenSpec directory not found: {candidate}")

    start = (cwd or Path.cwd()).resolve()
    for current in (start, *start.parents):
        maybe = current / "openspec"
        if maybe.is_dir():
            return maybe.resolve()
    return None


def atomic_write_text(path: Path, content: str) -> None:
    """Atomically write UTF-8 text to `path` via sibling temp file + os.replace."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


# ---------------------------------------------------------------------------
# Self-contained 2-space YAML serializer & parser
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
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    text = str(value)
    if (
        text
        and text not in ("true", "false", "null", "~")
        and not re.fullmatch(r"-?[0-9]+", text)
        and _PLAIN_YAML_SAFE_RE.fullmatch(text)
    ):
        return text
    return f'"{_escape_double_quoted(text)}"'


def render_config_yaml(data: dict[str, Any], *, sparse: bool = False) -> str:
    """Render a full or sparse flow-config mapping as canonical 2-space YAML."""
    lines: list[str] = []
    if sparse:
        lines.extend(
            [
                "# openspec-flow sparse project flow-config overrides (schema v1)",
                "# Precedence: built-in defaults < global (~/.config/openspec-flow/flow-config.yaml) < project (openspec/flow-config.yaml) < session override",
                "# Only explicitly overridden keys are stored here; omitted fields inherit from lower layers.",
                "",
            ]
        )
    else:
        lines.extend(
            [
                "# openspec-flow flow configuration (schema v1)",
                "# Precedence: built-in defaults < global (~/.config/openspec-flow/flow-config.yaml) < project (openspec/flow-config.yaml) < session override",
                "",
            ]
        )

    if "version" in data:
        lines.append(f"version: {data['version']}")
    elif not sparse:
        lines.append(f"version: {SCHEMA_VERSION}")

    docs = data.get("docs")
    if isinstance(docs, dict) and docs:
        ordered_keys = [k for k in DOCS_FIELD_ORDER if k in docs] + [
            k for k in docs.keys() if k not in DOCS_FIELD_ORDER
        ]
        if ordered_keys:
            lines.append("")
            if not sparse:
                lines.append("# User's Manual synchronization settings for apply-flow Step 2.")
            lines.append("docs:")
            for key in ordered_keys:
                lines.append(f"  {key}: {_format_yaml_scalar(docs[key])}")

    subagents = data.get("subagents")
    role_blocks: list[str] = []
    if isinstance(subagents, dict) and subagents:
        ordered_roles = [r for r in SUBAGENT_ROLES if r in subagents] + [
            r for r in subagents.keys() if r not in SUBAGENT_ROLES
        ]
        for role in ordered_roles:
            role_cfg = subagents[role]
            if not isinstance(role_cfg, dict) or not role_cfg:
                continue
            ordered_fields = [f for f in SUBAGENT_FIELD_ORDER if f in role_cfg] + [
                f for f in role_cfg.keys() if f not in SUBAGENT_FIELD_ORDER
            ]
            field_lines: list[str] = []
            for field_name in ordered_fields:
                items = role_cfg[field_name]
                if isinstance(items, list):
                    if items:
                        field_lines.append(f"    {field_name}:")
                        for item in items:
                            field_lines.append(f"      - {_format_yaml_scalar(item)}")
                    else:
                        field_lines.append(f"    {field_name}: []")
            if field_lines:
                role_blocks.append(f"  {role}:")
                role_blocks.extend(field_lines)

    if role_blocks:
        lines.append("")
        if not sparse:
            lines.append("# Optional per-role subagent instructions and instruction files.")
        lines.append("subagents:")
        lines.extend(role_blocks)
    elif not sparse:
        lines.extend(
            [
                "",
                "# Optional per-role subagent instructions (roles: all, implementer, doc_writer, verifier).",
                "# Project entries append additively after global entries.",
                "# subagents:",
                "#   all:",
                "#     instructions:",
                '#       - "Keep error messages concise and actionable."',
                "#     files:",
                '#       - "openspec/instructions/common.md"',
                "#   verifier:",
                "#     instructions:",
                '#       - "Verify every CLI subcommand exit code."',
                "#     files:",
                '#       - "openspec/instructions/verifier.md"',
            ]
        )

    return "\n".join(lines) + "\n"


def render_default_yaml() -> str:
    """Render the commented default flow-config.yaml."""
    return render_config_yaml(DEFAULT_CONFIG, sparse=False)


def _join_path(prefix: str, key: str) -> str:
    return f"{prefix}.{key}" if prefix else key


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
        return "", f"{source}:{line_no}: Empty scalar value"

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


def _split_mapping_entry(content: str, source: str, line_no: int) -> tuple[str, str, str | None]:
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


def parse_config_yaml(
    text: str, source: str = "<memory>"
) -> tuple[dict[str, Any], dict[str, int], list[str]]:
    """Parse strict 2-space YAML subset with exact `file:line` error diagnostics."""
    errors: list[str] = []
    line_map: dict[str, int] = {}
    root: dict[str, Any] = {}
    stack: list[_MapFrame | _ListFrame] = [_MapFrame(indent=0, mapping=root, path_prefix="")]

    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        if "\t" in raw_line:
            errors.append(f"{source}:{line_no}: Tab characters are not allowed; use 2-space indentation")
            continue

        stripped_comment, quote_err = _strip_comment_and_validate_quotes(raw_line, source, line_no)
        if quote_err:
            errors.append(quote_err)
            continue

        if not stripped_comment.strip():
            continue

        indent = len(stripped_comment) - len(stripped_comment.lstrip(" "))
        content = stripped_comment[indent:]

        if content in ("---", "..."):
            errors.append(f"{source}:{line_no}: YAML document markers ('{content}') are not supported")
            continue

        if indent % 2 != 0:
            errors.append(
                f"{source}:{line_no}: Invalid indentation ({indent} spaces; expected multiple of 2)"
            )
            continue

        is_list_item = content == "-" or content.startswith("- ")

        while len(stack) > 1:
            top = stack[-1]
            if isinstance(top, _MapFrame) and top.pending_key is not None and indent > top.indent:
                break
            if isinstance(top, _ListFrame) and top.flush and indent == top.indent and not is_list_item:
                stack.pop()
                continue
            if indent < top.indent:
                if isinstance(top, _MapFrame) and top.pending_key is not None:
                    top.mapping[top.pending_key] = None
                    top.pending_key = None
                stack.pop()
                continue
            break

        top = stack[-1]

        if isinstance(top, _MapFrame) and top.pending_key is not None:
            if indent == top.indent + 2 or (indent == top.indent and is_list_item):
                child_path = top.pending_path
                if is_list_item:
                    list_frame = _ListFrame(
                        indent=indent,
                        items=[],
                        path_prefix=child_path,
                        flush=(indent == top.indent),
                    )
                    top.mapping[top.pending_key] = list_frame.items
                    top.pending_key = None
                    stack.append(list_frame)
                    top = list_frame
                else:
                    child_map: dict[str, Any] = {}
                    map_frame = _MapFrame(
                        indent=indent,
                        mapping=child_map,
                        path_prefix=child_path,
                    )
                    top.mapping[top.pending_key] = child_map
                    top.pending_key = None
                    stack.append(map_frame)
                    top = map_frame
            elif indent > top.indent + 2:
                errors.append(
                    f"{source}:{line_no}: Unexpected indentation jump (expected {top.indent + 2} spaces, got {indent})"
                )
                continue
            else:
                top.mapping[top.pending_key] = None
                top.pending_key = None

        if indent > top.indent:
            if isinstance(top, _ListFrame):
                errors.append(f"{source}:{line_no}: Nested blocks inside list items are not supported")
            elif top.last_scalar_key is not None:
                errors.append(
                    f"{source}:{line_no}: Unexpected indentation under scalar key '{top.last_scalar_key}'"
                )
            else:
                errors.append(
                    f"{source}:{line_no}: Unexpected indentation (expected {top.indent} spaces, got {indent})"
                )
            continue

        if indent != top.indent:
            errors.append(
                f"{source}:{line_no}: Misaligned indentation (expected {top.indent} spaces, got {indent})"
            )
            continue

        if isinstance(top, _ListFrame):
            if not is_list_item:
                errors.append(f"{source}:{line_no}: Expected list item '- <value>'")
                continue
            item_raw = content[1:].strip()
            if not item_raw:
                errors.append(f"{source}:{line_no}: Empty list item")
                continue
            val, err = _parse_scalar(item_raw, source, line_no)
            if err:
                errors.append(err)
                continue
            item_idx = len(top.items)
            top.items.append(val)
            line_map[f"{top.path_prefix}[{item_idx}]"] = line_no
            continue

        if is_list_item:
            errors.append(f"{source}:{line_no}: Unexpected list item without a parent list key")
            continue

        key, raw_val, map_err = _split_mapping_entry(content, source, line_no)
        if map_err:
            errors.append(map_err)
            continue

        if key in top.mapping:
            errors.append(f"{source}:{line_no}: Duplicate key '{key}'")
            continue

        dotted = _join_path(top.path_prefix, key)
        line_map[dotted] = line_no

        if raw_val == "":
            top.pending_key = key
            top.pending_line = line_no
            top.pending_path = dotted
            top.last_scalar_key = None
        elif raw_val.startswith("["):
            items, list_err = _parse_inline_list(raw_val, source, line_no)
            if list_err:
                errors.append(list_err)
                continue
            top.mapping[key] = items
            for idx in range(len(items)):
                line_map[f"{dotted}[{idx}]"] = line_no
            top.last_scalar_key = key
        else:
            val, val_err = _parse_scalar(raw_val, source, line_no)
            if val_err:
                errors.append(val_err)
                continue
            top.mapping[key] = val
            top.last_scalar_key = key

    for frame in stack:
        if isinstance(frame, _MapFrame) and frame.pending_key is not None:
            frame.mapping[frame.pending_key] = None
            frame.pending_key = None

    return root, line_map, errors


# ---------------------------------------------------------------------------
# Strict schema & path validation
# ---------------------------------------------------------------------------


def validate_safe_relative_path(
    value: Any,
    *,
    field_name: str,
    allow_subdirs: bool,
    source: str = "<memory>",
    line_no: int = 1,
) -> list[str]:
    """Validate a safe relative repo path (rejects empty, absolute, '..' traversal, backslashes)."""
    loc = f"{source}:{line_no}"
    if not isinstance(value, str):
        return [f"{loc}: '{field_name}' must be a non-empty relative path string"]
    if not value or not value.strip() or value != value.strip():
        return [f"{loc}: '{field_name}' must be a non-empty relative path without leading/trailing whitespace"]
    if "\x00" in value or "\n" in value or "\r" in value:
        return [f"{loc}: '{field_name}' contains invalid control characters"]
    if "\\" in value:
        return [f"{loc}: '{field_name}' must use forward slashes ('/'), not backslashes: '{value}'"]
    if value.startswith("/") or _WINDOWS_DRIVE_RE.match(value) or Path(value).is_absolute():
        return [f"{loc}: '{field_name}' must be a relative path (absolute paths are disallowed): '{value}'"]

    parts = value.split("/")
    if any(part == "" for part in parts):
        return [f"{loc}: '{field_name}' contains empty path segments or trailing slash: '{value}'"]
    if any(part in (".", "..") for part in parts):
        return [f"{loc}: '{field_name}' must not contain '.' or '..' path traversal segments: '{value}'"]
    if not allow_subdirs and len(parts) > 1:
        return [f"{loc}: '{field_name}' must be a single filename without directory separators: '{value}'"]
    return []


def validate_subagent_file_path(
    value: Any,
    *,
    scope: str = "project",
    field_name: str,
    source: str = "<memory>",
    line_no: int = 1,
) -> list[str]:
    """Validate a layer-aware subagent instruction file path."""
    loc = f"{source}:{line_no}"
    if not isinstance(value, str):
        return [f"{loc}: '{field_name}' must be a non-empty file path string"]
    if not value or not value.strip() or value != value.strip():
        return [f"{loc}: '{field_name}' must be a non-empty file path without leading/trailing whitespace"]
    if "\x00" in value or "\n" in value or "\r" in value:
        return [f"{loc}: '{field_name}' contains invalid control characters"]
    if "\\" in value:
        return [f"{loc}: '{field_name}' must use forward slashes ('/'), not backslashes: '{value}'"]

    if scope == "project":
        if value == "~" or value.startswith("~/") or value.startswith("~"):
            return [
                f"{loc}: '{field_name}' must be a repo-relative path "
                f"(home-relative '~/' paths are only allowed in global flow-config): '{value}'"
            ]
        return validate_safe_relative_path(
            value,
            field_name=field_name,
            allow_subdirs=True,
            source=source,
            line_no=line_no,
        )

    if scope == "global":
        if value in ("~", "~/"):
            return [f"{loc}: '{field_name}' must specify a relative file path after '~/': '{value}'"]
        if value.startswith("~/"):
            return validate_safe_relative_path(
                value[2:],
                field_name=field_name,
                allow_subdirs=True,
                source=source,
                line_no=line_no,
            )
        if value.startswith("~"):
            return [
                f"{loc}: '{field_name}' must be relative to the global config directory or start with '~/': '{value}'"
            ]
        return validate_safe_relative_path(
            value,
            field_name=field_name,
            allow_subdirs=True,
            source=source,
            line_no=line_no,
        )

    return [f"{loc}: Unknown scope '{scope}' for '{field_name}'"]


def resolve_subagent_file_path(
    raw_path: str,
    *,
    scope: str,
    global_path: Path,
    openspec_dir: Path | None,
) -> Path:
    """Resolve a validated subagent instruction file path safely within its scope root."""
    if scope == "project":
        base = openspec_dir.parent.resolve() if openspec_dir is not None else Path.cwd().resolve()
        candidate = (base / raw_path).resolve()
    elif scope == "global":
        if raw_path.startswith("~/"):
            base = Path.home().resolve()
            candidate = (base / raw_path[2:]).resolve()
        else:
            base = global_path.parent.resolve()
            candidate = (base / raw_path).resolve()
    else:
        raise FlowConfigError(f"Unknown subagent file scope '{scope}'")

    try:
        candidate.relative_to(base)
    except ValueError as exc:
        raise FlowConfigError(
            f"Subagent file path '{raw_path}' ({scope} scope) resolves outside allowed root {base}: {candidate}"
        ) from exc
    return candidate


def validate_config_layer(
    data: dict[str, Any],
    *,
    source: str = "<memory>",
    line_map: dict[str, int] | None = None,
    require_complete: bool = False,
    scope: str = "project",
) -> list[str]:
    """Validate a single flow-config layer (or merged config when require_complete=True)."""
    errors: list[str] = []
    lines = line_map or {}

    def _line(key: str) -> int:
        return lines.get(key, 1)

    if not isinstance(data, dict):
        return [f"{source}:1: Top-level flow-config must be a YAML mapping"]

    for key in data.keys():
        if key not in ALLOWED_TOP_KEYS:
            errors.append(
                f"{source}:{_line(key)}: Unknown top-level key '{key}' "
                f"(allowed: {', '.join(sorted(ALLOWED_TOP_KEYS))})"
            )

    if "version" in data:
        version = data["version"]
        if isinstance(version, bool) or not isinstance(version, int) or version != SCHEMA_VERSION:
            errors.append(
                f"{source}:{_line('version')}: Invalid 'version' ({version!r}); expected integer {SCHEMA_VERSION}"
            )
    elif require_complete:
        errors.append(f"{source}:1: Missing required top-level key 'version'")

    if "docs" in data:
        docs = data["docs"]
        if not isinstance(docs, dict):
            errors.append(f"{source}:{_line('docs')}: 'docs' must be a YAML mapping")
        else:
            for key, val in docs.items():
                dotted = f"docs.{key}"
                lno = _line(dotted)
                if key not in ALLOWED_DOCS_KEYS:
                    errors.append(
                        f"{source}:{lno}: Unknown key '{dotted}' "
                        f"(allowed: {', '.join(f'docs.{k}' for k in DOCS_FIELD_ORDER)})"
                    )
                    continue

                if key == "capture":
                    if not isinstance(val, str) or val not in VALID_CAPTURE_MODES:
                        errors.append(
                            f"{source}:{lno}: Invalid 'docs.capture' ({val!r}); "
                            f"allowed values: {', '.join(VALID_CAPTURE_MODES)}"
                        )
                elif key == "writer_band":
                    if not isinstance(val, str) or val not in VALID_WRITER_BANDS:
                        extra = (
                            " (verifier/ceiling are disallowed for doc writers)"
                            if val in DISALLOWED_WRITER_BANDS
                            else ""
                        )
                        errors.append(
                            f"{source}:{lno}: Invalid 'docs.writer_band' ({val!r}); "
                            f"allowed values: {', '.join(VALID_WRITER_BANDS)}{extra}"
                        )
                elif key == "exclude_internal":
                    if not isinstance(val, bool):
                        errors.append(
                            f"{source}:{lno}: 'docs.exclude_internal' must be a boolean (true or false)"
                        )
                elif key == "manual_dir":
                    errors.extend(
                        validate_safe_relative_path(
                            val,
                            field_name="docs.manual_dir",
                            allow_subdirs=True,
                            source=source,
                            line_no=lno,
                        )
                    )
                elif key == "template_path":
                    errors.extend(
                        validate_safe_relative_path(
                            val,
                            field_name="docs.template_path",
                            allow_subdirs=True,
                            source=source,
                            line_no=lno,
                        )
                    )
                elif key == "index_file":
                    errors.extend(
                        validate_safe_relative_path(
                            val,
                            field_name="docs.index_file",
                            allow_subdirs=False,
                            source=source,
                            line_no=lno,
                        )
                    )

            if require_complete:
                for req_key in DOCS_FIELD_ORDER:
                    if req_key not in docs:
                        errors.append(f"{source}:{_line('docs')}: Missing required key 'docs.{req_key}'")
    elif require_complete:
        errors.append(f"{source}:1: Missing required top-level key 'docs'")

    if "subagents" in data:
        subagents = data["subagents"]
        if not isinstance(subagents, dict):
            errors.append(f"{source}:{_line('subagents')}: 'subagents' must be a YAML mapping")
        else:
            for role, role_cfg in subagents.items():
                role_dotted = f"subagents.{role}"
                role_line = _line(role_dotted)
                if role not in ALLOWED_SUBAGENT_ROLES:
                    errors.append(
                        f"{source}:{role_line}: Unknown subagent role '{role}' "
                        f"(allowed: {', '.join(SUBAGENT_ROLES)})"
                    )
                    continue
                if not isinstance(role_cfg, dict):
                    errors.append(f"{source}:{role_line}: '{role_dotted}' must be a YAML mapping")
                    continue
                for field_name, field_val in role_cfg.items():
                    field_dotted = f"{role_dotted}.{field_name}"
                    field_line = _line(field_dotted)
                    if field_name not in ALLOWED_SUBAGENT_FIELDS:
                        errors.append(
                            f"{source}:{field_line}: Unknown key '{field_dotted}' "
                            f"(allowed: {', '.join(SUBAGENT_FIELD_ORDER)})"
                        )
                        continue
                    if not isinstance(field_val, list):
                        errors.append(
                            f"{source}:{field_line}: '{field_dotted}' must be a YAML list of strings"
                        )
                        continue
                    for idx, item in enumerate(field_val):
                        item_dotted = f"{field_dotted}[{idx}]"
                        item_line = lines.get(item_dotted, field_line)
                        if field_name == "instructions":
                            if not isinstance(item, str) or not item.strip():
                                errors.append(
                                    f"{source}:{item_line}: '{item_dotted}' must be a non-empty string"
                                )
                            elif "\x00" in item:
                                errors.append(
                                    f"{source}:{item_line}: '{item_dotted}' contains invalid control characters"
                                )
                        elif field_name == "files":
                            errors.extend(
                                validate_subagent_file_path(
                                    item,
                                    scope=scope,
                                    field_name=item_dotted,
                                    source=source,
                                    line_no=item_line,
                                )
                            )

    return errors


def validate_subagent_files_exist(
    layer_data: dict[str, Any] | None,
    *,
    scope: str,
    source: str,
    line_map: dict[str, int] | None,
    global_path: Path,
    openspec_dir: Path | None,
    roles: tuple[str, ...] | None = None,
) -> list[str]:
    """Verify every configured subagent file path in a layer resolves to an existing regular file."""
    if not layer_data:
        return []
    subagents = layer_data.get("subagents")
    if not isinstance(subagents, dict):
        return []

    errors: list[str] = []
    lines = line_map or {}
    target_roles = roles if roles is not None else SUBAGENT_ROLES

    for role in target_roles:
        role_cfg = subagents.get(role)
        if not isinstance(role_cfg, dict):
            continue
        files = role_cfg.get("files")
        if not isinstance(files, list):
            continue
        for idx, raw_path in enumerate(files):
            item_dotted = f"subagents.{role}.files[{idx}]"
            lno = lines.get(item_dotted, lines.get(f"subagents.{role}.files", 1))
            try:
                resolved = resolve_subagent_file_path(
                    raw_path,
                    scope=scope,
                    global_path=global_path,
                    openspec_dir=openspec_dir,
                )
            except FlowConfigError as exc:
                errors.append(f"{source}:{lno}: {exc}")
                continue
            if not resolved.is_file():
                errors.append(
                    f"{source}:{lno}: Referenced subagent instruction file not found: "
                    f"'{raw_path}' (resolved: {resolved})"
                )
    return errors


# ---------------------------------------------------------------------------
# Layered loading & provenance
# ---------------------------------------------------------------------------


def _load_and_validate_file(
    path: Path, *, scope: str = "project"
) -> tuple[dict[str, Any] | None, dict[str, int], list[str]]:
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        return None, {}, [f"{path}:1: Failed to read config file: {exc}"]

    data, line_map, parse_errors = parse_config_yaml(raw, source=str(path))
    if parse_errors:
        return None, line_map, parse_errors

    schema_errors = validate_config_layer(
        data, source=str(path), line_map=line_map, require_complete=False, scope=scope
    )
    if schema_errors:
        return None, line_map, schema_errors
    return data, line_map, []


def merge_layers(
    global_layer: dict[str, Any] | None,
    project_layer: dict[str, Any] | None,
) -> tuple[dict[str, Any], dict[str, str]]:
    """Merge default < global < sparse project layers and return (config, provenance)."""
    merged = copy.deepcopy(DEFAULT_CONFIG)
    provenance = {f"docs.{key}": "default" for key in DOCS_FIELD_ORDER}

    for layer_name, layer_data in (("global", global_layer), ("project", project_layer)):
        if not layer_data:
            continue
        docs = layer_data.get("docs")
        if isinstance(docs, dict):
            for key, val in docs.items():
                if key in ALLOWED_DOCS_KEYS:
                    merged["docs"][key] = copy.deepcopy(val)
                    provenance[f"docs.{key}"] = layer_name

    return merged, provenance


def load_effective_config(
    openspec_dir: Path | None,
    *,
    global_path: Path | None = None,
) -> EffectiveConfig:
    """Load and merge global + project flow-config.yaml files with provenance."""
    resolved_global = resolve_global_config_path(global_path)
    project_path = (openspec_dir / "flow-config.yaml").resolve() if openspec_dir is not None else None

    errors: list[str] = []
    checked_paths: list[Path] = []
    active_sources: list[Path] = []
    global_layer: dict[str, Any] | None = None
    project_layer: dict[str, Any] | None = None
    global_lines: dict[str, int] = {}
    project_lines: dict[str, int] = {}

    if resolved_global.is_file():
        checked_paths.append(resolved_global)
        g_data, g_lines, g_errs = _load_and_validate_file(resolved_global, scope="global")
        global_lines = g_lines
        if g_errs:
            errors.extend(g_errs)
        else:
            global_layer = g_data
            active_sources.append(resolved_global)

    if project_path is not None and project_path.is_file():
        checked_paths.append(project_path)
        p_data, p_lines, p_errs = _load_and_validate_file(project_path, scope="project")
        project_lines = p_lines
        if p_errs:
            errors.extend(p_errs)
        else:
            project_layer = p_data
            active_sources.append(project_path)

    merged, provenance = merge_layers(global_layer, project_layer)
    if not errors:
        errors.extend(validate_config_layer(merged, source="<merged>", require_complete=True))

    return EffectiveConfig(
        config=merged,
        configured=bool(checked_paths),
        active_sources=active_sources,
        global_path=resolved_global,
        project_path=project_path,
        errors=errors,
        checked_paths=checked_paths,
        provenance=provenance,
        global_layer=global_layer,
        project_layer=project_layer,
        global_lines=global_lines,
        project_lines=project_lines,
        openspec_dir=openspec_dir,
    )


def resolve_role_instructions(
    effective: EffectiveConfig,
    role: str,
    *,
    check_exists: bool = True,
) -> dict[str, Any]:
    """Compose effective subagent instructions & files additively for a dispatchable role."""
    if role not in DISPATCH_ROLES:
        raise FlowConfigError(
            f"Invalid subagent role '{role}'; allowed roles: {', '.join(DISPATCH_ROLES)}"
        )

    if check_exists:
        exist_errors: list[str] = []
        exist_errors.extend(
            validate_subagent_files_exist(
                effective.global_layer,
                scope="global",
                source=str(effective.global_path),
                line_map=effective.global_lines,
                global_path=effective.global_path,
                openspec_dir=effective.openspec_dir,
                roles=("all", role),
            )
        )
        if effective.project_path is not None:
            exist_errors.extend(
                validate_subagent_files_exist(
                    effective.project_layer,
                    scope="project",
                    source=str(effective.project_path),
                    line_map=effective.project_lines,
                    global_path=effective.global_path,
                    openspec_dir=effective.openspec_dir,
                    roles=("all", role),
                )
            )
        if exist_errors:
            raise FlowConfigError(
                "Missing or invalid subagent instruction file(s):\n- " + "\n- ".join(exist_errors)
            )

    instructions: list[str] = []
    files: list[str] = []
    instruction_entries: list[dict[str, str]] = []
    file_entries: list[dict[str, str]] = []
    seen_instructions: set[str] = set()
    seen_files: set[str] = set()

    composition_order = (
        ("global", effective.global_layer, "all"),
        ("project", effective.project_layer, "all"),
        ("global", effective.global_layer, role),
        ("project", effective.project_layer, role),
    )

    for layer_name, layer_data, role_key in composition_order:
        if not layer_data:
            continue
        subagents = layer_data.get("subagents")
        if not isinstance(subagents, dict):
            continue
        role_cfg = subagents.get(role_key)
        if not isinstance(role_cfg, dict):
            continue

        raw_instructions = role_cfg.get("instructions")
        if isinstance(raw_instructions, list):
            for text in raw_instructions:
                if text not in seen_instructions:
                    seen_instructions.add(text)
                    instructions.append(text)
                    instruction_entries.append(
                        {"text": text, "layer": layer_name, "role": role_key}
                    )

        raw_files = role_cfg.get("files")
        if isinstance(raw_files, list):
            for raw_path in raw_files:
                resolved_path = str(
                    resolve_subagent_file_path(
                        raw_path,
                        scope=layer_name,
                        global_path=effective.global_path,
                        openspec_dir=effective.openspec_dir,
                    )
                )
                if resolved_path not in seen_files:
                    seen_files.add(resolved_path)
                    files.append(resolved_path)
                    file_entries.append(
                        {
                            "path": raw_path,
                            "resolved_path": resolved_path,
                            "layer": layer_name,
                            "role": role_key,
                        }
                    )

    return {
        "instructions": instructions,
        "files": files,
        "instruction_entries": instruction_entries,
        "file_entries": file_entries,
    }


def resolve_all_role_instructions(
    effective: EffectiveConfig,
    *,
    check_exists: bool = True,
) -> dict[str, dict[str, Any]]:
    """Resolve additive instructions & files for all dispatchable subagent roles."""
    if check_exists:
        exist_errors: list[str] = []
        exist_errors.extend(
            validate_subagent_files_exist(
                effective.global_layer,
                scope="global",
                source=str(effective.global_path),
                line_map=effective.global_lines,
                global_path=effective.global_path,
                openspec_dir=effective.openspec_dir,
            )
        )
        if effective.project_path is not None:
            exist_errors.extend(
                validate_subagent_files_exist(
                    effective.project_layer,
                    scope="project",
                    source=str(effective.project_path),
                    line_map=effective.project_lines,
                    global_path=effective.global_path,
                    openspec_dir=effective.openspec_dir,
                )
            )
        if exist_errors:
            raise FlowConfigError(
                "Missing or invalid subagent instruction file(s):\n- " + "\n- ".join(exist_errors)
            )
    return {
        role: resolve_role_instructions(effective, role, check_exists=False)
        for role in DISPATCH_ROLES
    }


# ---------------------------------------------------------------------------
# Mutation helpers
# ---------------------------------------------------------------------------


def _resolve_scope_target(
    is_project: bool,
    openspec_dir: Path | None,
    global_path: Path | None,
) -> tuple[str, Path]:
    if is_project:
        if openspec_dir is None:
            raise FlowConfigError(
                "Could not locate an 'openspec/' directory. Run inside an OpenSpec repo or pass --openspec-dir."
            )
        return "project", (openspec_dir / "flow-config.yaml").resolve()
    return "global", resolve_global_config_path(global_path)


def _coerce_field_value(field: str, raw_value: str) -> Any:
    if field == "exclude_internal":
        lowered = raw_value.strip().lower()
        if lowered == "true":
            return True
        if lowered == "false":
            return False
        raise FlowConfigError(
            f"Invalid boolean value '{raw_value}' for 'docs.exclude_internal'; expected 'true' or 'false'"
        )
    return raw_value


def _valid_key_examples(allow_sections: bool = False) -> str:
    docs_keys = ", ".join(f"docs.{f}" for f in DOCS_FIELD_ORDER)
    sub_keys = "subagents.<role>.{instructions,files}"
    roles = "|".join(SUBAGENT_ROLES)
    if allow_sections:
        return f"docs, {docs_keys}, subagents, subagents.<role>, {sub_keys} (role in {roles})"
    return f"{docs_keys}, {sub_keys} (role in {roles})"


def _parse_key_path(
    key: str, *, allow_sections: bool = False
) -> tuple[str, str | None, str | None]:
    parts = key.split(".")
    if parts[0] == "docs":
        if len(parts) == 1 and allow_sections:
            return ("docs", None, None)
        if len(parts) == 2 and parts[1] in ALLOWED_DOCS_KEYS:
            return ("docs", parts[1], None)
    elif parts[0] == "subagents":
        if len(parts) == 1 and allow_sections:
            return ("subagents", None, None)
        if len(parts) == 2 and allow_sections and parts[1] in ALLOWED_SUBAGENT_ROLES:
            return ("subagents", parts[1], None)
        if (
            len(parts) == 3
            and parts[1] in ALLOWED_SUBAGENT_ROLES
            and parts[2] in ALLOWED_SUBAGENT_FIELDS
        ):
            return ("subagents", parts[1], parts[2])
    raise FlowConfigError(
        f"Unknown key '{key}'; valid keys are: {_valid_key_examples(allow_sections=allow_sections)}"
    )


def _validate_candidate_and_merge(
    scope: str,
    target: Path,
    candidate: dict[str, Any] | None,
    openspec_dir: Path | None,
    *,
    global_path: Path | None,
    sparse: bool,
) -> str | None:
    """Validate mutated layer and resulting merged config in memory; return rendered YAML or None."""
    rendered: str | None = None
    if candidate is not None:
        layer_errs = validate_config_layer(
            candidate, source=str(target), require_complete=False, scope=scope
        )
        if layer_errs:
            raise FlowConfigError("Validation failed:\n- " + "\n- ".join(layer_errs))
        rendered = render_config_yaml(candidate, sparse=sparse)
        parsed, line_map, parse_errs = parse_config_yaml(rendered, source=str(target))
        if parse_errs:
            raise FlowConfigError("Rendered YAML failed to parse:\n- " + "\n- ".join(parse_errs))
        rt_errs = validate_config_layer(
            parsed, source=str(target), line_map=line_map, require_complete=False, scope=scope
        )
        if rt_errs:
            raise FlowConfigError("Rendered YAML failed validation:\n- " + "\n- ".join(rt_errs))

    # Load sibling layer to verify full merged config
    resolved_global = resolve_global_config_path(global_path)
    project_path = (openspec_dir / "flow-config.yaml").resolve() if openspec_dir is not None else None

    other_global: dict[str, Any] | None = None
    other_project: dict[str, Any] | None = None
    if scope == "global":
        other_global = candidate
        if project_path is not None and project_path.is_file():
            p_data, _, p_errs = _load_and_validate_file(project_path, scope="project")
            if p_errs:
                raise FlowConfigError("Existing project flow-config is invalid:\n- " + "\n- ".join(p_errs))
            other_project = p_data
    else:
        other_project = candidate
        if resolved_global.is_file():
            g_data, _, g_errs = _load_and_validate_file(resolved_global, scope="global")
            if g_errs:
                raise FlowConfigError("Existing global flow-config is invalid:\n- " + "\n- ".join(g_errs))
            other_global = g_data

    merged, _ = merge_layers(other_global, other_project)
    merged_errs = validate_config_layer(merged, source="<merged>", require_complete=True)
    if merged_errs:
        raise FlowConfigError("Merged config validation failed:\n- " + "\n- ".join(merged_errs))

    return rendered


# ---------------------------------------------------------------------------
# Brownfield / greenfield documentation detection
# ---------------------------------------------------------------------------


def render_manual_template(headings: tuple[str, ...] | list[str], *, mode: str) -> str:
    """Render a deterministic Markdown topic starter template."""
    lines = [
        "# <Topic Title>",
        "",
        "<!-- User's Manual topic template (" + mode + ") -->",
        "<!-- Audience: End-user experience only. Document user-facing workflows, commands, configuration, examples, and troubleshooting. Do NOT include internal implementation details (internal modules, class/function names, private helpers, code architecture, or internal file paths) unless explicitly overridden. -->",
        "",
    ]
    for heading in headings:
        lines.append(f"## {heading}")
        lines.append("")
        hint = GREENFIELD_SECTION_HINTS.get(
            heading,
            f"Document user-facing {heading.lower()} details for this topic (no internal implementation details).",
        )
        lines.append(f"<!-- {hint} -->")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _is_ignored_doc_relpath(rel_posix: str) -> bool:
    parts = PurePosixPath(rel_posix).parts
    if not parts:
        return True
    if any(part.startswith(".") for part in parts):
        return True
    if len(parts) >= 2 and parts[0] == "docs" and parts[1] == "benchmarks":
        return True
    if any(part in ("node_modules", "__pycache__", ".git") for part in parts):
        return True
    return False


def _extract_h2_headings(md_path: Path) -> list[str]:
    headings: list[str] = []
    try:
        text = md_path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return headings
    in_fence = False
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = _H2_HEADING_RE.match(raw_line)
        if match:
            title = match.group(1).strip()
            if title:
                headings.append(title)
    return headings


def detect_docs_layout(repo_root: Path) -> dict[str, Any]:
    """Classify a repo as brownfield or greenfield and propose a User's Manual layout."""
    root = repo_root.resolve()
    has_readme = (root / "README.md").is_file()

    static_site_markers: list[str] = []
    for marker in STATIC_SITE_FILES:
        if (root / marker).is_file():
            static_site_markers.append(marker)
    for marker_dir in STATIC_SITE_DIRS:
        if (root / marker_dir).is_dir():
            static_site_markers.append(marker_dir)

    discovered_files: list[str] = []
    dir_counts: Counter[str] = Counter()

    for cand in CANDIDATE_DOC_DIRS:
        cand_dir = root / cand
        if not cand_dir.is_dir():
            continue
        for path in sorted(cand_dir.rglob("*")):
            if not path.is_file():
                continue
            if path.suffix.lower() not in (".md", ".mdx"):
                continue
            rel_posix = path.relative_to(root).as_posix()
            if _is_ignored_doc_relpath(rel_posix):
                continue
            discovered_files.append(rel_posix)
            parent_rel = path.parent.relative_to(root).as_posix()
            dir_counts[parent_rel] += 1

    is_brownfield = bool(discovered_files) or bool(static_site_markers)

    if not is_brownfield:
        headings = list(GREENFIELD_HEADINGS)
        return {
            "mode": "greenfield",
            "repo_root": str(root),
            "has_readme": has_readme,
            "static_site_markers": [],
            "discovered_files": [],
            "recommended": {
                "manual_dir": DEFAULT_CONFIG["docs"]["manual_dir"],
                "index_file": DEFAULT_CONFIG["docs"]["index_file"],
                "template_path": DEFAULT_CONFIG["docs"]["template_path"],
            },
            "headings": headings,
            "template_preview": render_manual_template(headings, mode="greenfield"),
        }

    # Brownfield: infer manual_dir, index_file, and headings
    if dir_counts:
        def _dir_rank(item: tuple[str, int]) -> tuple[int, int, str]:
            dpath, count = item
            pref_idx = PREFERRED_MANUAL_DIRS.index(dpath) if dpath in PREFERRED_MANUAL_DIRS else len(PREFERRED_MANUAL_DIRS)
            return (-count, pref_idx, dpath)

        manual_dir = sorted(dir_counts.items(), key=_dir_rank)[0][0]
    elif (root / "docs").is_dir():
        manual_dir = "docs"
    else:
        manual_dir = DEFAULT_CONFIG["docs"]["manual_dir"]

    manual_dir_path = root / manual_dir
    index_file = DEFAULT_CONFIG["docs"]["index_file"]
    for candidate_index in INDEX_FILE_CANDIDATES:
        if (manual_dir_path / candidate_index).is_file():
            index_file = candidate_index
            break

    # Collect H2 headings from files inside inferred manual_dir (excluding index_file if other files exist)
    manual_files = [
        f for f in discovered_files if PurePosixPath(f).parent.as_posix() == manual_dir
    ]
    topic_files = [
        f for f in manual_files if PurePosixPath(f).name != index_file
    ] or manual_files or discovered_files

    heading_counts: Counter[str] = Counter()
    heading_first_seen: dict[str, int] = {}
    heading_display: dict[str, str] = {}
    seen_order = 0
    for rel_file in topic_files:
        for h in _extract_h2_headings(root / rel_file):
            norm = h.lower()
            heading_counts[norm] += 1
            if norm not in heading_first_seen:
                heading_first_seen[norm] = seen_order
                heading_display[norm] = h
                seen_order += 1

    if len(heading_counts) >= 2:
        ordered_norms = sorted(
            heading_counts.keys(),
            key=lambda n: (-heading_counts[n], heading_first_seen[n]),
        )[:8]
        headings = [heading_display[n] for n in ordered_norms]
    else:
        headings = list(GREENFIELD_HEADINGS)

    return {
        "mode": "brownfield",
        "repo_root": str(root),
        "has_readme": has_readme,
        "static_site_markers": static_site_markers,
        "discovered_files": discovered_files,
        "recommended": {
            "manual_dir": manual_dir,
            "index_file": index_file,
            "template_path": DEFAULT_CONFIG["docs"]["template_path"],
        },
        "headings": headings,
        "template_preview": render_manual_template(headings, mode="brownfield"),
    }


# ---------------------------------------------------------------------------
# Output & CLI subcommands
# ---------------------------------------------------------------------------


def emit_output(payload: dict[str, Any], text: str, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(text)


def cmd_show(
    args: argparse.Namespace,
    openspec_dir: Path | None,
    global_path: Path | None,
    as_json: bool,
) -> int:
    effective = load_effective_config(openspec_dir, global_path=global_path)
    if effective.errors:
        raise FlowConfigError("Invalid active flow-config:\n- " + "\n- ".join(effective.errors))

    show_layers = bool(args.layers)
    sources = [str(p) for p in effective.active_sources]
    project_path_str = str(effective.project_path) if effective.project_path is not None else None
    docs = copy.deepcopy(effective.config["docs"])
    provenance = dict(effective.provenance)
    resolved_subagents = resolve_all_role_instructions(effective, check_exists=False)

    payload: dict[str, Any] = {
        "version": effective.config["version"],
        "configured": effective.configured,
        "sources": sources,
        "global_path": str(effective.global_path),
        "project_path": project_path_str,
        "docs": docs,
        "subagents": resolved_subagents,
    }
    if show_layers:
        payload["provenance"] = provenance
        payload["subagent_layers"] = {
            "global": copy.deepcopy((effective.global_layer or {}).get("subagents") or {}),
            "project": copy.deepcopy((effective.project_layer or {}).get("subagents") or {}),
        }

    status_label = "configured" if effective.configured else "unconfigured (built-in defaults)"
    sources_label = ", ".join(sources) if sources else "none"
    lines = [
        f"Status: {status_label}",
        f"Active sources: {sources_label}",
        f"Global path: {effective.global_path}",
        f"Project path: {project_path_str if project_path_str is not None else 'none'}",
        "",
    ]
    if show_layers:
        lines.extend(
            [
                "| Key | Value | Layer |",
                "| --- | --- | --- |",
            ]
        )
        for key in DOCS_FIELD_ORDER:
            dotted = f"docs.{key}"
            val_str = "true" if docs[key] is True else ("false" if docs[key] is False else str(docs[key]))
            lines.append(f"| {dotted} | {val_str} | {provenance.get(dotted, 'default')} |")
    else:
        lines.extend(
            [
                "| Key | Value |",
                "| --- | --- |",
            ]
        )
        for key in DOCS_FIELD_ORDER:
            dotted = f"docs.{key}"
            val_str = "true" if docs[key] is True else ("false" if docs[key] is False else str(docs[key]))
            lines.append(f"| {dotted} | {val_str} |")

    any_subagents = any(
        resolved_subagents[role]["instructions"] or resolved_subagents[role]["files"]
        for role in DISPATCH_ROLES
    )
    lines.append("")
    if not any_subagents:
        lines.append("Subagent instructions: none configured")
    else:
        lines.append("Subagent instructions:")
        for role in DISPATCH_ROLES:
            entry = resolved_subagents[role]
            if not entry["instructions"] and not entry["files"]:
                continue
            lines.append(
                f"- {role}: {len(entry['instructions'])} instruction(s), {len(entry['files'])} file(s)"
            )
            if show_layers:
                for inst in entry["instruction_entries"]:
                    lines.append(f"  - [{inst['layer']}/{inst['role']}] {inst['text']}")
                for f_item in entry["file_entries"]:
                    lines.append(
                        f"  - [{f_item['layer']}/{f_item['role']}] file: {f_item['path']} -> {f_item['resolved_path']}"
                    )

    emit_output(payload, "\n".join(lines), as_json)
    return 0


def cmd_resolve(
    args: argparse.Namespace,
    openspec_dir: Path | None,
    global_path: Path | None,
    as_json: bool,
) -> int:
    effective = load_effective_config(openspec_dir, global_path=global_path)
    if effective.errors:
        raise FlowConfigError("Invalid active flow-config:\n- " + "\n- ".join(effective.errors))

    docs = copy.deepcopy(effective.config["docs"])
    provenance = dict(effective.provenance)

    override_capture = args.override_capture
    if override_capture is not None:
        if override_capture not in VALID_CAPTURE_MODES:
            raise FlowConfigError(
                f"Invalid --override-capture '{override_capture}'; "
                f"allowed values: {', '.join(VALID_CAPTURE_MODES)}"
            )
        docs["capture"] = override_capture
        provenance["docs.capture"] = "session"

    target_role = getattr(args, "role", None)
    if target_role is not None and target_role not in DISPATCH_ROLES:
        raise FlowConfigError(
            f"Invalid --role '{target_role}'; allowed values: {', '.join(DISPATCH_ROLES)}"
        )

    capture_source = provenance["docs.capture"]
    payload: dict[str, Any] = {
        "capture": docs["capture"],
        "capture_source": capture_source,
        "manual_dir": docs["manual_dir"],
        "template_path": docs["template_path"],
        "index_file": docs["index_file"],
        "exclude_internal": docs["exclude_internal"],
        "writer_band": docs["writer_band"],
        "configured": effective.configured,
        "sources": [str(p) for p in effective.active_sources],
        "provenance": provenance,
    }
    exclude_str = "true" if docs["exclude_internal"] else "false"
    text_lines = [
        f"capture={docs['capture']} (source={capture_source}), "
        f"manual_dir={docs['manual_dir']}, "
        f"template_path={docs['template_path']}, "
        f"index_file={docs['index_file']}, "
        f"exclude_internal={exclude_str}, "
        f"writer_band={docs['writer_band']}"
    ]

    if target_role is not None:
        role_data = resolve_role_instructions(effective, target_role, check_exists=True)
        payload["role"] = target_role
        payload["instructions"] = role_data["instructions"]
        payload["files"] = role_data["files"]
        payload["instruction_entries"] = role_data["instruction_entries"]
        payload["file_entries"] = role_data["file_entries"]
        text_lines.append(
            f"role={target_role}: {len(role_data['instructions'])} instruction(s), "
            f"{len(role_data['files'])} file(s)"
        )
        for inst in role_data["instruction_entries"]:
            text_lines.append(f"  - [{inst['layer']}/{inst['role']}] {inst['text']}")
        for f_item in role_data["file_entries"]:
            text_lines.append(
                f"  - [{f_item['layer']}/{f_item['role']}] file: {f_item['resolved_path']}"
            )
    else:
        subagents_data = resolve_all_role_instructions(effective, check_exists=True)
        payload["subagents"] = subagents_data

    emit_output(payload, "\n".join(text_lines), as_json)
    return 0


def cmd_validate(
    args: argparse.Namespace,
    openspec_dir: Path | None,
    global_path: Path | None,
    as_json: bool,
) -> int:
    errors: list[str] = []
    checked_paths: list[str] = []
    configured = False
    strict = bool(args.strict)

    if args.path is not None:
        target = Path(args.path).expanduser()
        checked_paths.append(str(target))
        if not target.exists() or not target.is_file():
            errors.append(f"{target}:1: Flow-config file not found")
        else:
            configured = True
            resolved_target = target.resolve()
            resolved_global = resolve_global_config_path(global_path)
            if openspec_dir is not None and resolved_target == (openspec_dir / "flow-config.yaml").resolve():
                path_scope = "project"
                effective_openspec = openspec_dir
            elif resolved_target == resolved_global:
                path_scope = "global"
                effective_openspec = openspec_dir
            elif resolved_target.parent.name == "openspec":
                path_scope = "project"
                effective_openspec = resolved_target.parent
            else:
                path_scope = "global"
                effective_openspec = openspec_dir

            file_data, file_lines, file_errors = _load_and_validate_file(target, scope=path_scope)
            errors.extend(file_errors)
            if strict and not file_errors and file_data is not None:
                errors.extend(
                    validate_subagent_files_exist(
                        file_data,
                        scope=path_scope,
                        source=str(target),
                        line_map=file_lines,
                        global_path=resolved_target if path_scope == "global" else resolved_global,
                        openspec_dir=effective_openspec,
                    )
                )
    else:
        effective = load_effective_config(openspec_dir, global_path=global_path)
        checked_paths = [str(p) for p in effective.checked_paths]
        configured = effective.configured
        errors.extend(effective.errors)
        if strict and not errors:
            errors.extend(
                validate_subagent_files_exist(
                    effective.global_layer,
                    scope="global",
                    source=str(effective.global_path),
                    line_map=effective.global_lines,
                    global_path=effective.global_path,
                    openspec_dir=effective.openspec_dir,
                )
            )
            if effective.project_path is not None:
                errors.extend(
                    validate_subagent_files_exist(
                        effective.project_layer,
                        scope="project",
                        source=str(effective.project_path),
                        line_map=effective.project_lines,
                        global_path=effective.global_path,
                        openspec_dir=effective.openspec_dir,
                    )
                )

    ok = len(errors) == 0
    payload = {
        "ok": ok,
        "errors": errors,
        "checked_paths": checked_paths,
        "configured": configured,
    }
    if ok:
        if checked_paths:
            text = f"Validation passed ({len(checked_paths)} flow-config file(s) checked)."
        else:
            text = "Validation passed (built-in default flow-config; no config files on disk)."
    else:
        lines = [f"Validation failed with {len(errors)} error(s):"]
        for err in errors:
            lines.append(f"- {err}")
        text = "\n".join(lines)

    emit_output(payload, text, as_json)
    return 0 if ok else 1


def cmd_init(
    args: argparse.Namespace,
    openspec_dir: Path | None,
    global_path: Path | None,
    as_json: bool,
) -> int:
    scope, target = _resolve_scope_target(bool(args.project), openspec_dir, global_path)
    dry_run = bool(args.dry_run)
    existed = target.exists()

    if existed and not args.force:
        raise FlowConfigError(
            f"Flow-config file already exists at {target}. Pass --force to overwrite."
        )

    candidate = copy.deepcopy(DEFAULT_CONFIG)
    rendered_yaml = _validate_candidate_and_merge(
        scope,
        target,
        candidate,
        openspec_dir,
        global_path=global_path,
        sparse=False,
    )
    assert rendered_yaml is not None

    if not dry_run:
        atomic_write_text(target, rendered_yaml)

    payload = {
        "path": str(target),
        "scope": scope,
        "created": not existed,
        "overwritten": existed,
        "dry_run": dry_run,
        "valid": True,
        "yaml": rendered_yaml,
    }
    if dry_run:
        action = "overwrite" if existed else "create"
        text = f"[dry-run] Would {action} {scope} flow-config at {target}\n\n{rendered_yaml.rstrip()}"
    else:
        action = "Overwrote" if existed else "Created"
        text = f"{action} {scope} flow-config at {target}"
    emit_output(payload, text, as_json)
    return 0


def cmd_set(
    args: argparse.Namespace,
    openspec_dir: Path | None,
    global_path: Path | None,
    as_json: bool,
) -> int:
    scope, target = _resolve_scope_target(bool(args.project), openspec_dir, global_path)
    dry_run = bool(args.dry_run)
    do_append = bool(getattr(args, "append", False))
    do_remove = bool(getattr(args, "remove", False))
    raw_values: list[str] = list(args.values)
    section, part1, part2 = _parse_key_path(args.key, allow_sections=False)

    if section == "docs":
        assert part1 is not None
        if do_append or do_remove:
            raise FlowConfigError(
                f"--append and --remove are only supported for list keys "
                f"(subagents.<role>.instructions / subagents.<role>.files), not '{args.key}'"
            )
        if len(raw_values) != 1:
            raise FlowConfigError(
                f"Key '{args.key}' expects exactly 1 value, got {len(raw_values)}"
            )
        coerced: Any = _coerce_field_value(part1, raw_values[0])

        if target.is_file():
            existing, _, errs = _load_and_validate_file(target, scope=scope)
            if errs:
                raise FlowConfigError("Existing flow-config is invalid:\n- " + "\n- ".join(errs))
            candidate = copy.deepcopy(existing) if existing is not None else {}
        else:
            candidate = {"version": SCHEMA_VERSION, "docs": {}}

        candidate.setdefault("version", SCHEMA_VERSION)
        if not isinstance(candidate.get("docs"), dict):
            candidate["docs"] = {}
        candidate["docs"][part1] = coerced

        rendered_yaml = _validate_candidate_and_merge(
            scope,
            target,
            candidate,
            openspec_dir,
            global_path=global_path,
            sparse=(scope == "project"),
        )
        assert rendered_yaml is not None

        if not dry_run:
            atomic_write_text(target, rendered_yaml)

        payload = {
            "path": str(target),
            "scope": scope,
            "key": args.key,
            "value": coerced,
            "changed": True,
            "deleted": False,
            "dry_run": dry_run,
            "valid": True,
            "yaml": rendered_yaml,
        }
        if dry_run:
            text = f"[dry-run] Would set '{args.key}' in {scope} flow-config at {target}\n\n{rendered_yaml.rstrip()}"
        else:
            text = f"Set '{args.key}' = {coerced!r} in {scope} flow-config at {target}"
        emit_output(payload, text, as_json)
        return 0

    # subagents.<role>.<field>
    assert part1 is not None and part2 is not None
    role, field_name = part1, part2

    if target.is_file():
        existing, _, errs = _load_and_validate_file(target, scope=scope)
        if errs:
            raise FlowConfigError("Existing flow-config is invalid:\n- " + "\n- ".join(errs))
        candidate = copy.deepcopy(existing) if existing is not None else {"version": SCHEMA_VERSION}
    else:
        candidate = {"version": SCHEMA_VERSION}

    subagents = candidate.get("subagents")
    existing_list: list[str] = []
    if isinstance(subagents, dict):
        role_cfg = subagents.get(role)
        if isinstance(role_cfg, dict) and isinstance(role_cfg.get(field_name), list):
            existing_list = list(role_cfg[field_name])

    if do_remove:
        remove_set = set(raw_values)
        new_list = [item for item in existing_list if item not in remove_set]
        if new_list == existing_list:
            payload = {
                "path": str(target),
                "scope": scope,
                "key": args.key,
                "value": existing_list,
                "changed": False,
                "deleted": False,
                "dry_run": dry_run,
                "action": "noop",
                "valid": True,
            }
            text = f"No change: value(s) not present in '{args.key}' at {target}"
            emit_output(payload, text, as_json)
            return 0

        if new_list:
            candidate["subagents"][role][field_name] = new_list
        else:
            del candidate["subagents"][role][field_name]
            if not candidate["subagents"][role]:
                del candidate["subagents"][role]
            if not candidate["subagents"]:
                del candidate["subagents"]

        remaining_non_version = [k for k in candidate.keys() if k != "version"]
        if not remaining_non_version:
            _validate_candidate_and_merge(
                scope,
                target,
                None,
                openspec_dir,
                global_path=global_path,
                sparse=(scope == "project"),
            )
            if not dry_run and target.is_file():
                target.unlink()
            payload = {
                "path": str(target),
                "scope": scope,
                "key": args.key,
                "value": [],
                "changed": True,
                "deleted": True,
                "dry_run": dry_run,
                "action": "deleted",
                "valid": True,
            }
            if dry_run:
                text = f"[dry-run] Would remove item(s) from '{args.key}' and remove empty {scope} flow-config at {target}"
            else:
                text = f"Removed item(s) from '{args.key}' and removed empty {scope} flow-config at {target}"
            emit_output(payload, text, as_json)
            return 0

        candidate.setdefault("version", SCHEMA_VERSION)
        rendered_yaml = _validate_candidate_and_merge(
            scope,
            target,
            candidate,
            openspec_dir,
            global_path=global_path,
            sparse=(scope == "project"),
        )
        assert rendered_yaml is not None
        if not dry_run:
            atomic_write_text(target, rendered_yaml)
        payload = {
            "path": str(target),
            "scope": scope,
            "key": args.key,
            "value": new_list,
            "changed": True,
            "deleted": False,
            "dry_run": dry_run,
            "action": "updated",
            "valid": True,
            "yaml": rendered_yaml,
        }
        if dry_run:
            text = f"[dry-run] Would remove item(s) from '{args.key}' in {scope} flow-config at {target}\n\n{rendered_yaml.rstrip()}"
        else:
            text = f"Updated '{args.key}' = {new_list!r} in {scope} flow-config at {target}"
        emit_output(payload, text, as_json)
        return 0

    if do_append:
        new_list = list(existing_list)
        for val in raw_values:
            if val not in new_list:
                new_list.append(val)
    else:
        new_list = list(dict.fromkeys(raw_values))

    candidate.setdefault("version", SCHEMA_VERSION)
    if not isinstance(candidate.get("subagents"), dict):
        candidate["subagents"] = {}
    if not isinstance(candidate["subagents"].get(role), dict):
        candidate["subagents"][role] = {}
    candidate["subagents"][role][field_name] = new_list

    rendered_yaml = _validate_candidate_and_merge(
        scope,
        target,
        candidate,
        openspec_dir,
        global_path=global_path,
        sparse=(scope == "project"),
    )
    assert rendered_yaml is not None

    if not dry_run:
        atomic_write_text(target, rendered_yaml)

    payload = {
        "path": str(target),
        "scope": scope,
        "key": args.key,
        "value": new_list,
        "changed": True,
        "deleted": False,
        "dry_run": dry_run,
        "action": "updated",
        "valid": True,
        "yaml": rendered_yaml,
    }
    if dry_run:
        text = f"[dry-run] Would set '{args.key}' in {scope} flow-config at {target}\n\n{rendered_yaml.rstrip()}"
    else:
        text = f"Set '{args.key}' = {new_list!r} in {scope} flow-config at {target}"
    emit_output(payload, text, as_json)
    return 0


def cmd_unset(
    args: argparse.Namespace,
    openspec_dir: Path | None,
    global_path: Path | None,
    as_json: bool,
) -> int:
    scope, target = _resolve_scope_target(bool(args.project), openspec_dir, global_path)
    dry_run = bool(args.dry_run)

    key = args.key
    section, part1, part2 = _parse_key_path(key, allow_sections=True)

    if not target.is_file():
        payload = {
            "path": str(target),
            "scope": scope,
            "key": key,
            "changed": False,
            "deleted": False,
            "dry_run": dry_run,
            "action": "noop",
            "valid": True,
        }
        text = f"No change: {scope} flow-config file does not exist at {target}"
        emit_output(payload, text, as_json)
        return 0

    existing, _, errs = _load_and_validate_file(target, scope=scope)
    if errs:
        raise FlowConfigError("Existing flow-config is invalid:\n- " + "\n- ".join(errs))
    candidate = copy.deepcopy(existing) if existing is not None else {}

    changed = False
    if section == "docs":
        if part1 is None:
            if "docs" in candidate:
                del candidate["docs"]
                changed = True
        else:
            docs = candidate.get("docs")
            if isinstance(docs, dict) and part1 in docs:
                del docs[part1]
                changed = True
                if not docs:
                    del candidate["docs"]
    elif section == "subagents":
        if part1 is None:
            if "subagents" in candidate:
                del candidate["subagents"]
                changed = True
        elif part2 is None:
            subagents = candidate.get("subagents")
            if isinstance(subagents, dict) and part1 in subagents:
                del subagents[part1]
                changed = True
                if not subagents:
                    del candidate["subagents"]
        else:
            subagents = candidate.get("subagents")
            if isinstance(subagents, dict):
                role_cfg = subagents.get(part1)
                if isinstance(role_cfg, dict) and part2 in role_cfg:
                    del role_cfg[part2]
                    changed = True
                    if not role_cfg:
                        del subagents[part1]
                    if not subagents:
                        del candidate["subagents"]

    if not changed:
        payload = {
            "path": str(target),
            "scope": scope,
            "key": key,
            "changed": False,
            "deleted": False,
            "dry_run": dry_run,
            "action": "noop",
            "valid": True,
        }
        text = f"No change: key '{key}' is not set in {scope} flow-config at {target}"
        emit_output(payload, text, as_json)
        return 0

    remaining_non_version = [k for k in candidate.keys() if k != "version"]
    if not remaining_non_version:
        _validate_candidate_and_merge(
            scope,
            target,
            None,
            openspec_dir,
            global_path=global_path,
            sparse=(scope == "project"),
        )
        if not dry_run:
            target.unlink()
        payload = {
            "path": str(target),
            "scope": scope,
            "key": key,
            "changed": True,
            "deleted": True,
            "dry_run": dry_run,
            "action": "deleted",
            "valid": True,
        }
        if dry_run:
            text = f"[dry-run] Would unset '{key}' and remove empty {scope} flow-config at {target}"
        else:
            text = f"Unset '{key}' and removed empty {scope} flow-config at {target}"
        emit_output(payload, text, as_json)
        return 0

    candidate.setdefault("version", SCHEMA_VERSION)
    rendered_yaml = _validate_candidate_and_merge(
        scope,
        target,
        candidate,
        openspec_dir,
        global_path=global_path,
        sparse=(scope == "project"),
    )
    assert rendered_yaml is not None

    if not dry_run:
        atomic_write_text(target, rendered_yaml)

    payload = {
        "path": str(target),
        "scope": scope,
        "key": key,
        "changed": True,
        "deleted": False,
        "dry_run": dry_run,
        "action": "updated",
        "valid": True,
        "yaml": rendered_yaml,
    }
    if dry_run:
        text = f"[dry-run] Would unset '{key}' in {scope} flow-config at {target}\n\n{rendered_yaml.rstrip()}"
    else:
        text = f"Unset '{key}' in {scope} flow-config at {target}"
    emit_output(payload, text, as_json)
    return 0


def cmd_reset(
    args: argparse.Namespace,
    openspec_dir: Path | None,
    global_path: Path | None,
    as_json: bool,
) -> int:
    scope, target = _resolve_scope_target(bool(args.project), openspec_dir, global_path)
    dry_run = bool(args.dry_run)

    if scope == "project" or args.delete:
        if not target.is_file():
            payload = {
                "path": str(target),
                "scope": scope,
                "changed": False,
                "deleted": False,
                "dry_run": dry_run,
                "action": "noop",
                "valid": True,
            }
            text = f"No change: {scope} flow-config file does not exist at {target}"
            emit_output(payload, text, as_json)
            return 0

        _validate_candidate_and_merge(
            scope,
            target,
            None,
            openspec_dir,
            global_path=global_path,
            sparse=(scope == "project"),
        )
        if not dry_run:
            target.unlink()
        payload = {
            "path": str(target),
            "scope": scope,
            "changed": True,
            "deleted": True,
            "dry_run": dry_run,
            "action": "deleted",
            "valid": True,
        }
        if dry_run:
            text = f"[dry-run] Would delete {scope} flow-config at {target}"
        else:
            text = f"Deleted {scope} flow-config at {target}"
        emit_output(payload, text, as_json)
        return 0

    candidate = copy.deepcopy(DEFAULT_CONFIG)
    rendered_yaml = _validate_candidate_and_merge(
        scope,
        target,
        candidate,
        openspec_dir,
        global_path=global_path,
        sparse=False,
    )
    assert rendered_yaml is not None

    if not dry_run:
        atomic_write_text(target, rendered_yaml)

    payload = {
        "path": str(target),
        "scope": scope,
        "changed": True,
        "deleted": False,
        "dry_run": dry_run,
        "action": "reset",
        "valid": True,
        "yaml": rendered_yaml,
    }
    if dry_run:
        text = f"[dry-run] Would reset global flow-config to defaults at {target}\n\n{rendered_yaml.rstrip()}"
    else:
        text = f"Reset global flow-config to defaults at {target}"
    emit_output(payload, text, as_json)
    return 0


def cmd_detect_docs(
    args: argparse.Namespace,
    openspec_dir: Path | None,
    as_json: bool,
) -> int:
    repo_root = openspec_dir.parent.resolve() if openspec_dir is not None else Path.cwd().resolve()
    result = detect_docs_layout(repo_root)

    write_template = args.write_template
    template_written = False
    written_path: str | None = None

    if write_template is not None:
        path_errs = validate_safe_relative_path(
            write_template,
            field_name="--write-template",
            allow_subdirs=True,
            source="<cli>",
            line_no=1,
        )
        if path_errs:
            raise FlowConfigError("\n".join(path_errs))
        dest = (repo_root / write_template).resolve()
        try:
            dest.relative_to(repo_root)
        except ValueError as exc:
            raise FlowConfigError(
                f"--write-template path escapes repository root: {write_template}"
            ) from exc
        atomic_write_text(dest, result["template_preview"])
        template_written = True
        written_path = str(dest)

    result["template_written"] = template_written
    result["written_path"] = written_path

    rec = result["recommended"]
    lines = [
        f"Mode: {result['mode']}",
        f"Repo root: {result['repo_root']}",
        f"Recommended manual_dir: {rec['manual_dir']}",
        f"Recommended index_file: {rec['index_file']}",
        f"Recommended template_path: {rec['template_path']}",
        f"Headings: {', '.join(result['headings'])}",
    ]
    if result["discovered_files"]:
        lines.append(f"Discovered docs ({len(result['discovered_files'])}): {', '.join(result['discovered_files'][:10])}")
    if result["static_site_markers"]:
        lines.append(f"Static-site markers: {', '.join(result['static_site_markers'])}")
    if template_written and written_path:
        lines.append(f"Wrote starter template to: {written_path}")

    emit_output(result, "\n".join(lines), as_json)
    return 0


# ---------------------------------------------------------------------------
# Argument parser & entrypoint
# ---------------------------------------------------------------------------


def add_common_flags(parser: argparse.ArgumentParser, suppress_defaults: bool = False) -> None:
    default_dir: Any = argparse.SUPPRESS if suppress_defaults else None
    default_global: Any = argparse.SUPPRESS if suppress_defaults else None
    default_json: Any = argparse.SUPPRESS if suppress_defaults else False
    parser.add_argument(
        "--openspec-dir",
        default=default_dir,
        help="Explicit path to openspec/ directory (or repo root containing openspec/).",
    )
    parser.add_argument(
        "--global-path",
        default=default_global,
        help="Explicit path to user-global flow-config.yaml (overrides default/env).",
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
        prog="flow_config.py",
        description="Portable, zero-dependency OpenSpec flow-config CLI.",
    )
    add_common_flags(parser, suppress_defaults=False)

    subparsers = parser.add_subparsers(dest="command", required=True)

    # show
    p_show = subparsers.add_parser(
        "show",
        help="Show effective flow-config settings and active layers.",
    )
    add_common_flags(p_show, suppress_defaults=True)
    p_show.add_argument(
        "--layers",
        action="store_true",
        help="Include per-field layer attribution (default, global, project).",
    )

    # resolve
    p_resolve = subparsers.add_parser(
        "resolve",
        help="Resolve effective docs and subagent settings with optional session override.",
    )
    add_common_flags(p_resolve, suppress_defaults=True)
    p_resolve.add_argument(
        "--override-capture",
        default=None,
        help=f"Session-only capture override ({', '.join(VALID_CAPTURE_MODES)}).",
    )
    p_resolve.add_argument(
        "--role",
        default=None,
        help=f"Resolve additive subagent instructions & files for a dispatchable role ({', '.join(DISPATCH_ROLES)}).",
    )

    # init
    p_init = subparsers.add_parser("init", help="Write a commented default flow-config.yaml.")
    add_common_flags(p_init, suppress_defaults=True)
    init_scope = p_init.add_mutually_exclusive_group()
    init_scope.add_argument(
        "--global",
        dest="global_scope",
        action="store_true",
        help="Initialize user-global flow-config.yaml (default).",
    )
    init_scope.add_argument(
        "--project",
        action="store_true",
        help="Initialize project openspec/flow-config.yaml.",
    )
    p_init.add_argument(
        "--force",
        action="store_true",
        help="Overwrite an existing flow-config file.",
    )
    p_init.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview rendered YAML without modifying disk.",
    )

    # set
    p_set = subparsers.add_parser(
        "set",
        help="Set a flow-config key with strict pre-write validation.",
    )
    add_common_flags(p_set, suppress_defaults=True)
    set_scope = p_set.add_mutually_exclusive_group(required=True)
    set_scope.add_argument(
        "--global",
        dest="global_scope",
        action="store_true",
        help="Mutate user-global flow-config.yaml.",
    )
    set_scope.add_argument(
        "--project",
        action="store_true",
        help="Mutate sparse project openspec/flow-config.yaml.",
    )
    set_mode = p_set.add_mutually_exclusive_group()
    set_mode.add_argument(
        "--append",
        action="store_true",
        help="Append unique item(s) to a subagents.<role>.{instructions,files} list.",
    )
    set_mode.add_argument(
        "--remove",
        action="store_true",
        help="Remove matching item(s) from a subagents.<role>.{instructions,files} list.",
    )
    p_set.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview rendered YAML without modifying disk.",
    )
    p_set.add_argument(
        "key",
        help=f"Dotted key ({_valid_key_examples(allow_sections=False)}).",
    )
    p_set.add_argument("values", nargs="+", metavar="VALUE", help="Value(s) to assign, append, or remove.")

    # unset
    p_unset = subparsers.add_parser(
        "unset",
        help="Remove a key override, deleting empty sparse flow-config cleanly.",
    )
    add_common_flags(p_unset, suppress_defaults=True)
    unset_scope = p_unset.add_mutually_exclusive_group(required=True)
    unset_scope.add_argument(
        "--global",
        dest="global_scope",
        action="store_true",
        help="Unset key in user-global flow-config.yaml.",
    )
    unset_scope.add_argument(
        "--project",
        action="store_true",
        help="Unset key in project openspec/flow-config.yaml.",
    )
    p_unset.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview unset operation without modifying disk.",
    )
    p_unset.add_argument(
        "key",
        help=f"Dotted key or section ({_valid_key_examples(allow_sections=True)}).",
    )

    # reset
    p_reset = subparsers.add_parser(
        "reset",
        help="Reset global flow-config to defaults (or delete it), or delete project overrides.",
    )
    add_common_flags(p_reset, suppress_defaults=True)
    reset_scope = p_reset.add_mutually_exclusive_group(required=True)
    reset_scope.add_argument(
        "--global",
        dest="global_scope",
        action="store_true",
        help="Reset or delete user-global flow-config.yaml.",
    )
    reset_scope.add_argument(
        "--project",
        action="store_true",
        help="Delete project openspec/flow-config.yaml overrides.",
    )
    p_reset.add_argument(
        "--delete",
        action="store_true",
        help="Delete the global flow-config file instead of rewriting defaults.",
    )
    p_reset.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate and preview reset operation without modifying disk.",
    )

    # validate
    p_validate = subparsers.add_parser(
        "validate",
        help="Validate flow-config file(s) and merged schema.",
    )
    add_common_flags(p_validate, suppress_defaults=True)
    target_group = p_validate.add_mutually_exclusive_group()
    target_group.add_argument(
        "--path",
        default=None,
        help="Validate a specific flow-config YAML file.",
    )
    target_group.add_argument(
        "--all",
        action="store_true",
        help="Validate all active layers and the merged config (default).",
    )
    p_validate.add_argument(
        "--strict",
        action="store_true",
        help="Enforce strict schema and path-safety validation.",
    )

    # detect-docs
    p_detect = subparsers.add_parser(
        "detect-docs",
        help="Detect brownfield vs. greenfield documentation layout and starter template.",
    )
    add_common_flags(p_detect, suppress_defaults=True)
    p_detect.add_argument(
        "--write-template",
        default=None,
        help="Optional safe relative repo path to write the rendered starter template.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    as_json = bool(getattr(args, "as_json", False))
    try:
        openspec_dir = discover_openspec_dir(getattr(args, "openspec_dir", None))
        global_path_raw = getattr(args, "global_path", None)
        global_path = Path(global_path_raw) if global_path_raw is not None else None

        if args.command == "show":
            return cmd_show(args, openspec_dir, global_path, as_json)
        if args.command == "resolve":
            return cmd_resolve(args, openspec_dir, global_path, as_json)
        if args.command == "validate":
            return cmd_validate(args, openspec_dir, global_path, as_json)
        if args.command == "init":
            return cmd_init(args, openspec_dir, global_path, as_json)
        if args.command == "set":
            return cmd_set(args, openspec_dir, global_path, as_json)
        if args.command == "unset":
            return cmd_unset(args, openspec_dir, global_path, as_json)
        if args.command == "reset":
            return cmd_reset(args, openspec_dir, global_path, as_json)
        if args.command == "detect-docs":
            return cmd_detect_docs(args, openspec_dir, as_json)
        raise FlowConfigError(f"Unknown command: {args.command}")
    except FlowConfigError as exc:
        if as_json:
            print(json.dumps({"error": str(exc)}, indent=2), file=sys.stderr)
        else:
            print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
