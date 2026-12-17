# `iot-product-device` (`am-skills:iot-product-device`)

Official **PT Graha Sumber Prima Elektronik (GSPE)** Installed Device & Hardware Inventory (`ID-001`) generator for NexaBrick / GSPE IoT products.

## Features

- **Deterministic Device Parsing**: Reads `installed_devices_modbus.json`, `installed_devices_modular.json`, `deploy/installed_devices/*.json`, and `scripts/seed-devices.js` via `scripts/parse_installed_devices.py`.
- **Official GSPE `ID-001` A4 Portrait PDF**: `#1b365c` navy theme, Times New Roman / Liberation Serif, GSPE cover & seamless 3-column header, Riwayat Revisi & Lembar Pengesahan, and quantitative callout boxes.
- **Language Support**: Indonesian (`id`), English (`en`), or Dual (`id` + `en`).

## Standalone Scripts

```bash
# Parse installed devices & seed-devices.js to Markdown tables
python3 skills/iot-product-device/scripts/parse_installed_devices.py path/to/apps/<product> --markdown

# Convert ID-001 Markdown to A4 Portrait GSPE PDF
python3 skills/iot-product-device/scripts/gspe_id_pdf.py path/to/GSPE-SMARTRACK-ID-001.md
```
