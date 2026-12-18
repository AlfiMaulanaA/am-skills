# `iot-product-device` (`/am-skills:iot-product-device`)

Official **PT Graha Sumber Prima Elektronik (GSPE)** Installed Device & Hardware Inventory (`GSPE-<PRODUCT>-ID-001`) generator for NexaBrick / GSPE IoT product apps.

---

## Features

- **Deterministic Device Parsing (`scripts/parse_installed_devices.py`)**: Reads `installed_devices_modbus.json`, `installed_devices_modular.json`, `deploy/installed_devices/*.json`, and `scripts/seed-devices.js` directly—never counting devices by hand.
- **Bus & Library Verification**: Inspects `middleware.manifest.py`, `deploy/docker-compose.middleware.yml` (serial/I2C bus mappings), `deploy/mqtt_config.json`, `dummy_data_*.json`, `seed-devices-rack.js`, `seed-bill-configs.js`, `seed-pue-*.js`, `mw-packages/PROTOCOL_OUT_POLLER/*/JSON/Config/Library/devices.json`, and `mw-packages/CORE/` (PCF8574 LED/Switch).
- **Strict Anti-Fabrication & Discrepancy Reporting**: Never invents MAC addresses or confirmed field IPs (marks repo placeholder/unconfirmed IPs explicitly) and documents any discrepancy between root and `deploy/` device configs in a callout box.
- **Official GSPE `ID-001` A4 Portrait PDF (`scripts/gspe_id_pdf.py`)**: `#1b365c` navy theme, Times New Roman / Liberation Serif, GSPE cover & seamless 3-column header, Riwayat Revisi & Lembar Pengesahan, Quantitative Callout Boxes, Master Device Table, per-device parameter tables, and BAB 1–6 blueprint.
- **Language & Revision Support**: Supports Indonesian (`id`, default), English (`en`), or Dual (`id` + `en`), plus Revision Mode for targeted section updates.

---

## Workflow

1. **Kickoff & Parse Devices**: Confirm target `apps/<product>/` and language (`id`/`en`/`dual`), run `parse_installed_devices.py`, and inspect manifests/seeds/configs.
2. **Verify Buses & Library**: Map serial/I2C/LAN buses, PCF8574 GPIO LED/switch mappings, and `PROTOCOL_OUT_POLLER` device definitions.
3. **Author `ID-001` Markdown**: Write complete document following [references/id-structure.md](./references/id-structure.md) (Riwayat Revisi, Pengesahan, BAB 1–6, Quantitative Callouts).
4. **Export A4 Portrait PDF**: Run `scripts/gspe_id_pdf.py` and verify `.md` + `.pdf` outputs.

---

## Usage Examples

```text
/am-skills:iot-product-device buatkan dokumen Installed Device Inventory (ID-001) untuk apps/smartrack dalam bahasa Indonesia
```

```text
/am-skills:iot-product-device generate dual-language (id + en) ID-001 hardware inventory for apps/container-20ft
```

---

## Output Structure

```text
docs/<product>-installed-device/
  GSPE-<PRODUCT>-ID-001_Daftar_Installed_Device_<Product>.md     # or _ID.md + _EN.md
  GSPE-<PRODUCT>-ID-001_Daftar_Installed_Device_<Product>.pdf    # or _ID.pdf + _EN.pdf
```

---

## Prerequisites

- **Python 3** (stdlib only)
- **Google Chrome** or **Chromium** (for headless A4 Portrait PDF export)

---

## Standalone Scripts

```bash
# Parse installed devices & seed-devices.js into Markdown tables
python3 skills/iot-product-device/scripts/parse_installed_devices.py \
  path/to/apps/<product> --markdown

# Convert ID-001 Markdown to A4 Portrait GSPE PDF
python3 skills/iot-product-device/scripts/gspe_id_pdf.py \
  path/to/GSPE-SMARTRACK-ID-001_Daftar_Installed_Device_SmartRack.md \
  --lang id \
  --product "NexaBrick SmartRack IOT" \
  --doc-no "GSPE-SMARTRACK-ID-001" \
  --revision "Rev. 00"
```

Supported flags for `gspe_id_pdf.py`: `--lang {id,en}`, `--product`, `--title`, `--subtitle`, `--doc-no`, `--revision`, `--date`, `--author`, `--company`, `--logo`.

---

## Skill Files

- [SKILL.md](./SKILL.md) — 4-phase workflow, kickoff gate, and anti-fabrication rules.
- [references/id-structure.md](./references/id-structure.md) — Official `ID-001` frontmatter, Riwayat Revisi & Pengesahan, and BAB 1–6 structure.
- [scripts/parse_installed_devices.py](./scripts/parse_installed_devices.py) — Deterministic JSON/seed parser for installed hardware & virtual devices.
- [scripts/gspe_id_pdf.py](./scripts/gspe_id_pdf.py) — A4 Portrait GSPE `ID-001` Markdown-to-PDF generator.
- [assets/gspe-logo.jpg](./assets/gspe-logo.jpg) — Official PT GSPE logo for cover and headers.
