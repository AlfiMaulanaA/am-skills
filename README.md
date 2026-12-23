# `am-skills`

Plugin bundle of **7 reusable Agent Skills** (`am-skills:*` namespace) for **PT Graha Sumber Prima Elektronik (GSPE)** IoT product engineering, software documentation, animated product demo videos, and browser-first web workflows.

---

## Available Skills

| Skill | Slash Command | Standard / Scope | Key Features | Outputs | Docs |
|---|---|---|---|---|---|
| **`dev-docs`** | `/am-skills:dev-docs` | General Software | 7 doc types (`system-overview`, `feature-*`, `user-manual`, `api-reference`, `deployment-guide`, `database-schema`, `release-notes`), Cover + TOC, live browser capture, `<doc-type>_<app-name>_<YYYY-MM-DD>` | `.md` + `.pdf` + `assets/*.png` | [README](./skills/dev-docs/README.md) |
| **`iot-product-manual`** | `/am-skills:iot-product-manual` | `GSPE-<PRODUCT>-UM-001` | Product-scoped analysis, approved seed/`dummy_publisher`, `<product>@gmail.com` login, Anti-Blank screenshots, A4 Portrait GSPE PDF (`id`/`en`/`dual`) | `GSPE-*-UM-001.{md,pdf}` + `assets/` | [README](./skills/iot-product-manual/README.md) |
| **`iot-product-device`** | `/am-skills:iot-product-device` | `GSPE-<PRODUCT>-ID-001` | Deterministic parsing of `installed_devices_*.json` & `seed-devices.js`, LAN IP/MAC & bus mapping (zero fabrication), quantitative callout boxes, A4 Portrait GSPE PDF | `GSPE-*-ID-001.{md,pdf}` | [README](./skills/iot-product-device/README.md) |
| **`iot-product-protocol`** | `/am-skills:iot-product-protocol` | `GSPE-<PRODUCT>-PC-001` | Deterministic parsing of `snmp-config.seed.json` & `PROTOCOL_OUT_SERVER`, SNMP OID/Trap & Modbus TCP register maps, BMS CLI test guides, **A4 Landscape** GSPE PDF | `GSPE-*-PC-001.{md,pdf}` | [README](./skills/iot-product-protocol/README.md) |
| **`iot-product-video-demo`** | `/am-skills:iot-product-video-demo` | GSPE 1080p Broadcast | App prep (seed, middleware, `dummy_publisher`), 1080p cursor/zoom capture, Anti-Blank & 1-Scene Approval gates, Edge-TTS VO (`id`/`en`), sidechain BGM (`-16 LUFS`) | `1920×1080` MP4 | [README](./skills/iot-product-video-demo/README.md) |
| **`software-video-demo`** | `/am-skills:software-video-demo` | General App 1080p | Custom Remotion/motion-graphics scenes + Playwright UI with per-page badges (`#demo-badge`), Anti-Blank & Anti-White-Flash gates, 1-Scene Approval, Edge-TTS VO (`id`/`en`), `-16 LUFS` | `1920×1080` MP4 | [README](./skills/software-video-demo/README.md) |
| **`web-quiz-assistant`** | `/am-skills:web-quiz-assistant` | Browser-First Web/LMS | Preflight check, SSO/2FA/CAPTCHA human pause, read-only DOM + Network API analysis, 3 methods (Draft / UI Assist / Session API), confirm before Submit | Draft answers or browser-filled forms | [README](./skills/web-quiz-assistant/README.md) |

---

## GSPE IoT Product Suite

For **PT Graha Sumber Prima Elektronik (GSPE)** / NexaBrick products (`apps/<product>/`), the four `iot-product-*` skills share a unified standard (`id`/`en`/`dual` support, official GSPE navy `#1b365c` branding, `<product>@gmail.com` product-specific auth, and `GSPE-<PRODUCT>-*` numbering):

1. **`am-skills:iot-product-manual` (`UM-001`)** — A4 Portrait User Manual with verified live UI screenshots.
2. **`am-skills:iot-product-device` (`ID-001`)** — A4 Portrait Installed Device & Hardware Inventory.
3. **`am-skills:iot-product-protocol` (`PC-001`)** — A4 Landscape Northbound Protocol Communication Specification (SNMP / Modbus TCP / BACnet / MQTT).
4. **`am-skills:iot-product-video-demo`** — 1080p narrated & animated showcase demo video.

---

## Prerequisites & MCP Setup

### Core Requirements (Web & Documentation Skills)
- **Python 3** (stdlib only for PDF generation and GSPE parsers/title blocks)
- **Node.js (v18+)** & `npx`
- **Google Chrome** or **Chromium** (used for headless PDF rendering and browser automation)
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

### Optional Skill-Specific Requirements
- **`iot-product-video-demo` & `software-video-demo`:** `ffmpeg`, Playwright, and `cinematic-motion-engine` (or Remotion) for custom motion-graphics scenes, Edge-TTS, and BGM.

---

## Installation

```bash
git clone https://github.com/AlfiMaulanaA/am-skills.git am-skills
cd am-skills
bash install.sh
```

Options:
- `bash install.sh --check` — Verify `python3`, `node`, `npx`, and Chrome/Chromium without installing.
- `bash install.sh --copy` — Copy plugin/skill directories instead of creating symlinks.

After installing, open a **new session / restart your CLI** so `/am-skills:<skill>` commands appear in the `/` menu.

---

## Repository Structure

```text
am-skills/
├── .antigravity-plugin/plugin.json
├── plugin.json
├── install.sh
├── README.md
└── skills/
    ├── dev-docs/
    ├── iot-product-device/
    ├── iot-product-manual/
    ├── iot-product-protocol/
    ├── iot-product-video-demo/
    ├── software-video-demo/
    └── web-quiz-assistant/
```
