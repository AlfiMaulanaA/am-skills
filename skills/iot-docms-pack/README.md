# `iot-docms-pack`

Full-lifecycle **GSPE DocMS Documentation Pack** skill for `am-skills`. Audits all available codebase, firmware, live web/3D, and hardware sources for **1 product/variant**, prints explicit **Source Readiness Notes** (`SOURCE_READINESS.md`) before generating anything, and exports DocMS-compliant `/dev-docs`-styled PDFs across all **5 Packs / 34 Codes** (24 Required + 10 Optional).

## 5 Packs Covered

| Pack | Codes | Required | Default Layouts |
|---|---|---|---|
| `01_Sales_Pack` | `BR`, `DS`, `CAT`, `PROP`, `QA` | 2 (`BR`, `DS`) | `brochure` / `datasheet` / `standard` |
| `02_User_Pack` | `UM`, `AM`, `ADD` | 2 (`UM`, `AM`) | `standard` (Portrait) |
| `03_Delivery_Pack` | `IG`, `CC`, `WD`, `FAT`, `SAT`, `UAT`, `HO`, `DEP`, `CFG` | 7 | `standard` (Portrait; Landscape for `WD`, `CFG`) |
| `04_Support_Pack` | `MG`, `TS`, `KL`, `RN`, `SL`, `SP` | 4 | `standard` (Portrait; Landscape for `SL`, `SP`) |
| `05_Engineering_Source` | `FM`, `EL`, `PO`, `RM`, `QC`, `WI`, `FW`, `API`, `ARCH`, `PCB`, `TEST` | 9 | `standard` (Landscape for `FM`, `EL`, `PO`, `RM`; `.zip` for `PCB`) |

## Bundled Scripts (Python 3 stdlib only)

### 1. Audit Sources & Extract Deterministic Data (`scan_product_sources.py`)
```bash
# Generate SOURCE_READINESS.md before creating any documents
python3 scripts/scan_product_sources.py \
  --app-dir /path/to/NexaBrick-MonoRepo/apps/smartrack-customer \
  --docms-product Smart_Rack --variant Customer \
  --firmware-dir /path/to/Nexabrick_Firmware \
  --extra-sources-dir ./docs/docms-smart-rack-customer/sources \
  --out-dir ./docs/docms-smart-rack-customer

# Print deterministic Markdown extracts for EL, RM, FM, CFG, API
python3 scripts/scan_product_sources.py \
  --app-dir /path/to/NexaBrick-MonoRepo/apps/smartrack-customer \
  --docms-product Smart_Rack --extract ALL
```

### 2. Export `/dev-docs`-Styled PDFs, Validate & Package ZIP (`docms_pdf.py`)
```bash
# Convert a single DocMS Markdown file to PDF (auto-validates DocMS filename)
python3 scripts/docms_pdf.py docs/docms-smart-rack-customer/05_Engineering_Source/Smart_Rack_Customer_RM_Register-Map_v1.0_20261228.md

# Bulk-import-safe variant naming (places variant inside [Name])
python3 scripts/docms_pdf.py <file>.md --variant-in-name

# Validate all deliverables under a product pack directory
python3 scripts/docms_pdf.py --validate-dir docs/docms-smart-rack-customer

# Package clean PDF (+ PCB ZIP) deliverables into a DocMS bulk-import ZIP
python3 scripts/docms_pdf.py --package-zip docs/docms-smart-rack-customer.zip --source-dir docs/docms-smart-rack-customer
```

### 3. Render 3D Hardware Models (`render_3d_preview.py`)
```bash
python3 scripts/render_3d_preview.py docs/docms-smart-rack-customer/sources/rack.glb docs/docms-smart-rack-customer/assets/rack-3d.png
```
