#!/usr/bin/env python3
"""Extract clean, hole-free KiCad silkscreen polygons and SVG from a logo image.

Traces foreground shapes from a raster logo (e.g. white GSPE logo on dark blue)
using OpenCV contours and decomposes any polygons with interior holes (like the
outer frame or the letter 'P') into simple zero-hole polygons so KiCad's
`(gr_poly ...)` renders cleanly in PCB Editor, Gerbers, GLB, STEP, and 3D View.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from shapely.geometry import GeometryCollection, MultiPolygon, Polygon, box

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
DEFAULT_IMAGE = ASSETS_DIR / "gspe-logo.jpg"
DEFAULT_OUT_JSON = ASSETS_DIR / "gspe-logo-polygons.json"
DEFAULT_OUT_SVG = ASSETS_DIR / "gspe-logo-white.svg"


def split_polygon_holes(poly: Polygon, overlap_px: float = 0.5, depth: int = 0) -> list[Polygon]:
    """Recursively split a polygon with interior holes into simple zero-hole polygons."""
    if poly.is_empty or poly.area < 1.0:
        return []
    if not poly.interiors or depth >= 16:
        return [poly]

    minx, miny, maxx, maxy = poly.bounds
    hole = poly.interiors[0]
    cut_y = float(Polygon(hole).centroid.y)

    # Slight overlap prevents hairline seams between split halves in silkscreen/STEP.
    top_half = poly.intersection(box(minx - 1.0, miny - 1.0, maxx + 1.0, cut_y + overlap_px))
    bot_half = poly.intersection(box(minx - 1.0, cut_y - overlap_px, maxx + 1.0, maxy + 1.0))

    results: list[Polygon] = []
    for geom in (top_half, bot_half):
        results.extend(_collect_polygons(geom, overlap_px=overlap_px, depth=depth + 1))
    return results


def _collect_polygons(geom: Any, overlap_px: float, depth: int) -> list[Polygon]:
    if geom.is_empty:
        return []
    if isinstance(geom, Polygon):
        return split_polygon_holes(geom, overlap_px=overlap_px, depth=depth)
    if isinstance(geom, (MultiPolygon, GeometryCollection)):
        out: list[Polygon] = []
        for sub in geom.geoms:
            out.extend(_collect_polygons(sub, overlap_px=overlap_px, depth=depth))
        return out
    return []


def extract_logo_from_image(
    image_path: Path,
    threshold: int = 160,
    invert: bool = False,
    epsilon: float = 1.2,
    min_area: float = 100.0,
) -> dict[str, Any]:
    """Trace foreground contours from `image_path` and return normalized geometry."""
    img = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Could not read image: {image_path}")

    thresh_mode = cv2.THRESH_BINARY_INV if invert else cv2.THRESH_BINARY
    _, mask = cv2.threshold(img, threshold, 255, thresh_mode)

    contours, hierarchy = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if hierarchy is None or not contours:
        raise RuntimeError(f"No foreground contours found in {image_path}")
    hier = hierarchy[0]

    polys_with_holes: list[Polygon] = []
    svg_paths: list[list[list[tuple[float, float]]]] = []

    for idx, cnt in enumerate(contours):
        parent = int(hier[idx][3])
        if parent != -1:
            continue
        if cv2.contourArea(cnt) < min_area:
            continue

        outer_approx = cv2.approxPolyDP(cnt, epsilon, True).reshape(-1, 2)
        if len(outer_approx) < 3:
            continue
        shell = [(float(x), float(y)) for x, y in outer_approx]

        holes: list[list[tuple[float, float]]] = []
        for c_idx, c_cnt in enumerate(contours):
            if int(hier[c_idx][3]) != idx:
                continue
            if cv2.contourArea(c_cnt) < min_area:
                continue
            hole_approx = cv2.approxPolyDP(c_cnt, epsilon, True).reshape(-1, 2)
            if len(hole_approx) >= 3:
                holes.append([(float(x), float(y)) for x, y in hole_approx])

        poly = Polygon(shell, holes).buffer(0)
        if not poly.is_empty and poly.area >= min_area:
            if isinstance(poly, Polygon):
                polys_with_holes.append(poly)
            elif isinstance(poly, MultiPolygon):
                polys_with_holes.extend(p for p in poly.geoms if p.area >= min_area)
            svg_paths.append([shell, *holes])

    if not polys_with_holes:
        raise RuntimeError(f"No valid polygons extracted from {image_path}")

    all_minx = min(p.bounds[0] for p in polys_with_holes)
    all_miny = min(p.bounds[1] for p in polys_with_holes)
    all_maxx = max(p.bounds[2] for p in polys_with_holes)
    all_maxy = max(p.bounds[3] for p in polys_with_holes)

    fg_w = max(1.0, all_maxx - all_minx)
    fg_h = max(1.0, all_maxy - all_miny)
    aspect_ratio = fg_w / fg_h

    simple_polys: list[Polygon] = []
    for p in polys_with_holes:
        simple_polys.extend(split_polygon_holes(p))

    norm_polygons: list[list[list[float]]] = []
    for sp in simple_polys:
        coords = list(sp.exterior.coords)[:-1]
        if len(coords) < 3:
            continue
        norm_pts = [
            [round((x - all_minx) / fg_h, 6), round((y - all_miny) / fg_h, 6)]
            for x, y in coords
        ]
        norm_polygons.append(norm_pts)

    return {
        "source": image_path.name,
        "source_size_px": [int(img.shape[1]), int(img.shape[0])],
        "foreground_bbox_px": [round(all_minx, 2), round(all_miny, 2), round(all_maxx, 2), round(all_maxy, 2)],
        "aspect_ratio": round(aspect_ratio, 6),
        "polygon_count": len(norm_polygons),
        "polygons": norm_polygons,
        "_svg_paths": svg_paths,
        "_svg_bounds": (all_minx, all_miny, fg_w, fg_h),
    }


def write_svg(svg_path: Path, extracted: dict[str, Any]) -> None:
    """Write a clean white SVG using original outer+hole contours and evenodd fill."""
    minx, miny, fg_w, fg_h = extracted["_svg_bounds"]
    path_ds: list[str] = []
    for rings in extracted["_svg_paths"]:
        parts: list[str] = []
        for ring in rings:
            pts = [(x - minx, y - miny) for x, y in ring]
            if len(pts) < 3:
                continue
            segs = [f"M {pts[0][0]:.2f} {pts[0][1]:.2f}"]
            segs.extend(f"L {x:.2f} {y:.2f}" for x, y in pts[1:])
            segs.append("Z")
            parts.append(" ".join(segs))
        if parts:
            path_ds.append(" ".join(parts))

    svg_lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fg_w:.2f} {fg_h:.2f}" width="{fg_w:.0f}" height="{fg_h:.0f}">',
        f'  <path d="{" ".join(path_ds)}" fill="#FFFFFF" fill-rule="evenodd"/>',
        "</svg>",
        "",
    ]
    svg_path.write_text("\n".join(svg_lines), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract clean KiCad silkscreen polygons & white SVG from a logo image."
    )
    parser.add_argument("--image", type=Path, default=DEFAULT_IMAGE, help="Source logo image")
    parser.add_argument("--threshold", type=int, default=160, help="Grayscale binary threshold (0-255)")
    parser.add_argument("--invert", action="store_true", help="Invert threshold for dark-on-light logos")
    parser.add_argument("--epsilon", type=float, default=1.2, help="approxPolyDP tolerance in pixels")
    parser.add_argument("--min-area", type=float, default=100.0, help="Minimum contour area in pixels^2")
    parser.add_argument("--out-json", type=Path, default=DEFAULT_OUT_JSON, help="Output polygons JSON path")
    parser.add_argument("--out-svg", type=Path, default=DEFAULT_OUT_SVG, help="Output SVG path")
    args = parser.parse_args()

    extracted = extract_logo_from_image(
        image_path=args.image.expanduser().resolve(),
        threshold=args.threshold,
        invert=args.invert,
        epsilon=args.epsilon,
        min_area=args.min_area,
    )

    if args.out_svg:
        args.out_svg.parent.mkdir(parents=True, exist_ok=True)
        write_svg(args.out_svg, extracted)

    json_payload = {k: v for k, v in extracted.items() if not k.startswith("_")}
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(json_payload, indent=2) + "\n", encoding="utf-8")

    print(
        f"[OK] Extracted {json_payload['polygon_count']} polygon(s) from {json_payload['source']} "
        f"(aspect_ratio={json_payload['aspect_ratio']:.4f}) -> {args.out_json}, {args.out_svg}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
