#!/usr/bin/env python3
"""Apply and verify official PT Graha Sumber Prima Elektronik (GSPE) KiCad title blocks.

Safely parses KiCad S-expressions (.kicad_sch and .kicad_pcb) using a
parenthesis-depth and quoted-string-aware scanner, replacing or inserting the
top-level `(title_block ...)` node without corrupting nested structures.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

DEFAULT_CONFIG_PATH = (
    Path(__file__).resolve().parent.parent / "references" / "gspe-standards.json"
)
VALID_SUFFIXES = {".kicad_sch", ".kicad_pcb"}


def escape_sexp(value: str) -> str:
    """Escape backslashes and double quotes for a KiCad S-expression string."""
    return value.replace("\\", "\\\\").replace('"', '\\"')


def load_standards(config_path: Path) -> dict[str, Any]:
    """Load GSPE KiCad standards JSON configuration."""
    with config_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def find_top_level_nodes(text: str) -> list[tuple[str, int, int]]:
    """Return (keyword, start_idx, end_idx) for depth-1 S-expression children."""
    nodes: list[tuple[str, int, int]] = []
    depth = 0
    in_string = False
    escaped = False
    node_start = -1
    i = 0
    n = len(text)

    while i < n:
        ch = text[i]
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
            continue

        if ch == '"':
            in_string = True
        elif ch == "(":
            if depth == 1:
                node_start = i
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 1 and node_start != -1:
                snippet = text[node_start : i + 1]
                match = re.match(r"^\(\s*([^\s()\"]+)", snippet)
                keyword = match.group(1) if match else ""
                nodes.append((keyword, node_start, i + 1))
                node_start = -1
        i += 1

    return nodes


def parse_sexp_tokens(snippet: str) -> list[str]:
    """Tokenize a shallow S-expression body into atoms and unescaped string values."""
    tokens: list[str] = []
    i = 0
    n = len(snippet)
    while i < n:
        ch = snippet[i]
        if ch.isspace() or ch in ("(", ")"):
            i += 1
            continue
        if ch == '"':
            i += 1
            buf: list[str] = []
            escaped = False
            while i < n:
                c = snippet[i]
                if escaped:
                    buf.append(c)
                    escaped = False
                elif c == "\\":
                    escaped = True
                elif c == '"':
                    i += 1
                    break
                else:
                    buf.append(c)
                i += 1
            tokens.append("".join(buf))
            continue
        j = i
        while j < n and not snippet[j].isspace() and snippet[j] not in ("(", ")"):
            j += 1
        tokens.append(snippet[i:j])
        i = j
    return tokens


def parse_title_block(snippet: str) -> dict[str, Any]:
    """Extract fields and comments from an existing `(title_block ...)` snippet."""
    data: dict[str, Any] = {"comments": {}}
    # Scan depth-1 nodes relative to the title_block itself.
    for kw, start, end in find_top_level_nodes(snippet):
        tokens = parse_sexp_tokens(snippet[start:end])
        if kw in {"title", "date", "rev", "company"} and len(tokens) >= 2:
            data[kw] = tokens[1]
        elif kw == "comment" and len(tokens) >= 3:
            data["comments"][str(tokens[1])] = tokens[2]
    return data


def detect_indent(text: str, node_start: int) -> str:
    """Return leading tabs/spaces on the line containing `node_start`."""
    line_start = text.rfind("\n", 0, node_start) + 1
    prefix = text[line_start:node_start]
    return prefix if prefix.strip() == "" else "\t"


def format_title_block(
    indent: str,
    title: str,
    date_str: str,
    rev: str,
    company: str,
    comments: dict[str, str],
) -> str:
    """Render a canonical KiCad `(title_block ...)` S-expression block."""
    inner = f"{indent}\t"
    lines = [
        f"{indent}(title_block",
        f'{inner}(title "{escape_sexp(title)}")',
        f'{inner}(date "{escape_sexp(date_str)}")',
        f'{inner}(rev "{escape_sexp(rev)}")',
        f'{inner}(company "{escape_sexp(company)}")',
    ]
    for num in sorted(comments.keys(), key=lambda k: int(k)):
        text_val = comments[num].strip()
        if text_val:
            lines.append(f'{inner}(comment {int(num)} "{escape_sexp(text_val)}")')
    lines.append(f"{indent})")
    return "\n".join(lines)


def resolve_targets(raw_targets: list[str]) -> list[Path]:
    """Resolve directory or file paths into sorted `.kicad_sch` and `.kicad_pcb` files."""
    files: list[Path] = []
    for raw in raw_targets:
        path = Path(raw).expanduser().resolve()
        if not path.exists():
            raise FileNotFoundError(f"Target not found: {path}")
        if path.is_dir():
            for suffix in sorted(VALID_SUFFIXES):
                files.extend(sorted(path.glob(f"*{suffix}")))
        elif path.suffix in VALID_SUFFIXES:
            files.append(path)
        else:
            raise ValueError(
                f"Unsupported file type '{path.suffix}' (expected .kicad_sch or .kicad_pcb): {path}"
            )
    # Deduplicate while preserving order.
    unique: list[Path] = []
    seen: set[Path] = set()
    for item in files:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique


def sanitize_product_code(product: str) -> str:
    """Convert product name to uppercase alphanumeric code for document IDs."""
    cleaned = re.sub(r"[^A-Za-z0-9]+", "", product.upper())
    return cleaned or "BOARD"


def apply_to_file(
    file_path: Path,
    args: argparse.Namespace,
    standards: dict[str, Any],
    dry_run: bool,
) -> tuple[bool, str]:
    """Update or insert `(title_block ...)` in one KiCad file."""
    text = file_path.read_text(encoding="utf-8")
    nodes = find_top_level_nodes(text)

    existing_node = next((n for n in nodes if n[0] == "title_block"), None)
    existing = parse_title_block(text[existing_node[1] : existing_node[2]]) if existing_node else {}

    product = args.product or file_path.stem.replace("_", "-").upper()
    product_code = sanitize_product_code(product)
    doc_prefix = standards.get("doc_prefix", "GSPE")
    doc_type = standards.get("doc_type_code", "PCB")

    title = args.title or existing.get("title") or file_path.stem
    date_str = args.date or dt.date.today().isoformat()
    rev = args.rev or existing.get("rev") or standards.get("default_revision", "Rev. 00")
    company = args.company or standards.get("company", "PT Graha Sumber Prima Elektronik")
    doc_no = args.doc_no or f"{doc_prefix}-{product_code}-{doc_type}-001"
    designer = args.designer or standards.get(
        "default_designer", "Hardware & IoT Engineering Team — PT GSPE"
    )
    checker = args.checker or standards.get("default_checker", "Lead Hardware Engineer")
    approver = args.approver or standards.get(
        "default_approver", "Engineering Manager — PT GSPE"
    )

    template_comments: dict[str, str] = standards.get("title_block_comments", {})
    fmt_ctx = {
        "doc_no": doc_no,
        "product": product,
        "designer": designer,
        "checker": checker,
        "approver": approver,
        "rev": rev,
        "date": date_str,
        "company": company,
        "title": title,
    }
    comments = {
        str(k): str(v).format(**fmt_ctx)
        for k, v in template_comments.items()
    }

    if existing_node:
        indent = detect_indent(text, existing_node[1])
        rendered = format_title_block(indent, title, date_str, rev, company, comments)
        line_start = text.rfind("\n", 0, existing_node[1]) + 1
        updated = text[:line_start] + rendered + text[existing_node[2] :]
        action = "updated"
    else:
        anchor = None
        for preferred in ("paper", "general", "uuid", "generator_version", "generator"):
            anchor = next((n for n in nodes if n[0] == preferred), None)
            if anchor is not None:
                break
        if anchor is None:
            raise RuntimeError(f"Could not find insertion point in {file_path}")
        indent = detect_indent(text, anchor[1])
        rendered = format_title_block(indent, title, date_str, rev, company, comments)
        updated = text[: anchor[2]] + "\n" + rendered + text[anchor[2] :]
        action = "inserted"

    if args.paper:
        paper_node = next((n for n in find_top_level_nodes(updated) if n[0] == "paper"), None)
        if paper_node:
            p_indent = detect_indent(updated, paper_node[1])
            p_line_start = updated.rfind("\n", 0, paper_node[1]) + 1
            updated = (
                updated[:p_line_start]
                + f'{p_indent}(paper "{escape_sexp(args.paper)}")'
                + updated[paper_node[2] :]
            )

    changed = updated != text
    if changed and not dry_run:
        file_path.write_text(updated, encoding="utf-8")

    summary = (
        f"[{action}{'-dry-run' if dry_run else ''}] {file_path} | "
        f"company='{company}' | doc_no='{doc_no}' | rev='{rev}' | date='{date_str}'"
    )
    return changed, summary


def verify_file(file_path: Path, standards: dict[str, Any]) -> list[str]:
    """Verify GSPE title_block compliance on one `.kicad_sch` or `.kicad_pcb` file."""
    text = file_path.read_text(encoding="utf-8")
    nodes = find_top_level_nodes(text)
    tb_node = next((n for n in nodes if n[0] == "title_block"), None)
    if tb_node is None:
        return [f"{file_path}: missing top-level (title_block ...)"]

    tb = parse_title_block(text[tb_node[1] : tb_node[2]])
    expected_company = standards.get("company", "PT Graha Sumber Prima Elektronik")
    errors: list[str] = []

    if tb.get("company") != expected_company:
        errors.append(
            f"{file_path}: company='{tb.get('company', '')}' (expected '{expected_company}')"
        )
    for field in ("title", "date", "rev"):
        if not str(tb.get(field, "")).strip():
            errors.append(f"{file_path}: missing or empty '{field}' in title_block")

    comments = tb.get("comments", {})
    if not any("Doc No:" in str(val) for val in comments.values()):
        errors.append(f"{file_path}: missing 'Doc No: ...' comment in title_block")

    return errors


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Apply or verify official PT Graha Sumber Prima Elektronik (GSPE) KiCad title blocks."
    )
    parser.add_argument(
        "targets",
        nargs="+",
        help="KiCad project directory or .kicad_sch / .kicad_pcb file(s)",
    )
    parser.add_argument("--product", help="Product code/name (e.g., SMARTRACK, POWERMETER)")
    parser.add_argument("--title", help="Board/schematic title")
    parser.add_argument("--doc-no", help="Document number (default: GSPE-<PRODUCT>-PCB-001)")
    parser.add_argument("--rev", help="Revision string (default: Rev. 00)")
    parser.add_argument("--date", help="Date YYYY-MM-DD (default: today)")
    parser.add_argument("--company", help="Company override (default from gspe-standards.json)")
    parser.add_argument("--designer", help="Designer/engineer name or team")
    parser.add_argument("--checker", help="Checker/reviewer name or role")
    parser.add_argument("--approver", help="Approver name or role")
    parser.add_argument("--paper", help="Optional paper size override (e.g., A4, A3)")
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG_PATH,
        help="Path to gspe-standards.json",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Preview updates without writing files",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Verify that target files conform to the GSPE title block standard",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    standards = load_standards(args.config)
    files = resolve_targets(args.targets)
    if not files:
        print("Error: no .kicad_sch or .kicad_pcb files found in target(s).", file=sys.stderr)
        return 1

    if args.verify:
        all_errors: list[str] = []
        for f in files:
            errs = verify_file(f, standards)
            if errs:
                all_errors.extend(errs)
            else:
                print(f"[OK] {f}")
        if all_errors:
            for err in all_errors:
                print(f"[FAIL] {err}", file=sys.stderr)
            return 1
        print(f"Verified {len(files)} KiCad file(s) against GSPE title block standard.")
        return 0

    for f in files:
        _, summary = apply_to_file(f, args, standards, dry_run=args.dry_run)
        print(summary)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
