# `am-skills`

Plugin bundle of reusable Agent Skills (`am-skills:*` namespace).

## Available Skills

- **`am-skills:dev-docs`** ([`skills/dev-docs/README.md`](./skills/dev-docs/README.md)) — Automated developer documentation generator for a single feature or full system: captures live screenshots & APIs, generates Mermaid flows, schemas, Markdown, and PDF output into `docs/` or `documentation/`.
- **`am-skills:iot-product-manual`** ([`skills/iot-product-manual/README.md`](./skills/iot-product-manual/README.md)) — Official GSPE User Manual (`UM-001`) generator for NexaBrick / GSPE IoT product apps: discusses product/seed/dummy-publisher scope, inspects product-specific menus/protocols/seeds/auth, captures per-page screenshots, and exports GSPE-branded A4 Portrait PDFs.
- **`am-skills:iot-product-protocol`** ([`skills/iot-product-protocol/README.md`](./skills/iot-product-protocol/README.md)) — Official GSPE Protocol Communication (`PC-001`) generator: parses `snmp-config.seed.json`, MIBs, and `PROTOCOL_OUT_SERVER` specs into A4 Landscape GSPE PDFs (`id`/`en`/`dual`).
- **`am-skills:iot-product-device`** ([`skills/iot-product-device/README.md`](./skills/iot-product-device/README.md)) — Official GSPE Installed Device & Hardware Inventory (`ID-001`) generator: parses `installed_devices_*.json`, `seed-devices.js`, and bus/library configs into A4 Portrait GSPE PDFs (`id`/`en`/`dual`).
- **`am-skills:web-quiz-assistant`** ([`skills/web-quiz-assistant/README.md`](./skills/web-quiz-assistant/README.md)) — Browser-first, human-in-the-loop skill for inspecting any website/LMS portal, adapting to varying auth flows, analyzing DOM & network APIs, and assisting with quizzes/assignments after user confirmation.

## Installation (Desktop Setup)

### 1. Prerequisites
- **Python 3** (for `dev-docs` PDF export)
- **Node.js (v18+)** & `npx`
- **Google Chrome** or **Chromium**
- **`chrome-devtools` MCP** configured in your agent client:

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest"]
    }
  }
}
```

### 2. Install Plugin & Skills
```bash
git clone <your-repo-url> am-skills
cd am-skills
bash install.sh
```

Options:
- `bash install.sh --check` — Verify `python3`, `node`, `npx`, and Chrome/Chromium without installing.
- `bash install.sh --copy` — Copy files instead of creating symlinks.

After installing, open a **new session / restart your CLI** so `/am-skills:dev-docs` and `/am-skills:web-quiz-assistant` appear in the `/` menu.
