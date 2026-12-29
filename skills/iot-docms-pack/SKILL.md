---
name: iot-docms-pack
description: >
  Use when preparing, auditing, or building GSPE DocMS product documentation
  for 5 packs (01_Sales_Pack through 05_Engineering_Source, 34 codes, Gap
  Analysis, or DocMS bulk-import) for a single IoT product or variant.
license: MIT
metadata:
  version: "1.1"
  standard: DocMS-5Pack-34Codes
compatibility: Requires python3 and Google Chrome/Chromium; uses chrome-devtools MCP for live web/3D UI capture.
---

# `iot-docms-pack` — Full Product DocMS Suite

Produces DocMS-compliant `.md` + `/dev-docs`-styled `.pdf` deliverables for **1 product/variant** in `docs/docms-<product-slug>[-<variant-slug>]/` (`SOURCE_READINESS.md`, `sources/`, `assets/`, `01_Sales_Pack/`..`05_Engineering_Source/`).

**Core principle:** Audit sources first, **STOP** for user confirmation before writing any document, extract counts/OIDs deterministically, never fabricate physical specs, and validate every DocMS filename. **Violating the letter of these gates is violating their spirit.**

## Quick Reference & Commands

Resolve `<skill-dir>` from this file's directory (run scripts with `--help` for all flags):

| Step | Command | Purpose |
|---|---|---|
| **1. Audit** | `python3 <skill-dir>/scripts/scan_product_sources.py --app-dir <app> --docms-product <Slug> --out-dir <out>` | Writes `SOURCE_READINESS.md` & `sources/HARDWARE_INPUT_TEMPLATE.md` |
| **2. Extract** | `python3 <skill-dir>/scripts/scan_product_sources.py --app-dir <app> --docms-product <Slug> --extract ALL` | Exact `EL`, `RM` (`RM-FULL` for all OIDs), `FM`, `CFG`, `API` tables |
| **3. 3D Preview** | `python3 <skill-dir>/scripts/render_3d_preview.py <model.glb\|stl\|obj> <out.png>` | Renders 3D files (rejects `.step`/`.sldprt` → ask PNG/GLB) |
| **4. PDF Export** | `python3 <skill-dir>/scripts/docms_pdf.py <file.md> [--variant-in-name]` | Exports `/dev-docs` PDF & enforces DocMS naming |
| **5. Validate** | `python3 <skill-dir>/scripts/docms_pdf.py --validate-dir <out>` | Verifies all deliverables (`--package-zip` for bulk import) |

## Mandatory Gated Workflow

1. **Phase 1 — Source Audit (Read-Only):** Run `scan_product_sources.py`. If `SOURCE_READINESS.md` already exists, resume/revise only unchecked `[ ]` or requested codes.
2. **Phase 2 — Notes & Confirmation (MANDATORY STOP):** Present readiness counts (`READY_AUTO` / `PARTIAL` / `NEEDS_USER_SOURCE` / `TEMPLATE_ONLY`) and missing sources. **STOP** and ask: scope (24 Required / Pack / Codes), missing files or `[TBD]` approval, language (`id`/`en`/`dual` using `-ID`/`-EN`), theme (`light`/`dark`), and `--variant-in-name` if bulk-importing.
3. **Phase 3 — Pack-by-Pack Generation:** Capture live UI/3D once via `chrome-devtools` MCP (`<product>@gmail.com`, Anti-Blank Gate, inspect PNGs via `read_file`). Load **only the active pack reference**: [pack-01-sales.md](./references/pack-01-sales.md), [pack-02-user.md](./references/pack-02-user.md), [pack-03-delivery.md](./references/pack-03-delivery.md), [pack-04-support.md](./references/pack-04-support.md), [pack-05-engineering.md](./references/pack-05-engineering.md). Write `.md`, export `.pdf` via `docms_pdf.py`, inspect PDFs via `read_file`, check off `[x]` in `SOURCE_READINESS.md`.
4. **Phase 4 — Validate & Cleanup:** Run `--validate-dir`, stop started daemons, close browser tabs.

## Rationalizations & Red Flags - STOP

| Excuse | Reality |
|---|---|
| *"User is in a hurry, generate all 24 PDFs now"* | Always run Phase 1 and **STOP at Phase 2** before writing any document. |
| *"Estimate physical dimensions, power, or pinouts"* | Never fabricate hardware specs. Use `sources/` or mark `[TBD]`. |
| *"Count OIDs or devices manually"* | Always run `--extract` (`RM-FULL` for complete OID tables). |

**Red Flags - STOP immediately if you catch yourself thinking:**
- *"I'll skip `SOURCE_READINESS.md` and start writing `BR`/`DS` directly."*
- *"I'll omit `[TBD]` on `PARTIAL` docs so they look finished."*
- *"Filenames look fine, no need for `--validate-dir`."*
