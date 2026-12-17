# `iot-product-protocol` (`am-skills:iot-product-protocol`)

Official **PT Graha Sumber Prima Elektronik (GSPE)** Protocol Communication (`PC-001`) generator for NexaBrick / GSPE IoT products.

## Features

- **Deterministic Source Parsing**: Reads `snmp-config.seed.json` via `scripts/parse_protocol_seed.py`, plus `middleware.manifest.py`, `*.mib`, `mqtt_config.json`, and `mw-packages/PROTOCOL_OUT_SERVER/`.
- **Official GSPE `PC-001` A4 Landscape PDF**: `#1b365c` navy theme, Times New Roman / Liberation Serif, GSPE cover & seamless 3-column header, Lembar Pengesahan, and wide multi-column OID/Modbus tables.
- **Language Support**: Indonesian (`id`), English (`en`), or Dual (`id` + `en`).

## Standalone Scripts

```bash
# Parse snmp-config.seed.json to Markdown OID tables
python3 skills/iot-product-protocol/scripts/parse_protocol_seed.py path/to/snmp-config.seed.json --markdown

# Convert PC-001 Markdown to A4 Landscape GSPE PDF
python3 skills/iot-product-protocol/scripts/gspe_pc_pdf.py path/to/GSPE-SMARTRACK-PC-001.md
```
