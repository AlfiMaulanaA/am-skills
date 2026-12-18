#!/usr/bin/env python3
"""Add, update, verify, or remove the compact PT GSPE silkscreen watermark on a KiCad PCB.

Uses the real GSPE logo geometry extracted from `assets/gspe-logo.jpg` into
hole-free `(gr_poly ...)` silkscreen polygons, paired with the project name above
and `PT GRAHA SUMBER PRIMA ELEKTRONIK` below on `F.SilkS` or `B.SilkS`.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import uuid
from pathlib import Path
from typing import Any

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG_PATH = SKILL_DIR / "references" / "gspe-standards.json"
DEFAULT_POLYGONS_PATH = SKILL_DIR / "assets" / "gspe-logo-polygons.json"

WATERMARK_NS = uuid.UUID("6b8b4567-2c55-4a12-9e77-0192837465ab")
MAX_LOGO_POLYS = 256
TEXT_UUIDS = {
    "project_text": str(uuid.uuid5(WATERMARK_NS, "gspe-wm-project_text")),
    "company_text": str(uuid.uuid5(WATERMARK_NS, "gspe-wm-company_text")),
}
LEGACY_UUIDS = {
    str(uuid.uuid5(WATERMARK_NS, f"gspe-wm-{k}"))
    for k in ("rect", "logo_gs", "logo_pe")
}


def poly_uuid(index: int) -> str:
    """Return deterministic UUID for extracted logo polygon `index`."""
    return str(uuid.uuid5(WATERMARK_NS, f"gspe-wm-poly-{index}"))


ALL_WATERMARK_UUIDS = (
    {poly_uuid(i) for i in range(MAX_LOGO_POLYS)}
    | set(TEXT_UUIDS.values())
    | LEGACY_UUIDS
)


def escape_sexp(value: str) -> str:
    """Escape backslashes and double quotes for a KiCad S-expression string."""
    return value.replace("\\", "\\\\").replace('"', '\\"')


def load_standards(config_path: Path) -> dict[str, Any]:
    """Load GSPE KiCad standards JSON configuration."""
    with config_path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def load_logo_geometry(
    wm: dict[str, Any],
    logo_image: Path | None,
    logo_threshold: int,
    logo_invert: bool,
) -> dict[str, Any]:
    """Load normalized logo polygons from JSON cache or extract from an image."""
    if logo_image is not None:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from extract_logo_polygons import extract_logo_from_image

        return extract_logo_from_image(
            image_path=logo_image.expanduser().resolve(),
            threshold=logo_threshold,
            invert=logo_invert,
        )

    rel_or_abs = Path(wm.get("logo_polygons_file", "assets/gspe-logo-polygons.json"))
    poly_path = rel_or_abs if rel_or_abs.is_absolute() else (SKILL_DIR / rel_or_abs)
    if not poly_path.exists():
        poly_path = DEFAULT_POLYGONS_PATH
    with poly_path.open("r", encoding="utf-8") as fh:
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


def extract_edge_cuts_bbox(text: str) -> tuple[float, float, float, float] | None:
    """Compute (min_x, min_y, max_x, max_y) from all Edge.Cuts graphic items."""
    xs: list[float] = []
    ys: list[float] = []
    for kw, start, end in find_top_level_nodes(text):
        if not kw.startswith("gr_"):
            continue
        node = text[start:end]
        if '(layer "Edge.Cuts")' not in node:
            continue
        for m in re.finditer(
            r"\((?:start|end|mid|center|xy)\s+([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)\)",
            node,
        ):
            xs.append(float(m.group(1)))
            ys.append(float(m.group(2)))
    if not xs or not ys:
        return None
    return (min(xs), min(ys), max(xs), max(ys))


def remove_existing_watermark(text: str) -> tuple[str, int]:
    """Remove any existing GSPE watermark nodes (legacy or extracted polygons)."""
    ranges_to_remove: list[tuple[int, int]] = []
    for kw, start, end in find_top_level_nodes(text):
        if kw not in {"gr_rect", "gr_poly", "gr_text"}:
            continue
        node = text[start:end]
        if any(f'(uuid "{uid}")' in node for uid in ALL_WATERMARK_UUIDS):
            line_start = text.rfind("\n", 0, start)
            if line_start == -1:
                line_start = 0
            ranges_to_remove.append((line_start, end))

    if not ranges_to_remove:
        return text, 0

    cleaned = text
    for r_start, r_end in reversed(ranges_to_remove):
        cleaned = cleaned[:r_start] + cleaned[r_end:]
    return cleaned, len(ranges_to_remove)


def render_gr_poly(
    points: list[tuple[float, float]],
    stroke: float,
    layer: str,
    uid: str,
) -> str:
    """Format a filled KiCad S-expression `(gr_poly ...)` node."""
    pts_lines: list[str] = []
    row: list[str] = []
    for idx, (x, y) in enumerate(points):
        row.append(f"(xy {x:.5f} {y:.5f})")
        if len(row) == 4 or idx == len(points) - 1:
            pts_lines.append("\t\t\t" + " ".join(row))
            row = []

    return "\n".join(
        [
            "\t(gr_poly",
            "\t\t(pts",
            *pts_lines,
            "\t\t)",
            "\t\t(stroke",
            f"\t\t\t(width {stroke:.4f})",
            "\t\t\t(type solid)",
            "\t\t)",
            "\t\t(fill yes)",
            f'\t\t(layer "{escape_sexp(layer)}")',
            f'\t\t(uuid "{uid}")',
            "\t)",
        ]
    )


def render_gr_text(
    content: str,
    x: float,
    y: float,
    size: float,
    thickness: float,
    layer: str,
    uid: str,
    justify: str = "",
) -> str:
    """Format a KiCad S-expression `(gr_text ...)` node."""
    lines = [
        f'\t(gr_text "{escape_sexp(content)}"',
        f"\t\t(at {x:.4f} {y:.4f} 0)",
        f'\t\t(layer "{escape_sexp(layer)}")',
        f'\t\t(uuid "{uid}")',
        "\t\t(effects",
        "\t\t\t(font",
        f"\t\t\t\t(size {size:.3f} {size:.3f})",
        f"\t\t\t\t(thickness {thickness:.3f})",
        "\t\t\t)",
    ]
    if justify:
        lines.append(f"\t\t\t(justify {justify})")
    lines.extend(["\t\t)", "\t)"])
    return "\n".join(lines)


def build_watermark_nodes(
    project_name: str,
    company_name: str,
    layer: str,
    cx: float,
    cy: float,
    wm: dict[str, Any],
    logo_geom: dict[str, Any],
    scale: float,
) -> list[str]:
    """Build KiCad S-expression nodes for extracted logo polygons + stacked text."""
    polygons: list[list[list[float]]] = logo_geom["polygons"]
    if len(polygons) > MAX_LOGO_POLYS:
        raise ValueError(f"Logo has {len(polygons)} polygons (max {MAX_LOGO_POLYS}).")

    aspect_ratio = float(logo_geom["aspect_ratio"])
    logo_h = float(wm.get("logo_height_mm", 3.8)) * scale
    logo_w = logo_h * aspect_ratio
    poly_stroke = max(0.0, float(wm.get("logo_poly_stroke_mm", 0.04)) * scale)

    gap = float(wm.get("gap_mm", 0.9)) * scale
    proj_sz = float(wm.get("project_text_size_mm", 0.95)) * scale
    proj_th = max(0.10, float(wm.get("project_text_thickness_mm", 0.17)) * scale)
    comp_sz = float(wm.get("company_text_size_mm", 0.8)) * scale
    comp_th = max(0.10, float(wm.get("company_text_thickness_mm", 0.14)) * scale)

    for label, sz in (("project", proj_sz), ("company", comp_sz)):
        if sz < 0.8:
            print(
                f"Warning: {label} text height {sz:.3f}mm is below KiCad default 0.8mm minimum.",
                file=sys.stderr,
            )

    est_text_w = max(len(project_name) * proj_sz * 0.92, len(company_name) * comp_sz * 0.90)
    total_w = logo_w + gap + est_text_w

    is_back = layer in {"B.SilkS", "B.Silkscreen"}
    logo_y0 = cy - logo_h / 2.0

    if not is_back:
        logo_x0 = cx - total_w / 2.0
        text_x = logo_x0 + logo_w + gap
        text_justify = "left"
        poly_nodes = [
            render_gr_poly(
                [(logo_x0 + nx * logo_h, logo_y0 + ny * logo_h) for nx, ny in pts],
                poly_stroke,
                layer,
                poly_uuid(idx),
            )
            for idx, pts in enumerate(polygons)
        ]
    else:
        logo_x1 = cx + total_w / 2.0
        text_x = logo_x1 - logo_w - gap
        text_justify = "left mirror"
        poly_nodes = [
            render_gr_poly(
                [(logo_x1 - nx * logo_h, logo_y0 + ny * logo_h) for nx, ny in pts],
                poly_stroke,
                layer,
                poly_uuid(idx),
            )
            for idx, pts in enumerate(polygons)
        ]

    row_offset = logo_h * 0.21
    text_nodes = [
        render_gr_text(
            project_name,
            text_x,
            cy - row_offset,
            proj_sz,
            proj_th,
            layer,
            TEXT_UUIDS["project_text"],
            justify=text_justify,
        ),
        render_gr_text(
            company_name,
            text_x,
            cy + row_offset,
            comp_sz,
            comp_th,
            layer,
            TEXT_UUIDS["company_text"],
            justify=text_justify,
        ),
    ]

    return [*poly_nodes, *text_nodes]


def resolve_pcb(target: str) -> Path:
    """Resolve a project directory or `.kicad_pcb` file path."""
    path = Path(target).expanduser().resolve()
    if not path.exists():
        raise FileNotFoundError(f"Target not found: {path}")
    if path.is_dir():
        pcbs = sorted(path.glob("*.kicad_pcb"))
        if not pcbs:
            raise FileNotFoundError(f"No .kicad_pcb file found in {path}")
        return pcbs[0]
    if path.suffix != ".kicad_pcb":
        raise ValueError(f"Expected a .kicad_pcb file or project directory, got: {path}")
    return path


def verify_pcb(pcb_path: Path, company_name: str) -> int:
    """Verify that the image-extracted GSPE PCB watermark nodes are present."""
    text = pcb_path.read_text(encoding="utf-8")
    required = {
        "logo_poly_0": poly_uuid(0),
        "project_text": TEXT_UUIDS["project_text"],
        "company_text": TEXT_UUIDS["company_text"],
    }
    missing = [k for k, uid in required.items() if f'(uuid "{uid}")' not in text]
    if missing:
        print(
            f"[FAIL] {pcb_path}: missing GSPE watermark element(s): {', '.join(missing)}",
            file=sys.stderr,
        )
        return 1
    if company_name not in text:
        print(
            f"[FAIL] {pcb_path}: missing company watermark text '{company_name}'",
            file=sys.stderr,
        )
        return 1
    poly_count = sum(1 for i in range(MAX_LOGO_POLYS) if f'(uuid "{poly_uuid(i)}")' in text)
    print(
        f"[OK] {pcb_path}: GSPE silkscreen watermark verified ({poly_count} logo polygon(s) + 2 text elements)."
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Add, update, verify, or remove the image-extracted PT GSPE silkscreen watermark on a KiCad PCB."
    )
    parser.add_argument("target", help="KiCad project directory or .kicad_pcb file")
    parser.add_argument("--project", help="Project label above company name (e.g. 'LED BLINK')")
    parser.add_argument(
        "--preserve-case",
        action="store_true",
        help="Keep exact casing of --project instead of converting to uppercase",
    )
    parser.add_argument("--company", help="Company watermark text (default from gspe-standards.json)")
    parser.add_argument("--layer", choices=("F.SilkS", "B.SilkS"), help="Target silkscreen layer")
    parser.add_argument(
        "--position",
        choices=("bottom", "top", "center"),
        help="Auto-placement preset relative to Edge.Cuts (default: bottom)",
    )
    parser.add_argument("--x", type=float, help="Explicit horizontal center (mm)")
    parser.add_argument("--y", type=float, help="Explicit vertical center (mm)")
    parser.add_argument(
        "--margin",
        type=float,
        help="Vertical margin from Edge.Cuts top/bottom edge in mm (default: 3.2)",
    )
    parser.add_argument("--scale", type=float, default=1.0, help="Uniform watermark scale factor")
    parser.add_argument("--logo-image", type=Path, help="Optional custom logo raster image to trace on-the-fly")
    parser.add_argument("--logo-threshold", type=int, default=160, help="Binary threshold for --logo-image")
    parser.add_argument("--logo-invert", action="store_true", help="Invert threshold for dark-on-light --logo-image")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH, help="Path to gspe-standards.json")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing")
    parser.add_argument("--verify", action="store_true", help="Verify watermark presence")
    parser.add_argument("--remove", action="store_true", help="Remove watermark from PCB")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    standards = load_standards(args.config)
    wm = standards.get("pcb_watermark", {})
    company_name = args.company or wm.get("company_text", "PT GRAHA SUMBER PRIMA ELEKTRONIK")
    pcb_path = resolve_pcb(args.target)

    if args.verify:
        return verify_pcb(pcb_path, company_name)

    text = pcb_path.read_text(encoding="utf-8")
    cleaned, removed_count = remove_existing_watermark(text)

    if args.remove:
        if removed_count and not args.dry_run:
            pcb_path.write_text(cleaned, encoding="utf-8")
        print(
            f"[removed{'-dry-run' if args.dry_run else ''}] {pcb_path}: {removed_count} watermark node(s) removed."
        )
        return 0

    if not args.project:
        parser.error("--project is required when adding/updating the watermark.")

    logo_geom = load_logo_geometry(
        wm=wm,
        logo_image=args.logo_image,
        logo_threshold=args.logo_threshold,
        logo_invert=args.logo_invert,
    )

    project_name = args.project if args.preserve_case else args.project.upper()
    layer = args.layer or wm.get("default_layer", "F.SilkS")
    position = args.position or wm.get("default_position", "bottom")
    margin = args.margin if args.margin is not None else float(wm.get("margin_mm", 3.2))

    bbox = extract_edge_cuts_bbox(cleaned)
    if bbox is None and (args.x is None or args.y is None):
        raise RuntimeError(
            f"Could not determine Edge.Cuts bounding box in {pcb_path}; pass --x and --y explicitly."
        )

    if bbox is not None:
        min_x, min_y, max_x, max_y = bbox
        auto_cx = (min_x + max_x) / 2.0
        if position == "top":
            auto_cy = min_y + margin
        elif position == "center":
            auto_cy = (min_y + max_y) / 2.0
        else:
            auto_cy = max_y - margin
    else:
        auto_cx = 0.0
        auto_cy = 0.0

    cx = args.x if args.x is not None else auto_cx
    cy = args.y if args.y is not None else auto_cy

    nodes = build_watermark_nodes(
        project_name=project_name,
        company_name=company_name,
        layer=layer,
        cx=cx,
        cy=cy,
        wm=wm,
        logo_geom=logo_geom,
        scale=args.scale,
    )

    last_paren = cleaned.rfind(")")
    if last_paren == -1:
        raise RuntimeError(f"Malformed .kicad_pcb (missing closing parenthesis): {pcb_path}")

    prefix = cleaned[:last_paren].rstrip()
    suffix = cleaned[last_paren:]
    updated = prefix + "\n" + "\n".join(nodes) + "\n" + suffix

    if not args.dry_run:
        pcb_path.write_text(updated, encoding="utf-8")

    print(
        f"[applied{'-dry-run' if args.dry_run else ''}] {pcb_path} | "
        f"project='{project_name}' | company='{company_name}' | "
        f"polys={logo_geom['polygon_count']} | layer={layer} | center=({cx:.2f}, {cy:.2f}) mm"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
