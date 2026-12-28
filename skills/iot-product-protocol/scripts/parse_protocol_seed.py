#!/usr/bin/env python3
"""
Deterministic parser for NexaBrick snmp-config.seed.json.
Outputs exact sysOID, oidStructure, section summary, and Markdown OID tables
so protocol documentation never miscounts or hallucinates OIDs.

Usage:
    python3 parse_protocol_seed.py <path/to/snmp-config.seed.json> [--markdown]
"""

import argparse
import json
from pathlib import Path


def summarize(seed_path: Path, as_markdown: bool = False) -> str:
    data = json.loads(seed_path.read_text(encoding="utf-8"))
    sys_oid = data.get("sysOID", ".1.3.6.1.4.1.10000")
    oid_struct = data.get("oidStructure", "10.14")
    product = data.get("product", "unknown")
    sections = data.get("sections", {})
    parameters = data.get("parameters", {})

    total_params = sum(len(v) for v in parameters.values() if isinstance(v, dict))
    lines = []
    lines.append(f"Product: {product} | sysOID: {sys_oid} | oidStructure: {oid_struct} | Total OIDs: {total_params}")
    lines.append("")

    if as_markdown:
        lines.append("## Ringkasan Section")
        lines.append("| No. | Section | File Parameter | Jumlah OID | Deskripsi |")
        lines.append("|---|---|---|---|---|")
        oid_struct_clean = str(oid_struct).strip(".")
        for sec_name, sec_info in sections.items():
            sec_num = sec_info.get("sectionNumber", "-")
            sec_num_str = str(sec_num).strip()
            desc = sec_info.get("description", "-")
            matched_files = []
            sec_oid_count = 0
            if sec_num_str and sec_num_str != "-":
                for fname, params in parameters.items():
                    if not isinstance(params, dict):
                        continue
                    count = 0
                    for rel_oid in params:
                        oid_s = str(rel_oid).strip(".")
                        if oid_struct_clean and oid_s.startswith(f"{oid_struct_clean}."):
                            oid_s = oid_s[len(oid_struct_clean) + 1 :]
                        if oid_s == sec_num_str or oid_s.startswith(f"{sec_num_str}."):
                            count += 1
                    if count > 0:
                        matched_files.append(fname)
                        sec_oid_count += count
            files_cell = ", ".join(f"`{f}`" for f in matched_files) if matched_files else "-"
            lines.append(f"| {sec_num} | {sec_name} | {files_cell} | {sec_oid_count} | {desc} |")
        lines.append("")

        for fname, params in parameters.items():
            if not isinstance(params, dict):
                continue
            lines.append(f"### {fname} ({len(params)} OID)")
            lines.append("| Full OID | CustomName | VarName | Topic MQTT | Access | Contoh Value |")
            lines.append("|---|---|---|---|---|---|")
            for rel_oid, entry in params.items():
                full_oid = f"{sys_oid}.{rel_oid}.0"
                cname = entry.get("CustomName", "-")
                vname = entry.get("VarName", "-")
                topic = entry.get("Topic", "-")
                access = entry.get("Access", "-")
                val = str(entry.get("Value", "-")).replace("|", "\\|")
                lines.append(f"| `{full_oid}` | `{cname}` | `{vname}` | `{topic}` | {access} | {val} |")
            lines.append("")
    else:
        lines.append("Sections:")
        for sec_name, sec_info in sections.items():
            subs = list(sec_info.get("subsections", {}).keys())
            lines.append(f"  - [{sec_info.get('sectionNumber', '-')}] {sec_name}: {sec_info.get('description', '')} (subsections={subs})")
        lines.append("Parameter Files:")
        for fname, params in parameters.items():
            if isinstance(params, dict):
                lines.append(f"  - {fname}: {len(params)} OIDs")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Parse snmp-config.seed.json for GSPE PC-001 docs.")
    parser.add_argument("seed_file", help="Path to snmp-config.seed.json")
    parser.add_argument("--markdown", action="store_true", help="Emit Markdown OID tables")
    args = parser.parse_args()

    p = Path(args.seed_file).resolve()
    if not p.exists():
        raise SystemExit(f"File not found: {p}")
    print(summarize(p, as_markdown=args.markdown))


if __name__ == "__main__":
    main()
