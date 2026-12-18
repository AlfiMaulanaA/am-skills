# `iot-product-kicad` (`/am-skills:iot-product-kicad`)

Official **PT Graha Sumber Prima Elektronik (GSPE)** KiCad PCB design, etiket/title-block standardization, image-extracted white PCB watermark, MCP/CLI collaboration, and fabrication + 3D (`GLB`/`STEP`/`STL`) export skill (`GSPE-<PRODUCT>-PCB-001`).

---

## Features

- **Mandatory Kickoff Gate**: Always stops and confirms **Project Name / Target Path** and **Reference / Starting Point** (existing KiCad project, reference schematic/datasheet/BOM, or greenfield spec) before creating or editing any files.
- **Official PT GSPE Etiket Automation (`scripts/apply_gspe_titleblock.py`)**: Deterministically writes and verifies `(title_block ...)` in both `.kicad_sch` and `.kicad_pcb` using a parenthesis-depth S-expression parser (`PT Graha Sumber Prima Elektronik`, `Doc No`, `Product`, `Designed By`, `Checked By`, `Approved By`, `Rev`, `Date`).
- **Image-Extracted White GSPE PCB Watermark (`scripts/extract_logo_polygons.py` + `scripts/add_gspe_watermark.py`)**: Extracts the real GSPE logo geometry from `assets/gspe-logo.jpg` into 7 hole-free filled KiCad `(gr_poly ...)` silkscreen polygons, paired with the project name above (e.g. `LED BLINK`) and `PT GRAHA SUMBER PRIMA ELEKTRONIK` below—auto-centered between mounting holes on `F.SilkS` or mirrored on `B.SilkS`, with optional `--logo-image` custom raster tracing.
- **Customizable Company Standards**: Centralized [references/gspe-standards.json](./references/gspe-standards.json) and [references/gspe-standards.md](./references/gspe-standards.md) with dedicated slots for custom `.kicad_wks` drawing sheets, stackups, trace/clearance rules, and approval metadata.
- **MCP + `kicad-cli` Collaboration**: Coordinates `kicad-mixelpixx` (authoring/routing/copper pours/IPC sync), `kicad` (`kicad-mcp-pro` review/DFM), `kicad-cli` (headless validation & exports), `InteractiveHtmlBom`, `kikit` (panelization), `kibot` (CI/CD), and `ngspice` (SPICE simulation).
- **One-Command Export Bundle (`scripts/export_kicad_bundle.sh`)**: Generates ERC & DRC JSON reports, Gerbers (`F/B Cu, Mask, Paste, SilkS, Edge.Cuts`), Excellon Drill + Map + ZIP, grouped BOM CSV, Pick-and-Place POS CSV, Interactive HTML BOM (`ibom.html`), Schematic & PCB PDFs, PCB SVG, origin-centered 3D models (`GLB`, `STEP`, `STL` with soldermask/silkscreen/tracks/pads/zones), and raytraced 3D ISO/Top/Bottom PNG renders.

---

## Workflow

1. **Kickoff & Env Check**: STOP & ask for **Project Name/Path**, **Reference source**, **Product code**, **Board Title**, **Doc No / Rev**, **Designer/Reviewer**, and custom rules; verify `kicad-cli` & MCP connectivity.
2. **Schematic, Etiket & ERC**: Verify symbol pins (`batch_list_symbol_pins`), wire circuit (`batch_add_and_connect` + `autoplace_schematic_fields`), apply GSPE etiket (`apply_gspe_titleblock.py`), and pass `run_erc` (**0 errors**).
3. **PCB Layout, Routing & Watermark**: Run `sync_schematic_to_board`, draw `Edge.Cuts`, place components & mounting holes, route traces & GND pour, place white GSPE watermark (`add_gspe_watermark.py`), run `refill_zones` + `save_board`, and re-verify etiket.
4. **DRC & Audit Gate**: Pass `run_drc` (`refillZones: true`, `schematicParity: true`), `apply_gspe_titleblock.py --verify`, and `add_gspe_watermark.py --verify`.
5. **Bundle Export**: Run `export_kicad_bundle.sh <project_dir> --zip` to produce the full manufacturing, docs, and 3D package.

---

## Usage Examples

```text
/am-skills:iot-product-kicad buatkan project PCB baru sesuai standar PT GSPE
```

```text
/am-skills:iot-product-kicad terapkan etiket PT GSPE dan watermark LED BLINK pada ~/kicad-projects/led-board lalu export Gerber, BOM, PDF, GLB, STEP, dan STL
```

```text
/am-skills:iot-product-kicad audit ERC/DRC dan export ulang file 3D GLB/STEP/STL untuk ~/kicad-projects/GSPE-SMARTRACK-PCB-001
```

---

## Output Structure

```text
outputs/
├── reports/
│   ├── erc.json
│   └── drc.json
├── gerbers/
│   ├── <name>-F_Cu.gtl ... / <name>.drl / <name>-drl_map.pdf
├── <name>-gerbers.zip
├── bom/
│   ├── <name>-bom.csv
│   ├── <name>-pos.csv
│   └── ibom.html
├── docs/
│   ├── <name>-schematic.pdf
│   ├── <name>-pcb.pdf
│   └── <name>-pcb.svg
└── 3d/
    ├── <name>.glb
    ├── <name>.step
    ├── <name>.stl
    ├── <name>-3d-iso.png
    ├── <name>-3d-top.png
    └── <name>-3d-bottom.png
```

---

## Prerequisites

- **KiCad 9/10** (`kicad-cli`, Python `pcbnew`)
- **Python 3** (stdlib for `apply_gspe_titleblock.py`; `opencv-python` + `shapely` for `extract_logo_polygons.py` / `--logo-image`)
- **Optional MCP & CLI Tools**: `kicad-mixelpixx`, `kicad` (`kicad-mcp-pro`), `generate_interactive_bom` (`InteractiveHtmlBom`), `kikit`, `kibot`, `ngspice`

---

## Standalone Scripts

```bash
# 1. Apply & verify official PT GSPE title block (etiket)
python3 skills/iot-product-kicad/scripts/apply_gspe_titleblock.py \
  /path/to/kicad-project \
  --product "SMARTRACK" \
  --title "SmartRack Controller Rev A" \
  --doc-no "GSPE-SMARTRACK-PCB-001" \
  --rev "Rev. 00"
python3 skills/iot-product-kicad/scripts/apply_gspe_titleblock.py --verify /path/to/kicad-project

# 2. (Optional) Re-extract vector polygons & SVG from a custom raster logo image
python3 skills/iot-product-kicad/scripts/extract_logo_polygons.py \
  --image path/to/logo.png --out-json out.json --out-svg out.svg

# 3. Add & verify compact white GSPE PCB watermark (extracted GS/PE logo + project + PT GSPE)
python3 skills/iot-product-kicad/scripts/add_gspe_watermark.py \
  /path/to/kicad-project --project "LED BLINK" --layer F.SilkS --position bottom
python3 skills/iot-product-kicad/scripts/add_gspe_watermark.py --verify /path/to/kicad-project

# 4. Export full manufacturing, documentation, and origin-centered 3D bundle
bash skills/iot-product-kicad/scripts/export_kicad_bundle.sh /path/to/kicad-project --zip
```

---

## Skill Files

- [SKILL.md](./SKILL.md) — 5-phase workflow, Mandatory Kickoff Gate, and KiCad red-flag rules.
- [references/gspe-standards.json](./references/gspe-standards.json) — Machine-readable GSPE etiket, watermark, rule, and export presets.
- [references/gspe-standards.md](./references/gspe-standards.md) — Human-readable GSPE PCB standards & customizable slots.
- [references/kicad-mcp-cli-collab.md](./references/kicad-mcp-cli-collab.md) — MCP/CLI division of labor and KiCad 10 pitfalls.
- [scripts/apply_gspe_titleblock.py](./scripts/apply_gspe_titleblock.py) — S-expression-safe GSPE title block writer/verifier.
- [scripts/extract_logo_polygons.py](./scripts/extract_logo_polygons.py) — OpenCV + Shapely logo image to hole-free polygon & SVG extractor.
- [scripts/add_gspe_watermark.py](./scripts/add_gspe_watermark.py) — Idempotent GSPE silkscreen watermark placer/verifier.
- [scripts/export_kicad_bundle.sh](./scripts/export_kicad_bundle.sh) — Full `kicad-cli` + `InteractiveHtmlBom` export pipeline.
- [assets/gspe-logo.jpg](./assets/gspe-logo.jpg), [assets/gspe-logo-polygons.json](./assets/gspe-logo-polygons.json), [assets/gspe-logo-white.svg](./assets/gspe-logo-white.svg) — Official GSPE logo source and extracted vector assets.
