---
name: iot-product-protocol
description: >
  Use when asked to create an official GSPE Protocol Communication
  specification (PC-001) for any NexaBrick / GSPE IoT product app, covering
  SNMP OID/Trap, Modbus TCP register maps, BACnet/MQTT, BMS testing guides,
  Markdown, and A4 Landscape GSPE PDF.
license: MIT
metadata:
  version: "1.0"
  standard: GSPE-PC-001
compatibility: Requires python3 and Google Chrome/Chromium for A4 Landscape PDF export.
---

# `iot-product-protocol` — GSPE Official Protocol Specification (`PC-001`)

Generates official **PT Graha Sumber Prima Elektronik (GSPE)** Protocol Communication documents matching the `GSPE-<PRODUCT>-PC-001` standard (**A4 Landscape**, `#1b365c` navy, Times New Roman, GSPE cover & seamless 3-column header, Lembar Pengesahan, complete OID/Register tables, and `.md` + `.pdf` output).

**Core principle:** Parse the product's actual `snmp-config.seed.json`, `middleware.manifest.py`, MIBs, and `mw-packages/PROTOCOL_OUT_SERVER/` code as the Single Source of Truth—never guess OIDs, register addresses, or data types.

**Revision Mode vs New Document Gate (Per Product):**
- **New Document (ALWAYS ask Kickoff Questions)**: If no `GSPE-<PRODUCT>-PC-001*.md` exists yet for `<product>` OR the prompt asks to create a new document, **ALWAYS ask the Phase 1 Kickoff Questions** before generating.
- **Revision Mode**: Only when `PC-001` for `<product>` already exists AND the prompt asks to revise/update it, edit only the requested sections and re-run `gspe_pc_pdf.py`.

---

## Output Location & Naming

Save outputs inside `docs/` (or `documentation/` if preferred) under `<docs_dir>/<product>-protocol/`:
- **Indonesian (`id`, default)**: `GSPE-<PRODUCT>-PC-001_Dokumen_Protokol_Komunikasi_<Product>.{md,pdf}` (or `_ID`)
- **English (`en`)**: `GSPE-<PRODUCT>-PC-001_Protocol_Communication_<Product>_EN.{md,pdf}`
- **Dual (`id` + `en`)**: Generates **2 separate `.md` + `.pdf` files** (`_ID` and `_EN`).

---

## 4-Phase Workflow

| Phase | Goal | Mandatory Actions | Primary Tools |
|---|---|---|---|
| **1. Kickoff & Parse Sources** | Confirm language & inspect protocol configs | Ask **target product** & **language (`id`/`en`/`dual`)**; parse `snmp-config.seed.json` via `parse_protocol_seed.py`; inspect `middleware.manifest.py`, `*.mib`, `mqtt_config.json`, & `mw-packages/PROTOCOL_OUT_SERVER/` | Chat, `read_file`, `run_command` |
| **2. Verify Register & Codec** | Confirm Modbus/SNMP/Northbound mapping | Check Modbus TCP register mapping, data types/codecs, `ALARM_V2` ring buffer, and active `PROTOCOL_OUT_SERVER` / `PROTOCOL_OUT_POLLER` modules | `read_file`, `run_command` |
| **3. Author `PC-001` MD** | Write complete GSPE `PC-001` spec | Include Lembar Kendali & Pengesahan, BAB 1–4, complete OID & Register tables, and CLI test commands (`snmpwalk`, `modpoll`, `pyModbusTCP`) | `write_file` |
| **4. Export A4 Landscape PDF** | Build & verify `.pdf` | Run `gspe_pc_pdf.py` (with `--lang id|en`) and verify `.md` + `.pdf` exist and are non-empty | `run_command` |

---

### Phase 1: Kickoff & Source Inspection (`apps/<product>/`)
1. **Kickoff Questions (skip items already answered)**:
   - **Target Product App**: Which product in `apps/<product>/` (e.g., `smartrack-customer`, `smartrack`, `powermeter`, `container-20ft`)?
   - **Document Language**: **Indonesian (`id`)**, **English (`en`)**, or **Dual (`id` + `en`)**? *(Default: `id`.)*
2. **Parse Protocol Sources**:
   - Run the bundled deterministic parser on `snmp-config.seed.json` (never count OIDs by hand; resolve `<skill-dir>` from this `SKILL.md`'s parent directory):
     ```bash
     python3 <skill-dir>/scripts/parse_protocol_seed.py apps/<product>/snmp-config.seed.json --markdown
     ```
   - Read `apps/<product>/middleware.manifest.py` (`ENABLED`, `MW_PRODUCT_KEY`), `apps/<product>/product.manifest.ts` (`productDeviceInternalPollers`), `apps/<product>/deploy/mqtt_config.json`, `apps/<product>/deploy/*/Comm.json`, and any `*.mib` file.
   - Check `mw-packages/PROTOCOL_OUT_SERVER/` for exact Modbus TCP port/codec/register allocation and `ALARM_V2` layout.

### Phase 3: Author `PC-001` Markdown
Follow [references/pc-structure.md](./references/pc-structure.md) strictly:
- Include YAML frontmatter (`lang`, `product`, `title`, `subtitle`, `doc_no`, `revision`, `date`, `author`).
- Start with **LEMBAR KENDALI DOKUMEN & PENGESAHAN** (or **DOCUMENT CONTROL & APPROVAL** in English), followed by `<!-- pagebreak -->`.
- Cover all 4 standard chapters (`BAB 1`..`BAB 4` / `CHAPTER 1`..`CHAPTER 4`):
  - **BAB 1**: Multi-protocol architecture & active `PROTOCOL_OUT_SERVER` / `PROTOCOL_OUT_POLLER` tables.
  - **BAB 2**: SNMP Protocol Out (Agent config, `sysOID`, `oidStructure`, section summary, complete OID table, Trap/Alarm table).
  - **BAB 3**: Modbus TCP Protocol Out (Server params, data types/codecs, register block summary, register map, `ALARM_V2`).
  - **BAB 4**: Connection testing & BMS troubleshooting (`snmpwalk`/`snmpget`/`snmpset`, `modpoll`, Python `pyModbusTCP`, firewall checklist).

### Phase 4: Export & Verify A4 Landscape PDF
Run via `python3` (never bare path; resolve `<skill-dir>` from this `SKILL.md`'s parent directory):

```bash
python3 <skill-dir>/scripts/gspe_pc_pdf.py <path/to/GSPE-<PRODUCT>-PC-001....md>
```

*(If Dual, run for both `_ID.md` and `_EN.md`.)* Confirm `.md` and `.pdf` exist and are non-empty.

---

## Rationalizations & Red Flags

| Excuse | Reality |
|---|---|
| *"Use Portrait `gspe_um_pdf.py` or `dev-docs`"* | `PC-001` MUST be **A4 Landscape** (`gspe_pc_pdf.py`) so wide OID/Modbus tables fit cleanly. |
| *"Summarize only 5 sample OIDs instead of reading `snmp-config.seed.json`"* | Run `parse_protocol_seed.py` to get the exact OID count, topics, and access flags. |
| *"Skip asking `id`/`en`/`dual`"* | Always ask language on a new product document before writing. |
