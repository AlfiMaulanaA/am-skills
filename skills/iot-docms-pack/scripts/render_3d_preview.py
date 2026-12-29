#!/usr/bin/env python3
"""
Lightweight 3D hardware model (.glb, .gltf, .stl, .obj) to PNG preview renderer
using Python 3 stdlib + Three.js + Headless Chrome/Chromium.

Supports offline `--three-js <three.min.js>` or `THREE_JS_PATH` env var, or
falls back to jsDelivr CDN when online. Rejects raw CAD (.step/.iges/.sldprt)
with clear instructions to export PNG or GLB first.

Usage:
    python3 render_3d_preview.py <model.glb|stl|obj> <out.png> [--three-js <path>] [--width 1280] [--height 800]
"""

import argparse
import base64
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SUPPORTED_3D_EXTS = {".glb", ".gltf", ".stl", ".obj"}
RAW_CAD_EXTS = {".step", ".stp", ".iges", ".igs", ".sldprt", ".sldasm", ".f3d"}


def find_chrome() -> str:
    for candidate in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        path = shutil.which(candidate)
        if path:
            return path
    raise RuntimeError("Google Chrome or Chromium not found in PATH.")


def build_viewer_html(model_path: Path, three_js_content: str | None = None) -> str:
    ext = model_path.suffix.lower()
    if ext in RAW_CAD_EXTS:
        raise ValueError(
            f"Raw CAD file '{model_path.name}' ({ext}) cannot be rendered by headless Chrome. "
            "Export a PNG render or GLB/STL mesh first."
        )
    if ext not in SUPPORTED_3D_EXTS:
        raise ValueError(f"Unsupported 3D format '{ext}'. Supported: {', '.join(sorted(SUPPORTED_3D_EXTS))}")

    b64 = base64.b64encode(model_path.read_bytes()).decode("ascii")
    data_uri = f"data:application/octet-stream;base64,{b64}"

    if three_js_content:
        safe_three = re.sub(r"</script", r"<\\/script", three_js_content, flags=re.IGNORECASE)
        three_loader = f"<script>\n{safe_three}\n</script>"
    else:
        three_loader = (
            '<script src="https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js"></script>\n'
            '<script src="https://cdn.jsdelivr.net/npm/three@0.160.0/examples/js/loaders/GLTFLoader.js"></script>\n'
            '<script src="https://cdn.jsdelivr.net/npm/three@0.160.0/examples/js/loaders/STLLoader.js"></script>\n'
            '<script src="https://cdn.jsdelivr.net/npm/three@0.160.0/examples/js/loaders/OBJLoader.js"></script>'
        )

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<style>
  html, body {{ margin: 0; width: 100%; height: 100%; overflow: hidden; background: #f8fafc; }}
</style>
{three_loader}
</head>
<body>
<script>
(function() {{
  if (!window.THREE) return;
  const renderer = new THREE.WebGLRenderer({{ antialias: true, preserveDrawingBuffer: true }});
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setClearColor(0xf8fafc, 1);
  document.body.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.01, 1000);
  scene.add(new THREE.AmbientLight(0xffffff, 0.9));
  const dir = new THREE.DirectionalLight(0xffffff, 1.1);
  dir.position.set(5, 8, 6);
  scene.add(dir);

  function frameObject(obj) {{
    const box = new THREE.Box3().setFromObject(obj);
    const size = box.getSize(new THREE.Vector3()).length() || 1;
    const center = box.getCenter(new THREE.Vector3());
    obj.position.sub(center);
    camera.position.set(size * 0.85, size * 0.65, size * 1.1);
    camera.lookAt(0, 0, 0);
    scene.add(obj);
    renderer.render(scene, camera);
  }}

  const ext = "{ext}";
  const uri = "{data_uri}";
  if (ext === ".stl" && THREE.STLLoader) {{
    new THREE.STLLoader().load(uri, (geom) => {{
      const mat = new THREE.MeshStandardMaterial({{ color: 0x334155, metalness: 0.35, roughness: 0.5 }});
      frameObject(new THREE.Mesh(geom, mat));
    }});
  }} else if (ext === ".obj" && THREE.OBJLoader) {{
    new THREE.OBJLoader().load(uri, (obj) => frameObject(obj));
  }} else if ((ext === ".glb" || ext === ".gltf") && THREE.GLTFLoader) {{
    new THREE.GLTFLoader().load(uri, (gltf) => frameObject(gltf.scene));
  }}
}})();
</script>
</body>
</html>
"""


def render_preview(model_path: Path, out_png: Path, three_js_path: Path | None = None, width: int = 1280, height: int = 800) -> Path:
    chrome = find_chrome()
    three_js_content = three_js_path.read_text(encoding="utf-8") if three_js_path else None
    html_str = build_viewer_html(model_path, three_js_content=three_js_content)

    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(html_str)
        tmp_path = Path(tmp.name)

    try:
        out_png.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            chrome,
            "--headless",
            "--disable-gpu",
            "--no-sandbox",
            f"--window-size={width},{height}",
            "--virtual-time-budget=8000",
            f"--screenshot={out_png.resolve()}",
            tmp_path.resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode != 0:
            raise RuntimeError(f"Chrome 3D screenshot failed: {res.stderr.strip()}")
        if not out_png.exists() or out_png.stat().st_size == 0:
            raise RuntimeError(f"Output PNG was not created: {out_png}")
    finally:
        tmp_path.unlink(missing_ok=True)
    return out_png


def main():
    parser = argparse.ArgumentParser(description="Render 3D model (.glb/.gltf/.stl/.obj) to PNG via headless Chrome.")
    parser.add_argument("model", help="Input 3D model file")
    parser.add_argument("output_png", help="Output PNG path")
    parser.add_argument("--three-js", help="Optional local three.min.js path (or THREE_JS_PATH env)")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--height", type=int, default=800)
    args = parser.parse_args()

    model_path = Path(args.model).resolve()
    if not model_path.exists():
        print(f"Error: model file not found: {model_path}", file=sys.stderr)
        sys.exit(1)

    tjs = args.three_js or os.environ.get("THREE_JS_PATH")
    try:
        out = render_preview(model_path, Path(args.output_png).resolve(), Path(tjs).resolve() if tjs else None, args.width, args.height)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    print(f"Rendered 3D preview: {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
