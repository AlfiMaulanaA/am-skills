#!/usr/bin/env bash
set -euo pipefail

# GSPE KiCad Export Bundle Runner (kicad-cli + InteractiveHtmlBom)
# Exports ERC/DRC reports, Gerbers, Excellon Drill, BOM, CPL/POS, iBOM,
# Schematic/PCB PDF & SVG, 3D models (GLB/STEP/STL), and raytraced 3D renders.

usage() {
  cat <<'EOF'
Usage:
  bash export_kicad_bundle.sh <project_dir_or_pcb> [options]

Options:
  --pcb <path>             Explicit .kicad_pcb path
  --sch <path>             Explicit .kicad_sch path
  --out <dir>              Output root directory (default: <project_dir>/outputs)
  --formats <csv>          Comma-separated subset or 'all' (default: all)
                           Supported: erc,drc,gerber,drill,bom,pos,ibom,pdf,svg,glb,step,stl,render
  --drawing-sheet <wks>    Optional custom .kicad_wks drawing sheet for PDF exports
  --zip                    Package outputs/gerbers/* into <out>/<name>-gerbers.zip
  --skip-render            Skip 3D PNG raytracing renders (faster exports)
  -h, --help               Show this help message
EOF
}

if [[ $# -lt 1 ]]; then
  usage
  exit 1
fi

TARGET=""
PCB_PATH=""
SCH_PATH=""
OUT_DIR=""
FORMATS="all"
DRAWING_SHEET=""
CREATE_ZIP=false
SKIP_RENDER=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --pcb)
      PCB_PATH="${2:?--pcb requires a path}"
      shift 2
      ;;
    --sch)
      SCH_PATH="${2:?--sch requires a path}"
      shift 2
      ;;
    --out)
      OUT_DIR="${2:?--out requires a path}"
      shift 2
      ;;
    --formats)
      FORMATS="${2:?--formats requires a list}"
      shift 2
      ;;
    --drawing-sheet)
      DRAWING_SHEET="${2:?--drawing-sheet requires a path}"
      shift 2
      ;;
    --zip)
      CREATE_ZIP=true
      shift
      ;;
    --skip-render)
      SKIP_RENDER=true
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    -*)
      echo "Unknown option: $1" >&2
      usage
      exit 1
      ;;
    *)
      if [[ -z "$TARGET" ]]; then
        TARGET="$1"
      else
        echo "Unexpected positional argument: $1" >&2
        exit 1
      fi
      shift
      ;;
  esac
done

if ! command -v kicad-cli >/dev/null 2>&1; then
  echo "Error: kicad-cli not found in PATH. Install KiCad 9/10 first." >&2
  exit 1
fi

if [[ -n "$TARGET" ]]; then
  TARGET_ABS="$(realpath "$TARGET")"
  if [[ -d "$TARGET_ABS" ]]; then
    PROJECT_DIR="$TARGET_ABS"
    if [[ -z "$PCB_PATH" ]]; then
      PCB_PATH="$(find "$PROJECT_DIR" -maxdepth 1 -name '*.kicad_pcb' | head -n 1 || true)"
    fi
    if [[ -z "$SCH_PATH" ]]; then
      SCH_PATH="$(find "$PROJECT_DIR" -maxdepth 1 -name '*.kicad_sch' | head -n 1 || true)"
    fi
  elif [[ -f "$TARGET_ABS" ]]; then
    PROJECT_DIR="$(dirname "$TARGET_ABS")"
    case "$TARGET_ABS" in
      *.kicad_pcb) [[ -z "$PCB_PATH" ]] && PCB_PATH="$TARGET_ABS" ;;
      *.kicad_sch) [[ -z "$SCH_PATH" ]] && SCH_PATH="$TARGET_ABS" ;;
      *.kicad_pro)
        base="${TARGET_ABS%.kicad_pro}"
        [[ -z "$PCB_PATH" && -f "${base}.kicad_pcb" ]] && PCB_PATH="${base}.kicad_pcb"
        [[ -z "$SCH_PATH" && -f "${base}.kicad_sch" ]] && SCH_PATH="${base}.kicad_sch"
        ;;
      *)
        echo "Error: unsupported target file: $TARGET_ABS" >&2
        exit 1
        ;;
    esac
    [[ -z "$PCB_PATH" ]] && PCB_PATH="$(find "$PROJECT_DIR" -maxdepth 1 -name '*.kicad_pcb' | head -n 1 || true)"
    [[ -z "$SCH_PATH" ]] && SCH_PATH="$(find "$PROJECT_DIR" -maxdepth 1 -name '*.kicad_sch' | head -n 1 || true)"
  else
    echo "Error: target not found: $TARGET" >&2
    exit 1
  fi
fi

if [[ -z "$PCB_PATH" && -z "$SCH_PATH" ]]; then
  echo "Error: neither .kicad_pcb nor .kicad_sch found." >&2
  exit 1
fi

if [[ -n "$PCB_PATH" ]]; then
  PCB_PATH="$(realpath "$PCB_PATH")"
  BASE_NAME="$(basename "$PCB_PATH" .kicad_pcb)"
  PROJECT_DIR="${PROJECT_DIR:-$(dirname "$PCB_PATH")}"
else
  SCH_PATH="$(realpath "$SCH_PATH")"
  BASE_NAME="$(basename "$SCH_PATH" .kicad_sch)"
  PROJECT_DIR="${PROJECT_DIR:-$(dirname "$SCH_PATH")}"
fi
[[ -n "$SCH_PATH" ]] && SCH_PATH="$(realpath "$SCH_PATH")"

OUT_DIR="${OUT_DIR:-$PROJECT_DIR/outputs}"
mkdir -p "$OUT_DIR"
OUT_DIR="$(realpath "$OUT_DIR")"

has_fmt() {
  local want="$1"
  if [[ "$FORMATS" == "all" ]]; then
    return 0
  fi
  [[ ",$FORMATS," == *",$want,"* ]]
}

SHEET_ARGS=()
if [[ -n "$DRAWING_SHEET" ]]; then
  DRAWING_SHEET="$(realpath "$DRAWING_SHEET")"
  SHEET_ARGS=(--drawing-sheet "$DRAWING_SHEET")
fi

# Center 3D exports (GLB/STEP/STL) at (0,0,0) using Edge.Cuts bounding-box center
ORIGIN_ARGS=()
if [[ -n "$PCB_PATH" ]]; then
  BOARD_CENTER="$(python3 - "$PCB_PATH" <<'PY'
import re, sys

text = open(sys.argv[1], encoding="utf-8").read()
depth = 0
in_str = False
esc = False
start = -1
xs, ys = [], []

for i, ch in enumerate(text):
    if in_str:
        if esc:
            esc = False
        elif ch == "\\":
            esc = True
        elif ch == '"':
            in_str = False
        continue
    if ch == '"':
        in_str = True
    elif ch == "(":
        if depth == 1:
            start = i
        depth += 1
    elif ch == ")":
        depth -= 1
        if depth == 1 and start != -1:
            node = text[start : i + 1]
            if node.startswith("(gr_") and '(layer "Edge.Cuts")' in node:
                for m in re.finditer(r'\((?:start|end|mid|center|xy)\s+([-+]?\d*\.?\d+)\s+([-+]?\d*\.?\d+)\)', node):
                    xs.append(float(m.group(1)))
                    ys.append(float(m.group(2)))
            start = -1

if xs and ys:
    cx = (min(xs) + max(xs)) / 2.0
    cy = (min(ys) + max(ys)) / 2.0
    print(f"{cx:.4f}x{cy:.4f}mm")
PY
  )"
  if [[ -n "$BOARD_CENTER" ]]; then
    ORIGIN_ARGS=(--user-origin "$BOARD_CENTER")
  fi
fi

echo "=== GSPE KiCad Export Bundle ==="
echo "KiCad CLI : $(kicad-cli --version)"
echo "Project   : $PROJECT_DIR"
[[ -n "$SCH_PATH" ]] && echo "Schematic : $SCH_PATH"
[[ -n "$PCB_PATH" ]] && echo "PCB       : $PCB_PATH"
echo "Output    : $OUT_DIR"
echo "Formats   : $FORMATS"
echo ""

# 1. ERC
if has_fmt "erc" && [[ -n "$SCH_PATH" ]]; then
  mkdir -p "$OUT_DIR/reports"
  echo "[1/13] Running ERC -> reports/erc.json"
  kicad-cli sch erc --format json --severity-all -o "$OUT_DIR/reports/erc.json" "$SCH_PATH"
  python3 - "$OUT_DIR/reports/erc.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
violations = [v for s in d.get("sheets", []) for v in s.get("violations", [])]
errs = sum(1 for v in violations if v.get("severity") == "error")
warns = sum(1 for v in violations if v.get("severity") == "warning")
print(f"       ERC summary: {errs} error(s), {warns} warning(s)")
PY
fi

# 2. DRC
if has_fmt "drc" && [[ -n "$PCB_PATH" ]]; then
  mkdir -p "$OUT_DIR/reports"
  echo "[2/13] Running DRC -> reports/drc.json"
  kicad-cli pcb drc --format json --severity-all --refill-zones --schematic-parity -o "$OUT_DIR/reports/drc.json" "$PCB_PATH"
  python3 - "$OUT_DIR/reports/drc.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
v = d.get("violations", [])
u = d.get("unconnected_items", [])
p = d.get("schematic_parity", [])
errs = sum(1 for item in (v + u + p) if item.get("severity") == "error")
warns = sum(1 for item in (v + u + p) if item.get("severity") == "warning")
print(f"       DRC summary: {errs} error(s), {warns} warning(s), {len(u)} unconnected item(s)")
PY
fi

# 3. Gerbers
if has_fmt "gerber" && [[ -n "$PCB_PATH" ]]; then
  mkdir -p "$OUT_DIR/gerbers"
  echo "[3/13] Exporting Gerbers -> gerbers/"
  kicad-cli pcb export gerbers \
    -l "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts" \
    --subtract-soldermask \
    -o "$OUT_DIR/gerbers" \
    "$PCB_PATH" >/dev/null
fi

# 4. Drill
if has_fmt "drill" && [[ -n "$PCB_PATH" ]]; then
  mkdir -p "$OUT_DIR/gerbers"
  echo "[4/13] Exporting Excellon Drill + Map -> gerbers/"
  kicad-cli pcb export drill \
    --format excellon \
    --excellon-units mm \
    --generate-map \
    --map-format pdf \
    -o "$OUT_DIR/gerbers/" \
    "$PCB_PATH" >/dev/null
fi

# Optional Gerber+Drill ZIP
if [[ "$CREATE_ZIP" == true && -d "$OUT_DIR/gerbers" ]]; then
  ZIP_PATH="$OUT_DIR/${BASE_NAME}-gerbers.zip"
  echo "[ZIP]  Packaging Gerber & Drill bundle -> $(basename "$ZIP_PATH")"
  python3 - "$OUT_DIR/gerbers" "$ZIP_PATH" <<'PY'
import pathlib, sys, zipfile
src = pathlib.Path(sys.argv[1])
dst = pathlib.Path(sys.argv[2])
with zipfile.ZipFile(dst, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for item in sorted(src.iterdir()):
        if item.is_file():
            zf.write(item, arcname=item.name)
PY
fi

# 5. BOM CSV
if has_fmt "bom" && [[ -n "$SCH_PATH" ]]; then
  mkdir -p "$OUT_DIR/bom"
  echo "[5/13] Exporting BOM CSV -> bom/${BASE_NAME}-bom.csv"
  kicad-cli sch export bom \
    --fields "Reference,Value,Footprint,QUANTITY,DNP" \
    --labels "Refs,Value,Footprint,Qty,DNP" \
    --group-by "Value,Footprint" \
    -o "$OUT_DIR/bom/${BASE_NAME}-bom.csv" \
    "$SCH_PATH" >/dev/null
fi

# 6. Pick & Place POS CSV
if has_fmt "pos" && [[ -n "$PCB_PATH" ]]; then
  mkdir -p "$OUT_DIR/bom"
  echo "[6/13] Exporting Pick-and-Place POS -> bom/${BASE_NAME}-pos.csv"
  kicad-cli pcb export pos \
    --format csv \
    --units mm \
    --side both \
    -o "$OUT_DIR/bom/${BASE_NAME}-pos.csv" \
    "$PCB_PATH" >/dev/null
fi

# 7. Interactive HTML BOM
if has_fmt "ibom" && [[ -n "$PCB_PATH" ]]; then
  if command -v generate_interactive_bom >/dev/null 2>&1; then
    mkdir -p "$OUT_DIR/bom"
    echo "[7/13] Exporting Interactive HTML BOM -> bom/ibom.html"
    generate_interactive_bom --no-browser --dest-dir "$OUT_DIR/bom" "$PCB_PATH" >/dev/null 2>&1
  else
    echo "[7/13] Skipping Interactive HTML BOM (generate_interactive_bom not installed)"
  fi
fi

# 8. Schematic & PCB PDFs
if has_fmt "pdf"; then
  mkdir -p "$OUT_DIR/docs"
  if [[ -n "$SCH_PATH" ]]; then
    echo "[8/13] Exporting Schematic PDF -> docs/${BASE_NAME}-schematic.pdf"
    kicad-cli sch export pdf "${SHEET_ARGS[@]}" -o "$OUT_DIR/docs/${BASE_NAME}-schematic.pdf" "$SCH_PATH" >/dev/null
  fi
  if [[ -n "$PCB_PATH" ]]; then
    echo "[9/13] Exporting PCB PDF -> docs/${BASE_NAME}-pcb.pdf"
    kicad-cli pcb export pdf \
      -l "F.Cu,B.Cu,F.SilkS,Edge.Cuts" \
      --ibt \
      --mode-single \
      "${SHEET_ARGS[@]}" \
      -o "$OUT_DIR/docs/${BASE_NAME}-pcb.pdf" \
      "$PCB_PATH" >/dev/null
  fi
fi

# 9. PCB SVG
if has_fmt "svg" && [[ -n "$PCB_PATH" ]]; then
  mkdir -p "$OUT_DIR/docs"
  echo "[10/13] Exporting PCB SVG -> docs/${BASE_NAME}-pcb.svg"
  kicad-cli pcb export svg \
    -l "F.Cu,B.Cu,F.SilkS,Edge.Cuts" \
    --mode-single \
    -o "$OUT_DIR/docs/${BASE_NAME}-pcb.svg" \
    "$PCB_PATH" >/dev/null
fi

# 10. 3D GLB
if has_fmt "glb" && [[ -n "$PCB_PATH" ]]; then
  mkdir -p "$OUT_DIR/3d"
  echo "[11/13] Exporting 3D GLB -> 3d/${BASE_NAME}.glb"
  kicad-cli pcb export glb \
    --force \
    --subst-models \
    --include-tracks \
    --include-pads \
    --include-zones \
    --include-silkscreen \
    --include-soldermask \
    "${ORIGIN_ARGS[@]}" \
    -o "$OUT_DIR/3d/${BASE_NAME}.glb" \
    "$PCB_PATH" >/dev/null
fi

# 11. 3D STEP
if has_fmt "step" && [[ -n "$PCB_PATH" ]]; then
  mkdir -p "$OUT_DIR/3d"
  echo "[12/13] Exporting 3D STEP -> 3d/${BASE_NAME}.step"
  kicad-cli pcb export step \
    --force \
    --subst-models \
    --include-tracks \
    --include-pads \
    --include-zones \
    --include-silkscreen \
    --include-soldermask \
    "${ORIGIN_ARGS[@]}" \
    -o "$OUT_DIR/3d/${BASE_NAME}.step" \
    "$PCB_PATH" >/dev/null
fi

# 12. 3D STL
if has_fmt "stl" && [[ -n "$PCB_PATH" ]]; then
  mkdir -p "$OUT_DIR/3d"
  echo "[13/13] Exporting 3D STL -> 3d/${BASE_NAME}.stl"
  kicad-cli pcb export stl \
    --force \
    --subst-models \
    "${ORIGIN_ARGS[@]}" \
    -o "$OUT_DIR/3d/${BASE_NAME}.stl" \
    "$PCB_PATH" >/dev/null
fi

# 13. Raytraced 3D Renders
if has_fmt "render" && [[ "$SKIP_RENDER" == false ]] && [[ -n "$PCB_PATH" ]]; then
  mkdir -p "$OUT_DIR/3d"
  echo "[RENDER] Rendering 3D ISO/Top/Bottom PNGs -> 3d/"
  kicad-cli pcb render --quality high --perspective --floor --rotate '-45,0,35' --zoom 1.1 -w 1600 -h 900 -o "$OUT_DIR/3d/${BASE_NAME}-3d-iso.png" "$PCB_PATH" >/dev/null
  kicad-cli pcb render --quality high --side top --zoom 1.1 -w 1600 -h 900 -o "$OUT_DIR/3d/${BASE_NAME}-3d-top.png" "$PCB_PATH" >/dev/null
  kicad-cli pcb render --quality high --side bottom --zoom 1.1 -w 1600 -h 900 -o "$OUT_DIR/3d/${BASE_NAME}-3d-bottom.png" "$PCB_PATH" >/dev/null
fi

echo ""
echo "=== Export Complete ==="
find "$OUT_DIR" -maxdepth 2 -type f | sort
