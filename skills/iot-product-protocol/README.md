# `iot-product-protocol` (`/am-skills:iot-product-protocol`)

Official **PT Graha Sumber Prima Elektronik (GSPE)** Protocol Communication (`GSPE-<PRODUCT>-PC-001`) generator for NexaBrick / GSPE IoT product apps.

---

## Features

- **Deterministic SNMP & Protocol Parsing (`scripts/parse_protocol_seed.py`)**: Parses `snmp-config.seed.json` directly for exact OID counts, `sysOID`, `oidStructure`, MQTT topic bindings, and read/write flags—never guessing OIDs or register maps.
- **Multi-Protocol Source Coverage**: Inspects `middleware.manifest.py`, `product.manifest.ts`, `*.mib`, `deploy/mqtt_config.json`, `deploy/*/Comm.json`, and `mw-packages/PROTOCOL_OUT_SERVER/` for Modbus TCP codecs, register maps, `ALARM_V2` ring buffers, BACnet/IP, and MQTT specs.
- **BMS & Integration Testing Guides**: Documents ready-to-run verification commands (`snmpwalk`, `snmpget`, `snmpset`, `modpoll`, Python `pyModbusTCP`) and firewall checklists in BAB 4.
- **Official GSPE `PC-001` A4 Landscape PDF (`scripts/gspe_pc_pdf.py`)**: Wide **A4 Landscape** layout tailored for multi-column OID and Modbus register tables, `#1b365c` navy theme, Times New Roman / Liberation Serif, GSPE cover & seamless 3-column header, and Lembar Kendali & Pengesahan.
- **Language & Revision Support**: Supports Indonesian (`id`, default), English (`en`), or Dual (`id` + `en`), plus Revision Mode for targeted updates.

---

## Workflow

1. **Kickoff & Parse Sources**: Confirm target `apps/<product>/` and language (`id`/`en`/`dual`), run `parse_protocol_seed.py`, and inspect manifests, MIBs, and `mqtt_config.json`.
2. **Verify Register & Codec**: Inspect `mw-packages/PROTOCOL_OUT_SERVER/` for exact Modbus TCP port/codec/register blocks and `ALARM_V2` layout.
3. **Author `PC-001` Markdown**: Write complete spec following [references/pc-structure.md](./references/pc-structure.md) (Lembar Kendali & Pengesahan, BAB 1–4).
4. **Export A4 Landscape PDF**: Run `scripts/gspe_pc_pdf.py` and verify `.md` + `.pdf` outputs.

---

## Usage Examples

```text
/am-skills:iot-product-protocol buatkan dokumen protokol komunikasi PC-001 untuk apps/smartrack-customer (bahasa Indonesia)
```

```text
/am-skills:iot-product-protocol generate English PC-001 protocol specification for apps/powermeter
```

---

## Output Structure

```text
docs/<product>-protocol/
  GSPE-<PRODUCT>-PC-001_Dokumen_Protokol_Komunikasi_<Product>.md     # or _ID.md + _EN.md
  GSPE-<PRODUCT>-PC-001_Dokumen_Protokol_Komunikasi_<Product>.pdf    # or _ID.pdf + _EN.pdf
```

---

## Prerequisites

- **Python 3** (stdlib only)
- **Google Chrome** or **Chromium** (for headless A4 Landscape PDF export)

---

## Standalone Scripts

```bash
# Parse snmp-config.seed.json to Markdown OID summary & tables
python3 skills/iot-product-protocol/scripts/parse_protocol_seed.py \
  path/to/apps/<product>/snmp-config.seed.json --markdown

# Convert PC-001 Markdown to A4 Landscape GSPE PDF
python3 skills/iot-product-protocol/scripts/gspe_pc_pdf.py \
  path/to/GSPE-SMARTRACK-PC-001_Dokumen_Protokol_Komunikasi_SmartRack.md \
  --lang id \
  --product "NexaBrick SmartRack IOT" \
  --doc-no "GSPE-SMARTRACK-PC-001" \
  --revision "Rev. 00"
```

Supported flags for `gspe_pc_pdf.py`: `--lang {id,en}`, `--product`, `--title`, `--subtitle`, `--doc-no`, `--revision`, `--date`, `--author`, `--company`, `--logo`.

---

## Skill Files

- [SKILL.md](./SKILL.md) — 4-phase workflow, kickoff gate, and source-of-truth rules.
- [references/pc-structure.md](./references/pc-structure.md) — Official `PC-001` frontmatter, Lembar Kendali, and BAB 1–4 blueprint.
- [scripts/parse_protocol_seed.py](./scripts/parse_protocol_seed.py) — Deterministic `snmp-config.seed.json` parser.
- [scripts/gspe_pc_pdf.py](./scripts/gspe_pc_pdf.py) — A4 Landscape GSPE `PC-001` Markdown-to-PDF generator.
- [assets/gspe-logo.jpg](./assets/gspe-logo.jpg) — Official PT GSPE logo for cover and headers.
