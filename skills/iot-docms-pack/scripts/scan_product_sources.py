#!/usr/bin/env python3
"""
Deterministic source scanner, readiness auditor, and data extractor for `iot-docms-pack`.
Zero external dependencies (Python 3 stdlib only, self-contained).

Capabilities:
  1. Audits a target product app directory (+ optional firmware/node/extra-sources dirs)
     against all 34 DocMS document codes (24 Required + 10 Optional across 5 Packs).
  2. Classifies every code into READY_AUTO, PARTIAL, NEEDS_USER_SOURCE, or TEMPLATE_ONLY
     with concrete notes on discovered evidence and missing sources.
  3. Writes `SOURCE_READINESS.md` with per-pack progress checkboxes and variant caveats.
  4. Extracts deterministic Markdown tables for EL, RM, FM, CFG, and API (--extract).

Usage:
    python3 scan_product_sources.py --app-dir <apps/product> --docms-product Smart_Rack \
        [--variant Customer] [--firmware-dir <dir>] [--node-dir <dir>] \
        [--extra-sources-dir <dir>] [--out-dir docs/docms-smart-rack-customer] \
        [--extract EL,RM,FM,CFG,API|ALL] [--json]
"""

import argparse
import json
import re
from datetime import date
from pathlib import Path

DOCMS_TAXONOMY: list[dict] = [
    # 01_Sales_Pack (5: 2 req, 3 opt)
    {"pack": "01_Sales_Pack", "code": "BR", "default_name": "Brochure", "required": True, "orientation": "portrait", "layout": "brochure", "description": "1-2 page marketing flyer"},
    {"pack": "01_Sales_Pack", "code": "DS", "default_name": "Datasheet", "required": True, "orientation": "portrait", "layout": "datasheet", "description": "Technical spec sheet per product/module"},
    {"pack": "01_Sales_Pack", "code": "CAT", "default_name": "Catalogue", "required": False, "orientation": "portrait", "layout": "brochure", "description": "Full product catalog, multi-page"},
    {"pack": "01_Sales_Pack", "code": "PROP", "default_name": "Proposal-SOW", "required": False, "orientation": "portrait", "layout": "standard", "description": "Sales proposal or statement of work"},
    {"pack": "01_Sales_Pack", "code": "QA", "default_name": "Quotation-Assumptions", "required": False, "orientation": "portrait", "layout": "standard", "description": "Quote assumptions and scope notes"},
    # 02_User_Pack (3: 2 req, 1 opt)
    {"pack": "02_User_Pack", "code": "UM", "default_name": "User-Manual", "required": True, "orientation": "portrait", "layout": "standard", "description": "End-user operating manual"},
    {"pack": "02_User_Pack", "code": "AM", "default_name": "Admin-Manual", "required": True, "orientation": "portrait", "layout": "standard", "description": "Administrator/configurator manual"},
    {"pack": "02_User_Pack", "code": "ADD", "default_name": "User-Manual-Addendum", "required": False, "orientation": "portrait", "layout": "standard", "description": "Supplement to user manual"},
    # 03_Delivery_Pack (9: 7 req, 2 opt)
    {"pack": "03_Delivery_Pack", "code": "IG", "default_name": "Install-Guide", "required": True, "orientation": "portrait", "layout": "standard", "description": "Installation step-by-step"},
    {"pack": "03_Delivery_Pack", "code": "CC", "default_name": "Commissioning-Checklist", "required": True, "orientation": "portrait", "layout": "standard", "description": "Commissioning steps + sign-off"},
    {"pack": "03_Delivery_Pack", "code": "WD", "default_name": "Wiring-Diagram", "required": True, "orientation": "landscape", "layout": "standard", "description": "Electrical wiring/layout"},
    {"pack": "03_Delivery_Pack", "code": "FAT", "default_name": "Factory-Acceptance-Test", "required": True, "orientation": "portrait", "layout": "standard", "description": "FAT protocol + results"},
    {"pack": "03_Delivery_Pack", "code": "SAT", "default_name": "Site-Acceptance-Test", "required": True, "orientation": "portrait", "layout": "standard", "description": "SAT protocol + results"},
    {"pack": "03_Delivery_Pack", "code": "UAT", "default_name": "User-Acceptance-Test", "required": True, "orientation": "portrait", "layout": "standard", "description": "UAT protocol + results"},
    {"pack": "03_Delivery_Pack", "code": "HO", "default_name": "Handover-Record", "required": True, "orientation": "portrait", "layout": "standard", "description": "Project handover sign-off"},
    {"pack": "03_Delivery_Pack", "code": "DEP", "default_name": "Deployment-Record", "required": False, "orientation": "portrait", "layout": "standard", "description": "Installed version/config at site"},
    {"pack": "03_Delivery_Pack", "code": "CFG", "default_name": "Configuration-Sheet", "required": False, "orientation": "landscape", "layout": "standard", "description": "IP, device ID, firmware, ports, sensor mapping"},
    # 04_Support_Pack (6: 4 req, 2 opt)
    {"pack": "04_Support_Pack", "code": "MG", "default_name": "Maintenance-Guide", "required": True, "orientation": "portrait", "layout": "standard", "description": "Preventive maintenance procedures"},
    {"pack": "04_Support_Pack", "code": "TS", "default_name": "Troubleshooting-Guide", "required": True, "orientation": "portrait", "layout": "standard", "description": "Common issues + fixes"},
    {"pack": "04_Support_Pack", "code": "KL", "default_name": "Known-Limits", "required": True, "orientation": "portrait", "layout": "standard", "description": "Documented limitations/caveats"},
    {"pack": "04_Support_Pack", "code": "RN", "default_name": "Release-Notes", "required": True, "orientation": "portrait", "layout": "standard", "description": "Version changes/changelog"},
    {"pack": "04_Support_Pack", "code": "SL", "default_name": "Service-Log", "required": False, "orientation": "landscape", "layout": "standard", "description": "Maintenance/service history"},
    {"pack": "04_Support_Pack", "code": "SP", "default_name": "Spare-Part-List", "required": False, "orientation": "landscape", "layout": "standard", "description": "Spares needed for support"},
    # 05_Engineering_Source (11: 9 req, 2 opt)
    {"pack": "05_Engineering_Source", "code": "FM", "default_name": "Feature-Matrix", "required": True, "orientation": "landscape", "layout": "standard", "description": "Variant -> feature map"},
    {"pack": "05_Engineering_Source", "code": "EL", "default_name": "Equipment-List", "required": True, "orientation": "landscape", "layout": "standard", "description": "BOM / parts list"},
    {"pack": "05_Engineering_Source", "code": "PO", "default_name": "Pinout-Spec", "required": True, "orientation": "landscape", "layout": "standard", "description": "Connector/pin assignments"},
    {"pack": "05_Engineering_Source", "code": "RM", "default_name": "Register-Map", "required": True, "orientation": "landscape", "layout": "standard", "description": "Modbus/SNMP/CAN register layout"},
    {"pack": "05_Engineering_Source", "code": "QC", "default_name": "Quality-Control", "required": True, "orientation": "portrait", "layout": "standard", "description": "QC notes, test procedures"},
    {"pack": "05_Engineering_Source", "code": "WI", "default_name": "Work-Instruction", "required": True, "orientation": "portrait", "layout": "standard", "description": "Internal engineering/production WI"},
    {"pack": "05_Engineering_Source", "code": "FW", "default_name": "Firmware-Notes", "required": True, "orientation": "portrait", "layout": "standard", "description": "Firmware version, flashing method"},
    {"pack": "05_Engineering_Source", "code": "API", "default_name": "API-MQTT-Spec", "required": True, "orientation": "portrait", "layout": "standard", "description": "API + MQTT topic specification"},
    {"pack": "05_Engineering_Source", "code": "ARCH", "default_name": "System-Architecture", "required": True, "orientation": "portrait", "layout": "standard", "description": "HW-SW-middleware relationship"},
    {"pack": "05_Engineering_Source", "code": "PCB", "default_name": "PCB-Files", "required": False, "orientation": "portrait", "layout": "artifact", "description": "PCB design source: Gerber / Altium / KiCad / Eagle (ZIP recommended)"},
    {"pack": "05_Engineering_Source", "code": "TEST", "default_name": "Engineering-Test-Report", "required": False, "orientation": "portrait", "layout": "standard", "description": "Engineering test result before release"},
]

MODEL_3D_EXTS = {".glb", ".gltf", ".obj", ".stl", ".fbx"}
RAW_CAD_EXTS = {".step", ".stp", ".iges", ".igs", ".sldprt", ".sldasm", ".f3d", ".dwg", ".dxf"}
KICAD_PCB_EXTS = {".kicad_sch", ".kicad_pcb", ".sch", ".brd", ".gbr", ".drl", ".kicad_pro", ".pcbdoc", ".schdoc", ".gerber"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".svg"}
DOC_DATA_EXTS = {".pdf", ".csv", ".xlsx", ".xls", ".docx", ".md", ".txt", ".json", ".xml", ".log", ".html"}
CODE_CONFIG_EXTS = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".py", ".ini", ".toml", ".lock", ".yaml", ".yml", ".css", ".scss"}
IGNORED_DIRS = {"node_modules", ".next", ".git", "__pycache__", ".pytest_cache", ".worktrees", "dist", "build"}


def _load_json(path: Path):
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def _load_json_list(path: Path) -> list:
    data = _load_json(path)
    return data if isinstance(data, list) else []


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
    """Replace nested `{ ... }` sub-blocks inside an object literal with `{}` and strip comments."""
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


def parse_product_manifest(manifest_path: Path) -> dict:
    if not manifest_path.exists():
        return {}
    text = manifest_path.read_text(encoding="utf-8", errors="ignore")

    def _extract_array(var_name: str) -> list[str]:
        m = re.search(rf"{var_name}\s*(?::[^=]+)?=\s*\[(.*?)\]", text, re.DOTALL)
        if not m:
            return []
        return re.findall(r"""["']([^"']+)["']""", m.group(1))

    return {
        "modules": _extract_array("productModules"),
        "pollers": _extract_array("productDeviceInternalPollers"),
        "excluded_routes": _extract_array("productExcludedRoutes"),
    }


def _device_dedup_key(item: dict) -> tuple[str, str]:
    prof = item.get("profile", {}) if isinstance(item, dict) else {}
    topic = str(prof.get("topic", "")).strip().lower()
    raw_name = str(prof.get("name", "")).strip().lower()
    norm_name = re.sub(r"^dummy[\s_-]+", "", raw_name)
    pn = str(prof.get("part_number", "")).strip().lower()
    return (topic, norm_name or pn)


def collect_installed_devices(app_dir: Path) -> dict:
    modbus = _load_json_list(app_dir / "installed_devices_modbus.json")
    generic = _load_json_list(app_dir / "installed_devices.json")
    modular = _load_json_list(app_dir / "installed_devices_modular.json")
    deploy_modbus = _load_json_list(app_dir / "deploy" / "installed_devices_modbus.json")
    seed_devices = extract_seed_devices(app_dir / "scripts" / "seed-devices.js")

    primary = modbus + generic + modular
    seen_keys = {_device_dedup_key(item) for item in primary if isinstance(item, dict)}

    extra_pollers: dict[str, list] = {}
    unique_extra: list[dict] = []
    poller_dir = app_dir / "deploy" / "installed_devices"
    if poller_dir.exists():
        for f in sorted(poller_dir.glob("*.json")):
            lst = _load_json_list(f)
            if lst:
                extra_pollers[f.name] = lst
                for item in lst:
                    if not isinstance(item, dict):
                        continue
                    k = _device_dedup_key(item)
                    if k not in seen_keys:
                        seen_keys.add(k)
                        unique_extra.append(item)

    total = len(primary) + len(seed_devices) + len(unique_extra)
    return {
        "modbus": modbus,
        "generic": generic,
        "modular": modular,
        "deploy_modbus": deploy_modbus,
        "seed_devices": seed_devices,
        "extra_pollers": extra_pollers,
        "unique_extra": unique_extra,
        "primary": primary,
        "total": total,
    }


def find_snmp_seed_path(app_dir: Path) -> Path | None:
    direct = app_dir / "snmp-config.seed.json"
    if direct.exists():
        return direct
    proto_dir = app_dir / "protocol_out"
    if proto_dir.exists():
        candidates = sorted(proto_dir.rglob("snmp-config.seed.json"))
        if candidates:
            return candidates[0]
    return None


def parse_snmp_seed(seed_path: Path) -> dict | None:
    data = _load_json(seed_path)
    if not isinstance(data, dict):
        return None
    sys_oid = data.get("sysOID", ".1.3.6.1.4.1.10000")
    oid_struct = str(data.get("oidStructure", ""))
    oid_struct_clean = oid_struct.strip(".")
    sections = data.get("sections", {}) if isinstance(data.get("sections"), dict) else {}
    parameters = data.get("parameters", {}) if isinstance(data.get("parameters"), dict) else {}
    total_oids = sum(len(v) for v in parameters.values() if isinstance(v, dict))

    section_rows = []
    for sec_name, sec_info in sections.items():
        if not isinstance(sec_info, dict):
            continue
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
        section_rows.append({
            "number": sec_num,
            "name": sec_name,
            "files": matched_files,
            "oid_count": sec_oid_count,
            "description": desc,
        })

    return {
        "product": data.get("product", "unknown"),
        "sysOID": sys_oid,
        "oidStructure": oid_struct,
        "total_oids": total_oids,
        "section_rows": section_rows,
        "parameters": parameters,
    }


def _scan_files_by_category(root_dir: Path | None, max_depth: int = 5) -> dict[str, list[str]]:
    buckets = {
        "models_3d": [],
        "raw_cad": [],
        "kicad_pcb": [],
        "images": [],
        "docs_data": [],
        "test_logs": [],
        "wiring_hints": [],
        "pinout_hints": [],
        "wi_qc_hints": [],
        "bom_hints": [],
        "delta_hints": [],
    }
    if not root_dir or not root_dir.exists():
        return buckets

    base_depth = len(root_dir.resolve().parts)
    for path in sorted(root_dir.rglob("*")):
        if any(part in IGNORED_DIRS for part in path.parts):
            continue
        if len(path.resolve().parts) - base_depth > max_depth:
            continue
        if not path.is_file():
            continue
        ext = path.suffix.lower()
        name_low = path.name.lower()
        rel = str(path.relative_to(root_dir))
        if ext in MODEL_3D_EXTS:
            buckets["models_3d"].append(rel)
        elif ext in RAW_CAD_EXTS:
            buckets["raw_cad"].append(rel)
        elif ext in KICAD_PCB_EXTS or (ext == ".zip" and any(k in name_low for k in ("pcb", "gerber", "kicad", "altium", "eagle"))):
            buckets["kicad_pcb"].append(rel)
        elif ext in IMAGE_EXTS:
            buckets["images"].append(rel)
        elif ext in DOC_DATA_EXTS:
            buckets["docs_data"].append(rel)

        # Skip code/config files for documentary evidence hints (prevents e.g. vitest.config.ts -> TEST: READY_AUTO)
        is_code_or_cfg = ext in CODE_CONFIG_EXTS or ".config." in name_low or name_low.endswith(".config")
        if not is_code_or_cfg and ext in (DOC_DATA_EXTS | IMAGE_EXTS | KICAD_PCB_EXTS | {".zip"}):
            if any(k in name_low for k in ("wiring", "schematic", "sld", "panel-layout", "electrical")):
                buckets["wiring_hints"].append(rel)
            if any(k in name_low for k in ("pinout", "gpio", "connector")):
                buckets["pinout_hints"].append(rel)
            if any(k in name_low for k in ("work-instruction", "sop", "assembly", "qc-", "quality-control")):
                buckets["wi_qc_hints"].append(rel)
            if any(k in name_low for k in ("bom", "boq", "spare", "parts-list")):
                buckets["bom_hints"].append(rel)
            if any(k in name_low for k in ("test-report", "junit", "vitest", "pytest", "burn-in")):
                buckets["test_logs"].append(rel)
            if any(k in name_low for k in ("addendum", "delta", "override-notes")):
                buckets["delta_hints"].append(rel)
    return buckets


def _detect_web_3d_viewer(app_dir: Path, manifest: dict) -> bool:
    if any("3d" in m.lower() or "rack" in m.lower() for m in manifest.get("modules", [])):
        return True
    for candidate in ("troika-three-text.d.ts",):
        if (app_dir / candidate).exists():
            return True
    pkg = _load_json(app_dir / "package.json")
    if isinstance(pkg, dict):
        deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
        if any(k in deps for k in ("three", "@react-three/fiber", "@react-three/drei")):
            return True
    return False


def scan_sources(
    app_dir: Path,
    docms_product: str,
    variant: str | None = None,
    firmware_dir: Path | None = None,
    node_dir: Path | None = None,
    extra_sources_dir: Path | None = None,
) -> dict:
    app_dir = Path(app_dir).resolve()
    firmware_dir = Path(firmware_dir).resolve() if firmware_dir else None
    node_dir = Path(node_dir).resolve() if node_dir else None
    extra_sources_dir = Path(extra_sources_dir).resolve() if extra_sources_dir else None

    pkg = _load_json(app_dir / "package.json") or {}
    manifest = parse_product_manifest(app_dir / "product.manifest.ts")
    devices = collect_installed_devices(app_dir)
    snmp_path = find_snmp_seed_path(app_dir)
    snmp = parse_snmp_seed(snmp_path) if snmp_path else None

    has_pkg = (app_dir / "package.json").exists()
    has_manifest = (app_dir / "product.manifest.ts").exists()
    has_mw = (app_dir / "middleware.manifest.py").exists()
    has_docker = (app_dir / "Dockerfile").exists() or any(app_dir.glob("docker-compose*.yml")) or any((app_dir / "deploy").glob("docker-compose*.yml"))
    has_env = (app_dir / ".env.example").exists() or (app_dir / ".env").exists()
    has_app_ui = (app_dir / "app").exists() or has_pkg
    has_3d_viewer = _detect_web_3d_viewer(app_dir, manifest)
    has_devices = devices["total"] > 0
    has_snmp = snmp is not None and snmp["total_oids"] > 0
    has_mqtt = (app_dir / "deploy" / "mqtt_config.json").exists() or has_devices or any(app_dir.glob("dummy_data*.json"))
    has_firmware = bool(firmware_dir and firmware_dir.exists() and any(firmware_dir.iterdir()))
    has_node = bool(node_dir and node_dir.exists() and any(node_dir.iterdir()))
    has_changelog = (app_dir / "CHANGELOG.md").exists() or (app_dir.parent.parent / "CHANGELOG.md").exists()

    app_assets = _scan_files_by_category(app_dir, max_depth=4)
    extra_assets = _scan_files_by_category(extra_sources_dir, max_depth=4)
    fw_assets = _scan_files_by_category(firmware_dir, max_depth=3)

    all_3d = app_assets["models_3d"] + extra_assets["models_3d"]
    all_raw_cad = app_assets["raw_cad"] + extra_assets["raw_cad"]
    all_kicad = app_assets["kicad_pcb"] + extra_assets["kicad_pcb"] + fw_assets["kicad_pcb"]
    all_images = extra_assets["images"]
    all_wiring = extra_assets["wiring_hints"] + all_kicad
    all_pinout = extra_assets["pinout_hints"] + fw_assets["pinout_hints"] + all_kicad
    all_wi_qc = extra_assets["wi_qc_hints"]
    all_bom = extra_assets["bom_hints"]
    all_test_logs = app_assets["test_logs"] + extra_assets["test_logs"]
    all_delta = extra_assets["delta_hints"]

    # Discover sibling apps (read-only) for FM / CAT
    siblings = []
    if app_dir.parent.name == "apps":
        for sib in sorted(app_dir.parent.iterdir()):
            if sib.is_dir() and sib != app_dir and (sib / "product.manifest.ts").exists():
                siblings.append(sib.name)

    def _classify(item: dict) -> dict:
        code = item["code"]
        status = "NEEDS_USER_SOURCE"
        found = []
        missing = []

        if code == "BR":
            if has_app_ui or has_manifest:
                found.append("Web UI & product.manifest.ts")
            if has_3d_viewer:
                found.append("Live web 3D viewer")
            if all_3d:
                found.append(f"3D models: {', '.join(all_3d[:3])}")
            if all_images:
                found.append(f"Extra images: {len(all_images)} file(s)")
            if all_images or all_3d or (has_3d_viewer and has_manifest):
                status = "READY_AUTO"
            elif has_app_ui or has_manifest:
                status = "PARTIAL"
                missing.append("High-res hardware photo or 3D render (.png/.glb) + marketing highlights (can capture web UI only if approved)")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("Product feature brief + hardware photos/3D renders")
            if all_raw_cad and not all_3d and not all_images:
                missing.append(f"Raw CAD detected ({', '.join(all_raw_cad[:3])}): export PNG or GLB render because headless Chrome cannot parse CAD directly")

        elif code == "DS":
            if has_manifest:
                found.append("product.manifest.ts")
            if has_devices:
                found.append(f"{devices['total']} installed/seeded devices")
            if has_snmp:
                found.append(f"{snmp['total_oids']} SNMP OIDs")
            if all_bom:
                found.append(f"BOM/spec files: {', '.join(all_bom[:3])}")
            if has_manifest or has_devices or has_snmp:
                status = "READY_AUTO" if all_bom and (all_images or all_3d or has_3d_viewer) else "PARTIAL"
                if not all_bom:
                    missing.append("Physical dimensions, weight, operating temp, & electrical power ratings (will mark [TBD] if not provided)")
                if not (all_images or all_3d or has_3d_viewer):
                    missing.append("Product photo or 3D hardware render (.png/.glb)")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("Technical specifications, dimensions, power ratings, & product image")
            if all_raw_cad and not all_3d and not all_images:
                missing.append(f"Raw CAD detected ({', '.join(all_raw_cad[:3])}): export PNG or GLB render for Datasheet")

        elif code == "CAT":
            if siblings:
                found.append(f"{len(siblings)} sibling app(s): {', '.join(siblings[:4])}")
            if has_manifest or siblings:
                status = "PARTIAL"
                missing.append("Multi-variant commercial highlights, pricing tiers/SKU codes, & product photos")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("Multi-variant specs & product catalog imagery")

        elif code in ("PROP", "QA", "HO", "SAT", "SL"):
            status = "TEMPLATE_ONLY"
            if has_manifest or has_devices:
                found.append("Product scope/device baseline from codebase")
            missing.append("Project/client-specific fields left as fillable form template")

        elif code == "ADD":
            if all_delta:
                status = "READY_AUTO"
                found.append(f"Delta notes: {', '.join(all_delta[:3])}")
            else:
                status = "TEMPLATE_ONLY"
                missing.append("Optional site/variant delta notes (generates addendum template)")

        elif code == "UM":
            if has_app_ui and has_manifest:
                status = "READY_AUTO"
                found.append("Web UI routes, product.manifest.ts, live browser capture")
            elif has_app_ui:
                status = "PARTIAL"
                found.append("Web UI app directory")
                missing.append("product.manifest.ts (verify active menus/roles)")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("Running web app URL or UI screen descriptions")

        elif code == "AM":
            if has_app_ui and (has_mw or has_snmp or has_env):
                status = "READY_AUTO"
                found.append("Admin/config UI, middleware/protocol config, .env")
            elif has_app_ui:
                status = "PARTIAL"
                found.append("Web UI app directory")
                missing.append("Middleware/protocol & backup admin configuration details")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("Admin configuration routes & system settings documentation")

        elif code == "IG":
            if has_docker or has_env or has_mw:
                status = "READY_AUTO"
                found.append("Dockerfile/compose, .env.example, middleware.manifest.py")
            else:
                status = "PARTIAL" if has_pkg else "NEEDS_USER_SOURCE"
                missing.append("Deployment compose/env files & physical mounting/wiring prerequisites")

        elif code == "CC":
            if has_devices or has_snmp or has_mw:
                status = "READY_AUTO"
                found.append(f"Devices ({devices['total']}), SNMP ({snmp['total_oids'] if snmp else 0} OIDs), middleware")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("Installed device list / protocol config for commissioning checklist")

        elif code == "WD":
            if all_wiring:
                status = "READY_AUTO"
                found.append(f"Wiring/schematic files: {', '.join(all_wiring[:3])}")
            elif has_devices or has_mw:
                status = "PARTIAL"
                found.append("Serial/I2C/LAN bus mapping from installed_devices/middleware")
                missing.append("Electrical wiring diagram / KiCad schematic / panel terminal drawing (PDF/PNG/KiCad)")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("Electrical wiring diagram & terminal schedule")

        elif code == "FAT":
            if has_devices or has_snmp or has_manifest:
                status = "READY_AUTO"
                found.append("Device list, protocol OIDs, & active UI modules for deterministic test cases")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("Product device/feature list for FAT test protocol")

        elif code == "UAT":
            if has_manifest or has_app_ui:
                status = "READY_AUTO"
                found.append("Active UI routes & modules from product.manifest.ts")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("User workflow list & acceptance criteria")

        elif code == "DEP":
            if has_pkg or has_docker or has_env:
                status = "PARTIAL"
                found.append("package.json/Dockerfile/env baseline")
                missing.append("Site host IP, deployed container tag, & deployment timestamp (marked [TBD])")
            else:
                status = "TEMPLATE_ONLY"
                missing.append("Deployment record template")

        elif code == "CFG":
            if has_devices or has_snmp or has_mqtt or has_env:
                status = "READY_AUTO"
                found.append("installed_devices, mqtt/snmp config, .env")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("IP table, device IDs, ports, & sensor mapping")

        elif code in ("MG", "TS", "KL"):
            if has_docker or has_mw or has_devices or has_snmp or has_app_ui:
                status = "READY_AUTO"
                found.append("App/middleware stack, device pollers, protocol configs")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("System stack & operational procedures")

        elif code == "RN":
            if has_pkg or has_changelog or (app_dir / ".git").exists() or (app_dir.parent.parent / ".git").exists():
                status = "READY_AUTO"
                found.append("package.json version / CHANGELOG / git history")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("Release version & changelog notes")

        elif code == "SP":
            if all_bom:
                status = "READY_AUTO"
                found.append(f"BOM/spare files: {', '.join(all_bom[:3])}")
            elif has_devices:
                status = "PARTIAL"
                found.append(f"Device part numbers/manufacturers from {devices['total']} installed devices")
                missing.append("Recommended spare quantities, lead times, & non-sensor mechanical spares (marked [TBD])")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("Equipment BOM / spare part list")

        elif code == "FM":
            if has_manifest:
                status = "READY_AUTO"
                found.append(f"product.manifest.ts (+ {len(siblings)} sibling app(s))")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("product.manifest.ts or feature comparison table")

        elif code == "EL":
            if has_devices or all_bom:
                status = "READY_AUTO"
                found.append(f"{devices['total']} installed/seeded devices" + (f" + BOM ({len(all_bom)})" if all_bom else ""))
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("installed_devices_*.json, seed-devices.js, or hardware BOM")

        elif code == "PO":
            if all_pinout:
                status = "READY_AUTO"
                found.append(f"Pinout/KiCad files: {', '.join(all_pinout[:3])}")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("KiCad schematic, hardware pinout table, or firmware GPIO header")

        elif code == "RM":
            if has_snmp:
                status = "READY_AUTO"
                found.append(f"snmp-config.seed.json ({snmp['total_oids']} OIDs, oidStructure={snmp['oidStructure']})")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("snmp-config.seed.json / Modbus register map")

        elif code == "QC":
            if all_wi_qc:
                status = "READY_AUTO"
                found.append(f"QC docs: {', '.join(all_wi_qc[:3])}")
            elif has_devices or has_mw or has_snmp:
                status = "PARTIAL"
                found.append("Software/poller/protocol verification baseline")
                missing.append("Physical production QC tolerances & inspection criteria (marked [TBD])")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("Production QC procedures & acceptance criteria")

        elif code == "WI":
            if all_wi_qc:
                status = "READY_AUTO"
                found.append(f"Work instructions: {', '.join(all_wi_qc[:3])}")
            elif has_docker or has_mw or has_firmware:
                status = "PARTIAL"
                found.append("Software/firmware provisioning & flashing steps")
                missing.append("Physical hardware assembly/soldering/panel-build steps (marked [TBD])")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("Production & assembly work instruction source")

        elif code == "FW":
            if has_firmware or has_node:
                status = "READY_AUTO"
                found.append("Firmware/Node repository linked")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("Pass --firmware-dir (or --node-dir) pointing to firmware repo/release notes")

        elif code == "API":
            if has_mqtt or has_app_ui:
                status = "READY_AUTO"
                found.append("App HTTP API routes & MQTT topics/payloads")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("API route handlers & MQTT payload definitions")

        elif code == "ARCH":
            if has_app_ui or has_mw or has_docker:
                status = "READY_AUTO"
                found.append("App, middleware manifest, Docker/protocol topology")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("System architecture overview & hardware/software diagram inputs")

        elif code == "PCB":
            if all_kicad:
                status = "READY_AUTO"
                found.append(f"CAD/KiCad files: {', '.join(all_kicad[:4])}")
            else:
                status = "NEEDS_USER_SOURCE"
                missing.append("KiCad/Altium/Gerber PCB archive (.zip or source folder) to package")

        elif code == "TEST":
            if all_test_logs:
                status = "READY_AUTO"
                found.append(f"Test logs/reports: {', '.join(all_test_logs[:3])}")
            else:
                status = "TEMPLATE_ONLY"
                missing.append("No test report logs found (generates engineering test report template)")

        return {
            **item,
            "status": status,
            "found": found,
            "missing": missing,
        }

    codes_report = [_classify(item) for item in DOCMS_TAXONOMY]
    counts = {s: sum(1 for c in codes_report if c["status"] == s) for s in ("READY_AUTO", "PARTIAL", "NEEDS_USER_SOURCE", "TEMPLATE_ONLY")}

    return {
        "generated_date": date.today().isoformat(),
        "docms_product": docms_product,
        "variant": variant,
        "app_dir": str(app_dir),
        "app_name": app_dir.name,
        "app_version": pkg.get("version", "1.0.0"),
        "firmware_dir": str(firmware_dir) if firmware_dir else None,
        "node_dir": str(node_dir) if node_dir else None,
        "extra_sources_dir": str(extra_sources_dir) if extra_sources_dir else None,
        "summary": {
            "device_count": devices["total"],
            "snmp_oid_count": snmp["total_oids"] if snmp else 0,
            "has_3d_viewer": has_3d_viewer,
            "models_3d": all_3d,
            "raw_cad": all_raw_cad,
            "kicad_pcb": all_kicad,
            "extra_images": all_images,
            "siblings": siblings,
            "status_counts": counts,
        },
        "codes": codes_report,
    }


def render_readiness_markdown(report: dict) -> str:
    s = report["summary"]
    counts = s["status_counts"]
    variant_label = f" (Variant: `{report['variant']}`)" if report.get("variant") else ""
    lines = [
        f"# Source Readiness Report — `{report['docms_product']}`{variant_label}",
        "",
        f"- **Audit Date:** `{report['generated_date']}`",
        f"- **Target App:** `{report['app_dir']}` (v{report['app_version']})",
        f"- **Installed/Seeded Devices:** {s['device_count']} | **SNMP OIDs:** {s['snmp_oid_count']} | **Web 3D Viewer:** {'Yes' if s['has_3d_viewer'] else 'No'}",
        f"- **Status Totals (34 Codes):** `READY_AUTO`: {counts['READY_AUTO']} · `PARTIAL`: {counts['PARTIAL']} · `NEEDS_USER_SOURCE`: {counts['NEEDS_USER_SOURCE']} · `TEMPLATE_ONLY`: {counts['TEMPLATE_ONLY']}",
        "",
    ]

    if report.get("variant"):
        lines.extend([
            "> **DocMS Bulk-Import Variant Note:** `DocsMS/lib/docms/import-scanner.ts` currently parses filenames without `knownProducts`, so `<Product>_<Variant>_<Code>_...` can be misread as `product=<Product>_<Variant>` during server bulk import (single-file UI upload with variant selection works normally). Use `--variant-in-name` in `docms_pdf.py` if you plan to bulk-import this folder directly into DocMS.",
            "",
        ])

    if s["raw_cad"]:
        lines.extend([
            f"> **Raw CAD Warning:** Detected native CAD file(s): `{', '.join(s['raw_cad'])}`. Headless Chrome cannot render `.step`/`.iges`/`.sldprt` directly—please export **PNG** renders or **GLB** models for `BR`/`DS`.",
            "",
        ])

    # Sources needed from user section
    needs = [c for c in report["codes"] if c["status"] in ("NEEDS_USER_SOURCE", "PARTIAL") and c["missing"]]
    if needs:
        lines.append("## Notes: Sources Needed From User (Before Generating)")
        lines.append("")
        for c in needs:
            req_tag = "Required" if c["required"] else "Optional"
            lines.append(f"- **`{c['code']}` ({c['default_name']}, {req_tag}, `{c['status']}`):** {'; '.join(c['missing'])}")
        lines.append("")

    # Full 5-pack readiness table + progress checkboxes
    packs = [
        "01_Sales_Pack",
        "02_User_Pack",
        "03_Delivery_Pack",
        "04_Support_Pack",
        "05_Engineering_Source",
    ]
    lines.append("## Readiness Matrix & Generation Checklist (5 Packs / 34 Codes)")
    lines.append("")
    for pack in packs:
        pack_items = [c for c in report["codes"] if c["pack"] == pack]
        lines.append(f"### `{pack}`")
        lines.append("| Done | Code | Document | Req | Status | Discovered Sources | Notes / Missing |")
        lines.append("|---|---|---|---|---|---|---|")
        for c in pack_items:
            req = "Yes" if c["required"] else "No"
            found_str = "; ".join(c["found"]) if c["found"] else "-"
            miss_str = "; ".join(c["missing"]) if c["missing"] else "-"
            lines.append(f"| [ ] | `{c['code']}` | {c['default_name']} | {req} | `{c['status']}` | {found_str} | {miss_str} |")
        lines.append("")

    return "\n".join(lines)


def render_hardware_input_template(report: dict) -> str:
    variant_str = f" ({report['variant']})" if report.get("variant") else ""
    lines = [
        f"# Hardware & Site Input Template — `{report['docms_product']}`{variant_str}",
        "",
        "Fill in available physical, electrical, wiring, and commercial specs below, then re-run `iot-docms-pack`.",
        "Leave unknown items as `[TBD]`.",
        "",
        "## 1. Physical, Electrical & Environmental Specs (`DS`, `BR`)",
        "- **Dimensions (W × D × H):** `[TBD]`",
        "- **Weight:** `[TBD]`",
        "- **Enclosure / IP Rating:** `[TBD]`",
        "- **Input Power / Max Consumption:** `[TBD]`",
        "- **Operating Temperature / Humidity:** `[TBD]`",
        "- **Product Photos / 3D Renders:** Place `.png`/`.jpg` or `.glb`/`.gltf`/`.stl` in this `sources/` folder.",
        "",
        "## 2. Wiring, Pinout & PCB (`WD`, `PO`, `PCB`)",
        "- **Electrical Schematic / Wiring Diagram:** Place `.pdf`/`.png`/`.kicad_sch` in `sources/`.",
        "- **Controller Pinout / Terminal Table:** `[TBD]`",
        "- **PCB Archive (Gerber/KiCad/Altium):** Place `.zip` (with `pcb`/`gerber`/`kicad` in filename) in `sources/`.",
        "",
        "## 3. Production, Spares & Project Info (`WI`, `QC`, `SP`, `HO`, `SAT`)",
        "- **Mechanical / Panel BOM & Recommended Spare Qty:** `[TBD]`",
        "- **Production Assembly & QC Tolerances:** `[TBD]`",
        "- **Target Site IP / Host / Project Name:** `[TBD]`",
        "",
    ]
    return "\n".join(lines)


def extract_data(app_dir: Path, kinds: list[str], sibling_apps_dir: Path | None = None) -> str:
    app_dir = Path(app_dir).resolve()
    req = {k.strip().upper() for k in kinds}
    if "ALL" in req:
        req = {"EL", "RM", "FM", "CFG", "API"}

    out: list[str] = []

    if "EL" in req:
        devs = collect_installed_devices(app_dir)
        combined_json = devs["primary"] + devs["unique_extra"]
        out.append("## EL — Equipment & Installed Devices Extract")
        out.append(
            f"Total devices: **{devs['total']}** (primary JSON: {len(devs['primary'])}, "
            f"unique deploy JSON: {len(devs['unique_extra'])}, seed-devices.js: {len(devs['seed_devices'])})"
        )
        if devs["deploy_modbus"] and len(devs["deploy_modbus"]) != len(devs["modbus"]):
            out.append(
                f"\n> **Root vs Deploy Discrepancy:** `installed_devices_modbus.json` ({len(devs['modbus'])}) "
                f"differs from `deploy/installed_devices_modbus.json` ({len(devs['deploy_modbus'])})."
            )
        out.append("")
        if combined_json:
            out.append("| No. | Name | Part Number | Manufacturer | Protocol | Address / Bus | MQTT Topic | Interval |")
            out.append("|---|---|---|---|---|---|---|---|")
            for idx, item in enumerate(combined_json, 1):
                prof = item.get("profile", {}) if isinstance(item, dict) else {}
                ps = item.get("protocol_setting", {}) if isinstance(item, dict) else {}
                if ps.get("ip_address"):
                    addr = f"{ps.get('ip_address')}:{ps.get('port', 161)}"
                elif ps.get("address") is not None:
                    addr = f"addr={ps.get('address')} (bus={ps.get('device_bus', ps.get('port', '-'))})"
                else:
                    addr = "-"
                out.append(
                    f"| {idx} | {prof.get('name', '-')} | `{prof.get('part_number', '-')}` | {prof.get('manufacturer', '-')} | "
                    f"{ps.get('protocol', '-')} | `{addr}` | `{prof.get('topic', '-')}` | {prof.get('interval_publish', '-')}s |"
                )
            out.append("")
        if devs["seed_devices"]:
            out.append("### Seeded Application Devices (`scripts/seed-devices.js`)")
            out.append("| No. | Name | Part Number | Manufacturer | Protocol | Address | MQTT Topic |")
            out.append("|---|---|---|---|---|---|---|")
            for idx, d in enumerate(devs["seed_devices"], 1):
                out.append(
                    f"| {idx} | {d.get('name', '-')} | `{d.get('partNumber', '-')}` | {d.get('manufacturer', '-')} | "
                    f"{d.get('protocol', '-')} | `{d.get('address', '-')}` | `{d.get('topic', '-')}` |"
                )
            out.append("")

    if "RM" in req or "RM-FULL" in req:
        snmp_path = find_snmp_seed_path(app_dir)
        snmp = parse_snmp_seed(snmp_path) if snmp_path else None
        out.append("## RM — Register Map & SNMP OID Extract")
        if not snmp:
            out.append("_No `snmp-config.seed.json` found._\n")
        else:
            out.append(f"Product: `{snmp['product']}` | sysOID: `{snmp['sysOID']}` | oidStructure: `{snmp['oidStructure']}` | Total OIDs: **{snmp['total_oids']}**")
            out.append("")
            out.append("| No. | Section | File Parameter | Jumlah OID | Deskripsi |")
            out.append("|---|---|---|---|---|")
            for row in snmp["section_rows"]:
                files_cell = ", ".join(f"`{f}`" for f in row["files"]) if row["files"] else "-"
                out.append(f"| {row['number']} | {row['name']} | {files_cell} | {row['oid_count']} | {row['description']} |")
            out.append("")
            if "RM-FULL" in req:
                for fname, params in snmp["parameters"].items():
                    if not isinstance(params, dict):
                        continue
                    out.append(f"### {fname} ({len(params)} OID)")
                    out.append("| Full OID | CustomName | VarName | Topic MQTT | Access | Contoh Value |")
                    out.append("|---|---|---|---|---|---|")
                    for rel_oid, entry in params.items():
                        full_oid = f"{snmp['sysOID']}.{rel_oid}.0"
                        cname = entry.get("CustomName", "-")
                        vname = entry.get("VarName", "-")
                        topic = entry.get("Topic", "-")
                        access = entry.get("Access", "-")
                        val = str(entry.get("Value", "-")).replace("|", "\\|")
                        out.append(f"| `{full_oid}` | `{cname}` | `{vname}` | `{topic}` | {access} | {val} |")
                    out.append("")

    if "FM" in req:
        out.append("## FM — Feature Matrix Extract")
        sib_root = sibling_apps_dir or (app_dir.parent if app_dir.parent.name == "apps" else None)
        apps_to_compare: list[tuple[str, dict]] = [(app_dir.name, parse_product_manifest(app_dir / "product.manifest.ts"))]
        if sib_root and sib_root.exists():
            for sib in sorted(sib_root.iterdir()):
                if sib.is_dir() and sib != app_dir and (sib / "product.manifest.ts").exists():
                    apps_to_compare.append((sib.name, parse_product_manifest(sib / "product.manifest.ts")))
        all_mods = sorted({m for _, data in apps_to_compare for m in data.get("modules", [])})
        if all_mods:
            header = "| Module | " + " | ".join(name for name, _ in apps_to_compare) + " |"
            sep = "|---|" + "|".join("---" for _ in apps_to_compare) + "|"
            out.append(header)
            out.append(sep)
            for mod_name in all_mods:
                cells = ["Yes" if mod_name in data.get("modules", []) else "-" for _, data in apps_to_compare]
                out.append(f"| `{mod_name}` | " + " | ".join(cells) + " |")
            out.append("")
        else:
            out.append("_No `productModules` found in `product.manifest.ts`._\n")

    if "CFG" in req:
        out.append("## CFG — Configuration Sheet Extract")
        env_file = app_dir / ".env.example"
        if env_file.exists():
            out.append("### Environment Variables (`.env.example`)")
            out.append("| Key | Default / Example |")
            out.append("|---|---|")
            for raw in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
                raw = raw.strip()
                if not raw or raw.startswith("#") or "=" not in raw:
                    continue
                k, v = raw.split("=", 1)
                if any(s in k.upper() for s in ("SECRET", "PASSWORD", "TOKEN", "KEY")) and v:
                    v = "<REDACTED>"
                out.append(f"| `{k.strip()}` | `{v.strip()}` |")
            out.append("")
        mqtt_cfg = _load_json(app_dir / "deploy" / "mqtt_config.json")
        if mqtt_cfg:
            out.append("### MQTT Config (`deploy/mqtt_config.json`)")
            out.append(f"```json\n{json.dumps(mqtt_cfg, indent=2)}\n```\n")
        snmp_cfg = parse_snmp_seed(find_snmp_seed_path(app_dir)) if find_snmp_seed_path(app_dir) else None
        if snmp_cfg:
            out.append("### SNMP Agent Summary")
            out.append(f"- `sysOID`: `{snmp_cfg['sysOID']}` | `oidStructure`: `{snmp_cfg['oidStructure']}` | Total OIDs: **{snmp_cfg['total_oids']}**\n")
        devs_cfg = collect_installed_devices(app_dir)
        if devs_cfg["primary"] or devs_cfg["unique_extra"]:
            out.append("### Device Network & Bus Allocation")
            out.append("| Name | Protocol | Address / Bus | MQTT Topic |")
            out.append("|---|---|---|---|")
            for item in devs_cfg["primary"] + devs_cfg["unique_extra"]:
                prof = item.get("profile", {}) if isinstance(item, dict) else {}
                ps = item.get("protocol_setting", {}) if isinstance(item, dict) else {}
                addr = f"{ps.get('ip_address')}:{ps.get('port', 161)}" if ps.get("ip_address") else (
                    f"addr={ps.get('address')} (bus={ps.get('device_bus', ps.get('port', '-'))})" if ps.get("address") is not None else "-"
                )
                out.append(f"| {prof.get('name', '-')} | {ps.get('protocol', '-')} | `{addr}` | `{prof.get('topic', '-')}` |")
            out.append("")

    if "API" in req:
        out.append("## API — MQTT Topics & HTTP Routes Extract")
        devs = collect_installed_devices(app_dir)
        topics = sorted({
            *(item.get("profile", {}).get("topic") for item in devs["primary"] if isinstance(item, dict) and item.get("profile", {}).get("topic")),
            *(d.get("topic") for d in devs["seed_devices"] if d.get("topic")),
        })
        if topics:
            out.append("### Discovered MQTT Topics")
            for t in topics:
                out.append(f"- `{t}`")
            out.append("")
        api_dir = app_dir / "app" / "api"
        if api_dir.exists():
            routes = sorted(str(p.parent.relative_to(app_dir / "app")) for p in api_dir.rglob("route.ts*"))
            if routes:
                out.append("### Discovered Next.js API Routes")
                for r in routes:
                    out.append(f"- `/{r}`")
                out.append("")

    return "\n".join(out).strip() + "\n"


def main():
    parser = argparse.ArgumentParser(description="Audit product sources and extract deterministic data for iot-docms-pack.")
    parser.add_argument("--app-dir", required=True, help="Path to target product app directory (e.g., apps/smartrack-customer)")
    parser.add_argument("--docms-product", required=True, help="DocMS Product slug (e.g., Smart_Rack, Container, PTU)")
    parser.add_argument("--variant", help="Optional variant slug (e.g., Customer, 20ft)")
    parser.add_argument("--firmware-dir", help="Optional path to firmware repository")
    parser.add_argument("--node-dir", help="Optional path to edge/node repository")
    parser.add_argument("--extra-sources-dir", help="Optional path to extra hardware/3D/KiCad/BOQ sources")
    parser.add_argument("--out-dir", help="Optional output folder where SOURCE_READINESS.md will be written")
    parser.add_argument("--extract", help="Comma-separated extracts to print: EL,RM,FM,CFG,API or ALL")
    parser.add_argument("--json", action="store_true", help="Emit JSON readiness report to stdout")
    args = parser.parse_args()

    app_path = Path(args.app_dir).resolve()
    if not app_path.exists():
        raise SystemExit(f"App directory not found: {app_path}")

    if args.extract:
        kinds = [k.strip() for k in args.extract.split(",") if k.strip()]
        print(extract_data(app_path, kinds))
        return

    report = scan_sources(
        app_dir=app_path,
        docms_product=args.docms_product,
        variant=args.variant,
        firmware_dir=Path(args.firmware_dir) if args.firmware_dir else None,
        node_dir=Path(args.node_dir) if args.node_dir else None,
        extra_sources_dir=Path(args.extra_sources_dir) if args.extra_sources_dir else None,
    )

    md = render_readiness_markdown(report)
    if args.out_dir:
        out_dir = Path(args.out_dir).resolve()
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "SOURCE_READINESS.md").write_text(md, encoding="utf-8")
        sources_dir = out_dir / "sources"
        sources_dir.mkdir(parents=True, exist_ok=True)
        tpl_path = sources_dir / "HARDWARE_INPUT_TEMPLATE.md"
        if not tpl_path.exists():
            tpl_path.write_text(render_hardware_input_template(report), encoding="utf-8")

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(md)


if __name__ == "__main__":
    main()
