#!/usr/bin/env python3
"""
Deterministic parser for NexaBrick app installed devices & device seeds.
Reads:
  - installed_devices_modbus.json
  - installed_devices_modular.json
  - deploy/installed_devices/*.json
  - deploy/installed_devices_modbus.json (flags discrepancy if different from root)
  - scripts/seed-devices.js (external/MQTT devices)

Usage:
    python3 parse_installed_devices.py <path/to/apps/<product>> [--markdown]
"""

import argparse
import json
import re
from pathlib import Path


def load_json_list(path: Path) -> list:
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _iter_js_objects(text: str) -> list[tuple[int, int, str]]:
    """Return `(start, end, inner)` for balanced `{ ... }` blocks (outermost first)."""
    n = len(text)
    i = 0
    stack: list[int] = []
    blocks: list[tuple[int, int, str]] = []
    in_quote: str | None = None
    in_line_comment = False
    in_block_comment = False

    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""

        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
            i += 1
            continue
        if in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                i += 2
                continue
            i += 1
            continue
        if in_quote:
            if ch == "\\":
                i += 2
                continue
            if ch == in_quote:
                in_quote = None
            i += 1
            continue

        if ch == "/" and nxt == "/":
            in_line_comment = True
            i += 2
            continue
        if ch == "/" and nxt == "*":
            in_block_comment = True
            i += 2
            continue
        if ch in ("'", '"', "`"):
            in_quote = ch
            i += 1
            continue
        if ch == "{":
            stack.append(i)
        elif ch == "}" and stack:
            start = stack.pop()
            blocks.append((start, i, text[start + 1 : i]))
        i += 1

    blocks.sort(key=lambda item: (item[0], -item[1]))
    return blocks


def _strip_nested_braces(block: str) -> str:
    """Replace nested `{ ... }` sub-blocks inside an object literal with `{}`."""
    out = []
    depth = 0
    in_quote: str | None = None
    in_line_comment = False
    in_block_comment = False
    i = 0
    n = len(block)
    while i < n:
        ch = block[i]
        nxt = block[i + 1] if i + 1 < n else ""
        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
                if depth == 0:
                    out.append(ch)
            i += 1
            continue
        if in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                i += 2
                continue
            i += 1
            continue
        if in_quote:
            if depth == 0:
                out.append(ch)
            if ch == "\\" and i + 1 < n:
                if depth == 0:
                    out.append(block[i + 1])
                i += 2
                continue
            if ch == in_quote:
                in_quote = None
            i += 1
            continue
        if ch == "/" and nxt == "/":
            in_line_comment = True
            i += 2
            continue
        if ch == "/" and nxt == "*":
            in_block_comment = True
            i += 2
            continue
        if ch in ("'", '"', "`"):
            in_quote = ch
            if depth == 0:
                out.append(ch)
        elif ch == "{":
            if depth == 0:
                out.append("{}")
            depth += 1
        elif ch == "}":
            if depth > 0:
                depth -= 1
        elif depth == 0:
            out.append(ch)
        i += 1
    return "".join(out)


def _strip_string_contents(js_no_comments: str) -> str:
    """Blank out string literal contents so keyword checks never match string values."""
    out = []
    in_quote: str | None = None
    i = 0
    n = len(js_no_comments)
    while i < n:
        ch = js_no_comments[i]
        if in_quote:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == in_quote:
                in_quote = None
                out.append('"')
            i += 1
            continue
        if ch in ("'", '"', "`"):
            in_quote = ch
            out.append('"')
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def extract_seed_devices(seed_path: Path) -> list[dict]:
    if not seed_path.exists():
        return []
    text = seed_path.read_text(encoding="utf-8", errors="ignore")
    items = []
    matched_spans: list[tuple[int, int]] = []
    keys = ("name", "address", "topic", "uniqId", "partNumber", "manufacturer", "protocol")
    for start, end, raw_blk in _iter_js_objects(text):
        if any(ms < start and end < me for ms, me in matched_spans):
            continue
        shallow = _strip_nested_braces(raw_blk)
        code_only = _strip_string_contents(shallow)
        if re.search(r"\b(?:function|const|let|var|return)\b", code_only):
            continue
        entry = {}
        for key in keys:
            m = re.search(
                rf"""(?:(["']){key}\1|(?<![\w$]){key})\s*:\s*(?:(["'])((?:\\.|(?!\2).)*)\2|(\d+(?:\.\d+)?))""",
                shallow,
            )
            if m:
                val = m.group(3) if m.group(3) is not None else m.group(4)
                entry[key] = val.replace(r"\'", "'").replace(r'\"', '"')
        if entry.get("name"):
            items.append(entry)
            matched_spans.append((start, end))
    return items


def summarize(app_dir: Path, as_markdown: bool = False) -> str:
    modbus = load_json_list(app_dir / "installed_devices_modbus.json")
    modular = load_json_list(app_dir / "installed_devices_modular.json")
    deploy_modbus = load_json_list(app_dir / "deploy" / "installed_devices_modbus.json")
    seed_devices = extract_seed_devices(app_dir / "scripts" / "seed-devices.js")

    extra_pollers = {}
    poller_dir = app_dir / "deploy" / "installed_devices"
    if poller_dir.exists():
        for f in sorted(poller_dir.glob("*.json")):
            lst = load_json_list(f)
            if lst:
                extra_pollers[f.name] = lst

    lines = [
        f"App: {app_dir.name}",
        f"  - installed_devices_modbus.json: {len(modbus)} devices",
        f"  - installed_devices_modular.json: {len(modular)} devices",
        f"  - deploy/installed_devices_modbus.json: {len(deploy_modbus)} devices",
        f"  - scripts/seed-devices.js (DEVICES_DATA): {len(seed_devices)} devices",
    ]
    if extra_pollers:
        for k, v in extra_pollers.items():
            lines.append(f"  - deploy/installed_devices/{k}: {len(v)} devices")

    if deploy_modbus and len(deploy_modbus) != len(modbus):
        lines.append(
            f"  [NOTE] Root installed_devices_modbus.json ({len(modbus)}) differs from deploy/installed_devices_modbus.json ({len(deploy_modbus)})."
        )

    if as_markdown:
        lines.append("")
        lines.append("## Master Installed Devices (Modbus / SNMP / Modular)")
        lines.append("| No. | Nama Perangkat | Tipe / Part Number | Manufaktur | Protokol | Alamat / IP / Bus | Topic MQTT | Interval |")
        lines.append("|---|---|---|---|---|---|---|---|")
        idx = 1
        for item in modbus + modular:
            prof = item.get("profile", {})
            ps = item.get("protocol_setting", {})
            name = prof.get("name", "-")
            pn = prof.get("part_number", "-")
            mfg = prof.get("manufacturer", "-")
            proto = ps.get("protocol", "-")
            if ps.get("ip_address"):
                addr = f"{ps.get('ip_address')}:{ps.get('port', 161)}"
            elif ps.get("address") is not None:
                addr = f"addr={ps.get('address')} (bus={ps.get('device_bus', ps.get('port', '-'))})"
            else:
                addr = "-"
            topic = prof.get("topic", "-")
            interval = f"{prof.get('interval_publish', '-')}s"
            lines.append(f"| {idx} | {name} | `{pn}` | {mfg} | {proto} | `{addr}` | `{topic}` | {interval} |")
            idx += 1

        if seed_devices:
            lines.append("")
            lines.append("## Seeded External / Application Devices (`scripts/seed-devices.js`)")
            lines.append("| No. | Nama | Part Number | Manufaktur | Protokol | Address | Topic MQTT |")
            lines.append("|---|---|---|---|---|---|---|")
            for s_idx, d in enumerate(seed_devices, 1):
                lines.append(
                    f"| {s_idx} | {d.get('name','-')} | `{d.get('partNumber','-')}` | {d.get('manufacturer','-')} | {d.get('protocol','-')} | `{d.get('address','-')}` | `{d.get('topic','-')}` |"
                )

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Parse installed devices for GSPE ID-001 docs.")
    parser.add_argument("app_dir", help="Path to apps/<product> directory")
    parser.add_argument("--markdown", action="store_true", help="Emit Markdown tables")
    args = parser.parse_args()

    p = Path(args.app_dir).resolve()
    if not p.exists():
        raise SystemExit(f"Directory not found: {p}")
    print(summarize(p, as_markdown=args.markdown))


if __name__ == "__main__":
    main()
