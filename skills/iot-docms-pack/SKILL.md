---
name: iot-docms-pack
description: >
  Use when asked to audit sources and generate a complete GSPE DocMS
  documentation pack (up to 34 codes across all 5 packs) for a single IoT
  product/variant in `/dev-docs` PDF style with DocMS-compliant filenames.
license: MIT
metadata:
  version: "1.0"
  standard: DocMS-5Pack-34Codes
compatibility: Requires python3 and Google Chrome/Chromium for PDF export; uses chrome-devtools MCP when capturing live web UI and 3D viewer screens.
---

# `iot-docms-pack` — Full Product DocMS Documentation Suite

Audits all available sources for **1 product/app-variant**, reports exact missing inputs **before writing anything**, and generates DocMS-compliant `.md` + `/dev-docs`-styled `.pdf` deliverables into `docs/docms-<product-slug>[-<variant-slug>]/` organized by the 5 DocMS packs.

**Core principle:** Audit sources first (`SOURCE_READINESS.md`), stop for user confirmation and missing hardware/3D/wiring inputs, extract counts/OIDs deterministically, never fabricate physical specs, and validate every DocMS filename before finishing.

**New Pack vs Resume/Revision Gate:**
- **New Pack**: Always run Phase 1 (`scan_product_sources.py`) and **STOP at Phase 2** to present Source Readiness Notes and confirm scope/missing sources.
- **Resume / Revision**: If `docs/docms-<product-slug>[-<variant-slug>]/SOURCE_READINESS.md` exists, inspect its `[x]` / `[ ]` progress checkboxes and generate/revise only the remaining or requested packs/codes.

---

## Output Location & DocMS Naming Contract

Save one dedicated folder per product/variant: `docs/docms-<product-slug>[-<variant-slug>]/` containing `SOURCE_READINESS.md`, `assets/`, optional `sources/`, and `01_Sales_Pack/` through `05_Engineering_Source/`.
- **Strict DocMS Filename:** `<Product>_[Variant_]<Code>_<Name>_v<X.Y>_<YYYYMMDD>.pdf` (no underscores inside `<Name>`; dual language uses `-ID` / `-EN` inside `<Name>`).
- **Bulk-Import Variant Note:** Pass `--variant-in-name` to `docms_pdf.py` if the user plans to bulk-import a variant pack directly into DocMS (avoids DocMS `import-scanner.ts` parsing `<Product>_<Variant>` as product slug).

---

## 4-Phase Workflow

| Phase | Goal | Mandatory Actions | Primary Tools |
|---|---|---|---|
| **1. Source Audit** | Discover evidence & gaps | Run `scan_product_sources.py` (read-only) to generate `SOURCE_READINESS.md` (`READY_AUTO` / `PARTIAL` / `NEEDS_USER_SOURCE` / `TEMPLATE_ONLY`) | `run_command`, `read_file` |
| **2. Notes & Confirm** | Present gaps & confirm scope | **STOP**: Share Source Readiness Notes (missing 3D/photos/wiring/KiCad/dims), ask scope (all 24 Required / Pack / Codes), language (`id`/`en`/`dual`), theme (`light`/`dark`), & extra sources | Chat |
| **3. Pack Generation** | Capture, extract & author | Capture live UI/3D once; run `--extract EL,RM,FM,CFG,API`; load **only the active pack reference**; write `.md`, export `.pdf` via `docms_pdf.py`, visually inspect PNGs/PDFs, update `SOURCE_READINESS.md` after each pack | `run_command`, `write_file`, `read_file`, `chrome-devtools` MCP |
| **4. Validate & Handoff** | Verify names & clean up | Run `docms_pdf.py --validate-dir` (and optional `--package-zip`); stop started daemons & close browser tabs | `run_command` |

---

### Phase 1 & 2: Source Readiness Audit (Always First)
Resolve `<skill-dir>` from this `SKILL.md`'s parent directory, then run:

```bash
python3 <skill-dir>/scripts/scan_product_sources.py \
  --app-dir <path/to/apps/product> --docms-product <ProductSlug> \
  [--variant <Variant>] [--firmware-dir <dir>] [--node-dir <dir>] \
  [--extra-sources-dir <dir>] --out-dir docs/docms-<product-slug>[-<variant-slug>]
```

Summarize the readiness counts and **exact missing sources** in chat, then **STOP** until the user supplies missing files (into `sources/` or a path) or confirms which packs/codes to generate (and whether `PARTIAL` items may use `[TBD — Requires Hardware/Site Input]` markers).

### Phase 3: Pack-by-Pack Generation & Visual Evidence
- **Deterministic Data Extracts (never count by hand):**
  ```bash
  python3 <skill-dir>/scripts/scan_product_sources.py --app-dir <app> --docms-product <Slug> --extract ALL
  ```
- **Live Browser & 3D Visual Priority:**
  1. **Web UI / Live 3D Viewer:** Log in with the product-specific account (`<product>@gmail.com`, never generic `admin@gmail.com` except for admin-only `AM` views), wait until loading spinners/skeletons clear and `<canvas>`/`<svg>` render (Anti-Blank Gate), save PNGs to `assets/`, and verify every PNG with `read_file`.
  2. **User-Supplied Renders:** Embed provided high-res PNG/JPG product images directly.
  3. **Raw 3D / CAD Files:** Render `.glb`/`.gltf`/`.stl`/`.obj` via a lightweight headless-Chrome Three.js snapshot page (using `--three-js` / `THREE_JS_PATH` offline or CDN online). For native CAD (`.step`/`.iges`/`.sldprt`), ask the user for exported PNG/GLB renders—never guess geometry.
- **Load Only Active Pack Reference:**
  - Pack 01 (`BR`, `DS`, `CAT`, `PROP`, `QA`) → [references/pack-01-sales.md](./references/pack-01-sales.md)
  - Pack 02 (`UM`, `AM`, `ADD`) → [references/pack-02-user.md](./references/pack-02-user.md)
  - Pack 03 (`IG`, `CC`, `WD`, `FAT`, `SAT`, `UAT`, `HO`, `DEP`, `CFG`) → [references/pack-03-delivery.md](./references/pack-03-delivery.md)
  - Pack 04 (`MG`, `TS`, `KL`, `RN`, `SL`, `SP`) → [references/pack-04-support.md](./references/pack-04-support.md)
  - Pack 05 (`FM`, `EL`, `PO`, `RM`, `QC`, `WI`, `FW`, `API`, `ARCH`, `PCB`, `TEST`) → [references/pack-05-engineering.md](./references/pack-05-engineering.md)
- **Export `/dev-docs`-Styled PDFs:**
  ```bash
  python3 <skill-dir>/scripts/docms_pdf.py <pack-dir>/<file>.md [--orientation landscape] [--layout brochure|datasheet] [--variant-in-name]
  ```
  Visually inspect generated `.pdf` files with `read_file`, update `[x]` checkboxes in `SOURCE_READINESS.md` after each pack, and checkpoint cleanly between packs.

### Phase 4: Final Validation & Optional Bulk-Import ZIP
```bash
python3 <skill-dir>/scripts/docms_pdf.py --validate-dir docs/docms-<product-slug>[-<variant-slug>]
# Optional clean PDF-only ZIP grouped by the 5 DocMS packs:
python3 <skill-dir>/scripts/docms_pdf.py --package-zip docs/docms-<product-slug>.zip --source-dir docs/docms-<product-slug>[-<variant-slug>]
```

---

## Rationalizations & Red Flags

| Excuse | Reality |
|---|---|
| *"Generate all 24 PDFs immediately without stopping"* | Always run Phase 1 & **STOP at Phase 2** so the user sees missing hardware/3D/wiring sources before generation starts. |
| *"Estimate physical dimensions, power ratings, or pinouts"* | Never fabricate physical/electrical specs. Use verified sources or mark `[TBD — Requires Hardware Input]` explicitly. |
| *"Count OIDs or installed devices by eye"* | Always run `scan_product_sources.py --extract EL,RM,FM,CFG,API` for exact deterministic tables. |
| *"Skip `--validate-dir` because filenames look right"* | Underscores in `[Name]` or bad dates break DocMS upload. Always run `--validate-dir` before handoff. |
