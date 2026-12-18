---
name: iot-product-kicad
description: >
  Use when asked to design, edit, audit, standardize, or export a KiCad
  schematic or PCB for PT Graha Sumber Prima Elektronik (GSPE) / NexaBrick IoT
  hardware—applying official GSPE title blocks/etiket, collaborating with KiCad
  MCP servers and kicad-cli, running ERC/DRC, and exporting GLB/STEP/STL 3D
  models, 3D renders, Gerbers, Drill, BOM, CPL/POS, Interactive HTML BOM, and
  PDFs.
license: MIT
metadata:
  version: "1.0"
  standard: GSPE-PCB-001
compatibility: Requires KiCad 9/10 (kicad-cli), python3, and optionally kicad-mixelpixx / kicad-mcp-pro MCP servers, InteractiveHtmlBom, kikit, kibot, and ngspice.
---

# `iot-product-kicad` — GSPE KiCad PCB Design, Etiket & Export Orchestrator (`PCB-001`)

End-to-end KiCad hardware design and fabrication pipeline for **PT Graha Sumber Prima Elektronik (GSPE)**. Combines interactive KiCad MCP authoring (`kicad-mixelpixx`), read-only review/DFM (`kicad` / `kicad-mcp-pro`), deterministic **GSPE Title Block (Etiket)** enforcement, compact white **GSPE PCB Silkscreen Watermark** (framed `GS`/`PE` logo + project name + `PT GRAHA SUMBER PRIMA ELEKTRONIK`), and full `kicad-cli` manufacturing + 3D (`GLB`/`STEP`/`STL`) exports.

**Core principle:** Keep schematics and PCBs synchronized (`sync_schematic_to_board`), enforce the official **PT Graha Sumber Prima Elektronik** etiket (`apply_gspe_titleblock.py`) and compact white PCB watermark (`add_gspe_watermark.py`), pass zero-error ERC/DRC with saved refilled zones, and export complete fabrication + 3D packages via `export_kicad_bundle.sh`.

**Mandatory Kickoff Gate (STOP Before Creating or Editing):**
- Before calling `create_project`, modifying any `.kicad_sch`/`.kicad_pcb`, or running exports, **ALWAYS stop and ask the user first** if their prompt does not explicitly specify:
  1. **Project Name & Target Path** (e.g., `GSPE-<PRODUCT>-PCB-001` or `~/kicad-projects/<project-name>`). Never invent a project name or reuse a previous project by assumption.
  2. **Reference / Starting Point** — whether to use an **existing KiCad project** (`.kicad_pro`/`.kicad_sch`/`.kicad_pcb` path), a **reference schematic/datasheet/BOM/spec**, or build **from scratch**.
- **Existing Board / Revision / Export-Only**: Once the target project path and reference are confirmed, inspect the existing `.kicad_sch` / `.kicad_pcb` first, apply or verify the GSPE etiket, preserve existing net/layout constraints unless edits are requested, and run verification + export.

---

## Standards & Customization Slots

All company defaults live in [`references/gspe-standards.json`](./references/gspe-standards.json) and [`references/gspe-standards.md`](./references/gspe-standards.md):
- **Company:** `PT Graha Sumber Prima Elektronik`
- **Document Numbering:** `GSPE-<PRODUCT>-PCB-001` (`Rev. 00`)
- **Etiket Fields:** `title`, `date`, `rev`, `company`, `comment 1` (`Doc No`), `comment 2` (`Product | Designed By`), `comment 3` (`Checked By | Approved By`), `comment 4` (`CONFIDENTIAL — PT Graha Sumber Prima Elektronik (GSPE)`)
- **Customizable Slots:** When the user provides new company-specific rules (custom `.kicad_wks` drawing sheet, stackup, trace widths, fab rules, silkscreen logo, or approval names), update `references/gspe-standards.json` and `references/gspe-standards.md` directly—no script rewrites required.

---

## 5-Phase Workflow

| Phase | Goal | Mandatory Actions | Primary Tools |
|---|---|---|---|
| **1. Kickoff & Env Check** | Confirm project, ref & tooling | **STOP & ask** for **project name/path**, **reference source**, **product code**, **board title**, **doc no / rev**, **designer/reviewer**, and **custom rules**; check `kicad-cli --version` and MCP backend (`check_kicad_ui` / `kicad_get_version`) | Chat, `read_file`, MCP |
| **2. Schematic, Etiket & ERC** | Capture circuit & pass ERC | Check pins via `batch_list_symbol_pins`; wire via `batch_add_and_connect` + `autoplace_schematic_fields`; apply GSPE etiket via `apply_gspe_titleblock.py`; pass `run_erc` (**0 errors**) | `kicad-mixelpixx`, `run_command` |
| **3. PCB Layout & Routing** | Sync, place, route & fill | Run `sync_schematic_to_board`; draw outline (`Edge.Cuts`), mounting holes, placement, route traces & GND pour; add compact white **GSPE PCB watermark** (`add_gspe_watermark.py`); run `refill_zones` + `save_board`; re-verify GSPE etiket | `kicad-mixelpixx`, `run_command` |
| **4. DRC & Audit Gate** | Zero-error design check | Run `run_drc` (`refillZones: true`, `schematicParity: true`), `apply_gspe_titleblock.py --verify`, and `add_gspe_watermark.py --verify`; optionally audit DFM via `kicad` (`kicad-mcp-pro`) | `kicad-mixelpixx`, `kicad`, `run_command` |
| **5. Bundle Export (`kicad-cli`)** | Generate fab, docs & 3D | Run `export_kicad_bundle.sh <project_dir> --zip` to produce Gerbers, Drill, BOM, POS, `ibom.html`, PDFs, SVG, **GLB/STEP/STL**, and 3D renders | `run_command` |

---

### Phase 1: Kickoff & Environment Verification
1. **REQUIRED Kickoff Questions — STOP & Ask First (skip ONLY items explicitly provided in the current prompt):**
   - **Project Name & Output Directory:** Exact project name and directory path (e.g. `~/kicad-projects/<project-name>` or `GSPE-<PRODUCT>-PCB-001`). Never invent a project name.
   - **Reference / Source Material:** Existing KiCad project path (`.kicad_pro`/`.kicad_sch`/`.kicad_pcb`), reference schematic/datasheet/BOM/repo folder, or greenfield requirements from scratch?
   - **Product & Etiket Metadata:** Product code (e.g. `SMARTRACK`, `POWERMETER`), Board Title, Document No (`GSPE-<PRODUCT>-PCB-001`), Revision (`Rev. 00`), Designer / Checker / Approver names?
   - **Board & Export Scope:** Target dimensions/layers, any special GSPE design rules or custom `.kicad_wks` drawing sheet, and required export formats (default: full bundle including `GLB`, `STEP`, `STL`, Gerbers, BOM, PDF)?
2. **Verify Environment & Tooling:**
   - Read [`references/kicad-mcp-cli-collab.md`](./references/kicad-mcp-cli-collab.md) for the exact MCP/CLI division of labor and KiCad 10 pitfalls.

### Phase 2–4: Apply & Verify Official PT GSPE Etiket
Run via `python3` (never by bare path) on both `.kicad_sch` and `.kicad_pcb`:

```bash
python3 ~/.gemini/config/plugins/am-skills/skills/iot-product-kicad/scripts/apply_gspe_titleblock.py \
  <project_dir> \
  --product "<PRODUCT>" \
  --title "<Board Title>" \
  --doc-no "GSPE-<PRODUCT>-PCB-001" \
  --rev "Rev. 00"
```

Verify compliance before exporting (exits non-zero if `company`, `title`, `date`, `rev`, or `Doc No:` is missing):

```bash
python3 ~/.gemini/config/plugins/am-skills/skills/iot-product-kicad/scripts/apply_gspe_titleblock.py \
  --verify <project_dir>
```

*(Note: After running `sync_schematic_to_board`, re-run `--verify` and re-apply if the sync modified PCB title block metadata. Always call `refill_zones` and `save_board` before Phase 5 so copper pours are saved to disk.)*

### Phase 3–4: Add & Verify Compact White GSPE PCB Watermark
Place the compact white silkscreen watermark (real GSPE logo polygons extracted from `assets/gspe-logo.jpg` + project name above + `PT GRAHA SUMBER PRIMA ELEKTRONIK` below) via `python3`:

```bash
python3 ~/.gemini/config/plugins/am-skills/skills/iot-product-kicad/scripts/add_gspe_watermark.py \
  <project_dir> \
  --project "<PROJECT NAME>" \
  --layer F.SilkS \
  --position bottom
```

Optional flags: `--layer B.SilkS` (auto-mirrored for back silkscreen), `--position top|bottom|center`, `--x <mm> --y <mm>`, `--scale <factor>`, `--logo-image <path>` (trace custom logo image on the fly), or `--remove`. Verify before exporting:

```bash
python3 ~/.gemini/config/plugins/am-skills/skills/iot-product-kicad/scripts/add_gspe_watermark.py \
  --verify <project_dir>
```

### Phase 5: Full Manufacturing, Documentation & 3D Export Bundle
Run via `bash` (never by bare path):

```bash
bash ~/.gemini/config/plugins/am-skills/skills/iot-product-kicad/scripts/export_kicad_bundle.sh \
  <project_dir> --zip
```

Optional flags:
- `--formats glb,step,stl,render` — Export only 3D models & raytraced PNG renders.
- `--formats gerber,drill,bom,pos,ibom` — Export only fabrication & assembly files.
- `--drawing-sheet <path/to/gspe.kicad_wks>` — Apply a custom GSPE drawing sheet border on PDF exports.
- `--skip-render` — Skip slower raytraced PNG renders while keeping `GLB`/`STEP`/`STL` exports.

---

## Rationalizations & Red Flags

| Excuse | Reality |
|---|---|
| *"Guess the project name or reuse the last demo project without asking"* | NEVER invent a project name or assume a reference project. Always STOP at Phase 1 and ask for the project name/path and reference source first. |
| *"Edit the `.kicad_sch`/`.kicad_pcb` title block with regex or sed"* | Multi-line S-expressions break easily with regex. Always use `apply_gspe_titleblock.py` and confirm with `--verify`. |
| *"Export Gerbers/STEP immediately after `run_drc`"* | `run_drc` refills zones in memory only. Always call `refill_zones` + `save_board` before running `export_kicad_bundle.sh`. |
| *"Assume pin 1 of LED or switch pads are obvious"* | Always inspect pins via `batch_list_symbol_pins` (`Device:LED` has `1=K, 2=A`) and connect duplicate pads on THT switches (`SW_PUSH_6mm_H5mm`). |
| *"Skip `--subst-models` on `glb`/`step`/`stl` exports"* | Without `--subst-models`, footprints referencing VRML models may miss `.step` component bodies in 3D exports. |
