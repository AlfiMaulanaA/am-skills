---
name: iot-product-device
description: >
  Use when asked to create an official GSPE Installed Device & Hardware
  Inventory document (ID-001) for any NexaBrick / GSPE IoT product app,
  covering installed Modbus/SNMP/Modular devices, external MQTT devices, LAN
  addressing, virtual analytic devices, Markdown, and A4 Portrait GSPE PDF.
license: MIT
metadata:
  version: "1.0"
  standard: GSPE-ID-001
compatibility: Requires python3 and Google Chrome/Chromium for A4 Portrait PDF export.
---

# `iot-product-device` — GSPE Official Installed Device Inventory (`ID-001`)

Generates official **PT Graha Sumber Prima Elektronik (GSPE)** Installed Device & Hardware Inventory documents matching the `GSPE-<PRODUCT>-ID-001` standard (A4 Portrait, `#1b365c` navy, Times New Roman, GSPE cover & seamless 3-column header, Lembar Pengesahan, quantitative callout boxes, and `.md` + `.pdf` output).

**Core principle:** Parse the product's actual `installed_devices_*.json`, `deploy/installed_devices/*.json`, `scripts/seed-devices.js`, and `mw-packages/PROTOCOL_OUT_POLLER/` library as the Single Source of Truth—never fabricate IP/MAC addresses or device counts.

**Revision Mode vs New Document Gate (Per Product):**
- **New Document (ALWAYS ask Kickoff Questions)**: If no `GSPE-<PRODUCT>-ID-001*.md` exists yet for `<product>` OR the prompt asks to create a new document, **ALWAYS ask the Phase 1 Kickoff Questions** before generating.
- **Revision Mode**: Only when `ID-001` for `<product>` already exists AND the prompt asks to revise/update it, edit only the requested sections and re-run `gspe_id_pdf.py`.

---

## Output Location & Naming

Save outputs inside `docs/` (or `documentation/` if preferred) under `<docs_dir>/<product>-installed-device/`:
- **Indonesian (`id`, default)**: `GSPE-<PRODUCT>-ID-001_Daftar_Installed_Device_<Product>.{md,pdf}` (or `_ID`)
- **English (`en`)**: `GSPE-<PRODUCT>-ID-001_Installed_Device_List_<Product>_EN.{md,pdf}`
- **Dual (`id` + `en`)**: Generates **2 separate `.md` + `.pdf` files** (`_ID` and `_EN`).

---

## 4-Phase Workflow

| Phase | Goal | Mandatory Actions | Primary Tools |
|---|---|---|---|
| **1. Kickoff & Parse Devices** | Confirm language & parse `apps/<product>/` | Ask **target product** & **language (`id`/`en`/`dual`)**; run `parse_installed_devices.py`; inspect `middleware.manifest.py`, `seed-devices*.js`, `seed-pue-*.js`, `seed-bill-configs.js`, `dummy_data_*.json` | Chat, `read_file`, `run_command` |
| **2. Verify Buses & Library** | Map hardware buses & parameters | Inspect `deploy/docker-compose.middleware.yml` (serial/I2C paths), `mw-packages/PROTOCOL_OUT_POLLER/*/JSON/Config/Library/devices.json`, and `mw-packages/CORE/` (PCF8574 LED/Switch) | `read_file`, `run_command` |
| **3. Author `ID-001` MD** | Write complete GSPE `ID-001` doc | Include Riwayat Revisi & Pengesahan, BAB 1–6, Quantitative Callout boxes, Master Device Table, per-device parameter tables, and virtual/rack inventory | `write_file` |
| **4. Export A4 Portrait PDF** | Build & verify `.pdf` | Run `gspe_id_pdf.py` (with `--lang id|en`) and verify `.md` + `.pdf` exist and are non-empty | `run_command` |

---

### Phase 1: Kickoff & Device Inspection (`apps/<product>/`)
1. **Kickoff Questions (skip items already answered)**:
   - **Target Product App**: Which product in `apps/<product>/` (e.g., `smartrack-customer`, `smartrack`, `powermeter`, `container-20ft`)?
   - **Document Language**: **Indonesian (`id`)**, **English (`en`)**, or **Dual (`id` + `en`)**? *(Default: `id`.)*
   - *(Optional note)*: Mention if any field-verified LAN IP/MAC table should be included (if not provided, mark placeholder/unconfirmed IPs clearly from repo config without fabricating MACs).
2. **Parse Installed Devices & Seeds**:
   - Run the bundled deterministic parser (never count devices by hand; resolve `<skill-dir>` from this `SKILL.md`'s parent directory):
     ```bash
     python3 <skill-dir>/scripts/parse_installed_devices.py apps/<product> --markdown
     ```
   - Read `apps/<product>/middleware.manifest.py`, `apps/<product>/deploy/docker-compose.middleware.yml`, `apps/<product>/deploy/mqtt_config.json`, `apps/<product>/dummy_data_*.json`, `apps/<product>/scripts/seed-devices-rack.js`, `seed-bill-configs.js`, and `seed-pue-*.js`.
   - Note any discrepancy between root `installed_devices_modbus.json` and `deploy/installed_devices_modbus.json` explicitly in a callout box.

### Phase 3: Author `ID-001` Markdown
Follow [references/id-structure.md](./references/id-structure.md) strictly:
- Include YAML frontmatter (`lang`, `product`, `title`, `subtitle`, `doc_no`, `revision`, `date`, `author`).
- Start with **RIWAYAT REVISI & PENGESAHAN DOKUMEN** (or **REVISION HISTORY & APPROVAL** in English), followed by `<!-- pagebreak -->`.
- Cover all 6 standard chapters (`BAB 1`..`BAB 6` / `CHAPTER 1`..`CHAPTER 6`), including **Quantitative Callout Boxes** (`> **Ringkasan Kuantitatif Perangkat Terpasang:** ...`) and per-device parameter tables.

### Phase 4: Export & Verify A4 Portrait PDF
Run via `python3` (never bare path; resolve `<skill-dir>` from this `SKILL.md`'s parent directory):

```bash
python3 <skill-dir>/scripts/gspe_id_pdf.py <path/to/GSPE-<PRODUCT>-ID-001....md>
```

*(If Dual, run for both `_ID.md` and `_EN.md`.)* Confirm `.md` and `.pdf` exist and are non-empty.

---

## Rationalizations & Red Flags

| Excuse | Reality |
|---|---|
| *"Count devices manually from memory"* | Always run `parse_installed_devices.py` to get exact counts across `installed_devices_*.json` and `seed-devices.js`. |
| *"Invent MAC addresses or confirmed IPs for LAN table"* | Never fabricate hardware MACs or field IPs. Use repo values and mark unconfirmed/placeholder IPs explicitly. |
| *"Skip asking `id`/`en`/`dual`"* | Always ask language on a new product document before writing. |
