# GSPE KiCad Hardware & PCB Standards (`GSPE-<PRODUCT>-PCB-001`)

Official design, title block (etiket), silkscreen, and export conventions for **PT Graha Sumber Prima Elektronik (GSPE)** hardware/PCB projects authored with KiCad.

> **Customizable Standard:** Machine-readable defaults live in [`references/gspe-standards.json`](./gspe-standards.json). When official company-specific GSPE PCB guidelines (stackup, custom `.kicad_wks` sheet, trace/impedance tables, fab rules, or approval fields) are finalized, update `gspe-standards.json` and the `[Customizable Standard Slot]` sections below without rewriting any scripts.

---

## 1. Document Numbering Convention

Harmonized with the GSPE IoT documentation suite (`UM-001`, `ID-001`, `PC-001`):

- **Schematic & PCB Document ID:** `GSPE-<PRODUCT>-PCB-001`
  - Example: `GSPE-SMARTRACK-PCB-001`, `GSPE-POWERMETER-PCB-001`
  - Optional board variant suffix: `GSPE-<PRODUCT>-PCB-001-REV01` or `-MAIN` / `-IO`
- **Revision format:** `Rev. 00` (initial release), `Rev. 01`, `Rev. 02`, ...

---

## 2. Official Etiket (Title Block) Standard

Both `.kicad_sch` and `.kicad_pcb` MUST carry a synchronized `(title_block ...)` matching `gspe-standards.json`:

| KiCad Field | Value / Template | Example |
|---|---|---|
| `title` | Board / module title | `5V Pushbutton LED Indicator Board` |
| `date` | ISO date `YYYY-MM-DD` | `2026-12-18` |
| `rev` | Revision string | `Rev. 00` |
| `company` | `PT Graha Sumber Prima Elektronik` | `PT Graha Sumber Prima Elektronik` |
| `comment 1` | `Doc No: {doc_no}` | `Doc No: GSPE-LEDTESTER-PCB-001` |
| `comment 2` | `Product: {product} \| Designed By: {designer}` | `Product: LED-TESTER \| Designed By: Hardware & IoT Engineering Team — PT GSPE` |
| `comment 3` | `Checked By: {checker} \| Approved By: {approver}` | `Checked By: Lead Hardware Engineer \| Approved By: Engineering Manager — PT GSPE` |
| `comment 4` | `CONFIDENTIAL — PT Graha Sumber Prima Elektronik (GSPE)` | `CONFIDENTIAL — PT Graha Sumber Prima Elektronik (GSPE)` |

Use `scripts/apply_gspe_titleblock.py` to write and `--verify` this block deterministically across both `.kicad_sch` and `.kicad_pcb`.

### [Customizable Standard Slot] Custom Drawing Sheet (`.kicad_wks`)
- Current default: KiCad built-in sheet (`drawing_sheet: ""`).
- When an official PT GSPE `.kicad_wks` template (with company logo, approval table, and border) is added under `assets/`, set `drawing_sheet` in `gspe-standards.json` or pass `--drawing-sheet <path.kicad_wks>` to `export_kicad_bundle.sh`.

---

## 3. PCB Silkscreen & Watermark Standard

- **Compact White GSPE Watermark (`F.SilkS` or `B.SilkS`, via `scripts/add_gspe_watermark.py`):**
  Every GSPE PCB carries a compact white silkscreen watermark (~`25.6 mm × 3.6 mm`) consisting of the framed `GS`/`PE` logo badge on the left, the **Project Name** above (e.g. `LED BLINK`), and **`PT GRAHA SUMBER PRIMA ELEKTRONIK`** below:

  ```text
  ┌────┐  LED BLINK
  │ GS │  PT GRAHA SUMBER PRIMA ELEKTRONIK
  │ PE │
  └────┘
  ```

  - **Image-extracted Logo Polygons (`~2.29 mm × 3.8 mm`):** Traced directly from [`assets/gspe-logo.jpg`](../assets/gspe-logo.jpg) by [`scripts/extract_logo_polygons.py`](../scripts/extract_logo_polygons.py) into hole-free filled `(gr_poly ...)` polygons ([`assets/gspe-logo-polygons.json`](../assets/gspe-logo-polygons.json)) + vector SVG ([`assets/gspe-logo-white.svg`](../assets/gspe-logo-white.svg)), preserving exact GSPE letterform and frame proportions.
  - **Custom Logo Image Support:** Pass `--logo-image <path>` (plus optional `--logo-invert` / `--logo-threshold`) to `add_gspe_watermark.py` to trace another image on the fly.
  - **Project title (top line):** `size 0.95 mm`, `thickness 0.17 mm` (left-aligned `0.9 mm` right of logo).
  - **Company name (bottom line):** `PT GRAHA SUMBER PRIMA ELEKTRONIK` (`size 0.8 mm`, `thickness 0.14 mm`, meeting KiCad's `0.8 mm` min DRC height).
  - **Back silkscreen (`B.SilkS`):** Mirrors logo polygons and applies `(justify left mirror)` so it reads cleanly when viewing the back of the board with 0 DRC warnings.
- **Optional Revision Stamp (`F.SilkS` or `B.SilkS`):**
  `GSPE-<PRODUCT>-PCB-001 Rev. 00`
- **Polarity & Pin-1 Indicators:** Always preserve clear Pin-1 / cathode / `+` `-` markings on connectors, LEDs, diodes, and ICs.
- **No Silkscreen Over Pads:** Keep reference designators (`R1`, `D1`, `J1`, etc.) and the GSPE watermark off exposed copper/solder mask openings (hide or move mounting-hole refdes so `silk_over_copper` stays zero).

### [Customizable Standard Slot] Fab & Design Rules (Placeholder Defaults)
Update `design_rules` in `gspe-standards.json` once GSPE fab house rules are standardized:
- **Board thickness:** `1.6 mm` (2-layer / 4-layer FR-4)
- **Min signal trace width:** `0.15 mm` (recommended `0.25–0.4 mm` when space permits)
- **Power trace width (`+5V`, `+3V3`, `GND`, `VIN`):** `>= 0.5 mm`
- **Min clearance:** `0.15 mm` (`0.3 mm` for copper pours to edge/pads)
- **Default via:** `0.6 mm` diameter / `0.3 mm` drill
- **Fiducials / Tooling Holes / Panelization (KiKit):** *(add GSPE-specific fiducial & V-cut/mouse-bite specs here when provided)*

---

## 4. Standard Output Directory Layout

All exports generated by `scripts/export_kicad_bundle.sh` follow this structure under `<project_dir>/outputs/`:

```text
outputs/
├── reports/
│   ├── erc.json                 # kicad-cli sch erc JSON report
│   └── drc.json                 # kicad-cli pcb drc JSON report (refilled zones + parity)
├── gerbers/
│   ├── <name>-F_Cu.gtl ...      # Protel/X2 Gerbers (F/B Cu, Mask, Paste, SilkS, Edge.Cuts)
│   ├── <name>.drl               # Excellon drill file
│   └── <name>-drl_map.pdf       # Drill map PDF
├── <name>-gerbers.zip           # Optional ready-to-fab ZIP (--zip)
├── bom/
│   ├── <name>-bom.csv           # Grouped Bill of Materials
│   ├── <name>-pos.csv           # Pick-and-Place / CPL (mm, front+back)
│   └── ibom.html                # Interactive HTML BOM (for assembly/soldering)
├── docs/
│   ├── <name>-schematic.pdf     # Schematic PDF with GSPE title block
│   ├── <name>-pcb.pdf           # PCB layout PDF with border & title block
│   └── <name>-pcb.svg           # Vector PCB preview SVG
└── 3d/
    ├── <name>.glb               # Binary glTF 3D model (web / Three.js / Blender)
    ├── <name>.step              # Mechanical CAD STEP assembly (with tracks/pads/silk/mask)
    ├── <name>.stl               # 3D mesh STL
    ├── <name>-3d-iso.png        # High-quality raytraced isometric render
    ├── <name>-3d-top.png        # High-quality raytraced top render
    └── <name>-3d-bottom.png     # High-quality raytraced bottom render
```
