# `iot-product-manual` (`am-skills:iot-product-manual`)

Official **PT Graha Sumber Prima Elektronik (GSPE)** User Manual (`UM-001`) generator for NexaBrick / GSPE IoT product apps.

## Prerequisites

- **Python 3** (stdlib only)
- **Google Chrome** or **Chromium**
- **`chrome-devtools` MCP** (for running/opening the web UI and capturing per-page screenshots)

## Features

- **Kickoff Discussion**: Confirms target product app, whether to run database/menu seeds, and whether to run `dummy_publisher` simulation before mutating state.
- **Product-Focused Analysis**: Inspects only the target `apps/<product>/` for active menus, supported protocols, all available seeds, `dummy_publisher` usage, and product-specific login credentials (e.g., `fullapps@gmail.com`, `ptu@gmail.com`, `powermeter@gmail.com`).
- **Official GSPE `UM-001` PDF**: A4 Portrait, Times New Roman / Liberation Serif, `#1b365c` navy theme, GSPE cover & 3-column logo header (`Halaman : X dari Y`), Lembar Pengesahan, and official footer.

## Standalone PDF Converter

```bash
python3 skills/iot-product-manual/scripts/gspe_um_pdf.py path/to/GSPE-POWERMETER-UM-001.md
```
