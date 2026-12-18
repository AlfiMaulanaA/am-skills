# KiCad MCP & CLI Collaboration Guide

How `iot-product-kicad` coordinates KiCad MCP servers, `kicad-cli`, and companion Linux EDA tools cleanly without state conflicts.

---

## 1. Division of Labor Across Tools

| Tool / Server | Role | When to Use |
|---|---|---|
| **`kicad-mixelpixx` MCP** (`KiCAD-MCP-Server`) | **Authoring & Live Layout** | Create project, add/connect schematic symbols (`batch_add_and_connect`), autoplace fields, `sync_schematic_to_board`, outline, mounting holes, `batch_move_components`, `route_trace` / `route_pad_to_pad`, `add_copper_pour`, `refill_zones`, `save_board`, `run_erc`, `run_drc` |
| **`kicad` MCP** (`kicad-mcp-pro`) | **Review, DFM & Diagnostics** | Read-only design review, project/board inspection, DFM readiness checks, `kicad_get_version`, environment diagnostics (`kicad-mcp-pro doctor`) |
| **`kicad-cli`** (Native KiCad 10 CLI) | **Deterministic Exports & Gates** | Batch headless ERC/DRC JSON, Gerbers, Excellon drill, BOM CSV, Pick-and-Place POS CSV, Schematic/PCB PDF/SVG, 3D exports (`glb`, `step`, `stl`, `vrml`), raytraced `pcb render` PNGs |
| **`generate_interactive_bom`** (`InteractiveHtmlBom`) | **Assembly Visual BOM** | Generate standalone `ibom.html` for soldering & QA inspection |
| **`kikit`** | **Panelization** | Create multi-board manufacturing panels (V-cut, mouse-bites, rails, fiducials) |
| **`kibot`** | **CI/CD Pipelines** | Repeatable YAML-driven fabrication & documentation workflows |
| **`ngspice`** | **Circuit Simulation** | SPICE AC/DC/transient verification of analog/power subcircuits |

---

## 2. Verified KiCad 10.0.9 Rules & Pitfalls

1. **Always `refill_zones` + `save_board` before `kicad-cli` export:**
   - `run_drc` refills copper zones temporarily in memory for checking and does **not** save the filled polygons to disk.
   - Always call `refill_zones` then `save_board` before exporting Gerbers, PDF, SVG, STEP, GLB, or 3D renders so GND/power pours appear in outputs.
2. **Duplicate Pad Numbers on Tactile Switches (e.g. `SW_PUSH_6mm_H5mm`):**
   - KiCad 10 footprints often set `(duplicate_pad_numbers_are_jumpers no)`. Both pad `"1"` pins and both pad `"2"` pins must be explicitly connected by copper traces or DRC will report unconnected pads.
3. **Avoid Mixing `power:+5V`/`power:GND` Symbols with Same-Name Local Labels:**
   - `power:+5V` and `power:GND` create global power nets. Adding local `[net]` labels named `+5V` or `GND` on the same sheet triggers `[warning] Local and global labels have same name`.
   - Use consistent `global_label` for power rails, or attach `power:PWR_FLAG` to local net labels without redundant `power:+5V` symbols.
4. **Verify Diode/LED Pinout Before Wiring:**
   - `Device:LED` uses **Pin `1` = `K` (Cathode)** and **Pin `2` = `A` (Anode)**. Verify every symbol's pins via `batch_list_symbol_pins` before `batch_add_and_connect`.
5. **Center 3D Exports & Use `--subst-models` (`step`, `glb`, `stl`):**
   - Pass `--subst-models` so `.step` component bodies resolve cleanly even when footprints reference `.wrl`.
   - Center the board at `(0, 0, 0)` with `--user-origin <cx>x<cy>mm` (from `Edge.Cuts` center) and include `--include-tracks --include-pads --include-zones --include-silkscreen --include-soldermask` on both `glb` and `step` so 3D viewers aimed at origin never show a blank viewport.
6. **Live IPC Sync vs Disk-Pinned SWIG Mode:**
   - Enable **Preferences → Plugins → Enable KiCad API** in KiCad GUI for live IPC control.
   - If a project was created/opened via SWIG while not open in KiCad GUI, save changes via `save_board` before reloading in GUI or running `export_kicad_bundle.sh`.
7. **Sync Schematic to PCB Before Title Block Export (Order Matters):**
   - If you run `sync_schematic_to_board` after applying `apply_gspe_titleblock.py`, verify the PCB title block afterward with `--verify` (and re-run `apply_gspe_titleblock.py` if any fields were overwritten).
