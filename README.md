<div align="center">

# `am-skills`

**Reusable Agent Skills Plugin for Software Engineering, GSPE IoT Product Docs, Animated Demo Videos & Browser Automation**

[![Version](https://img.shields.io/badge/version-1.2.0-2563eb?style=flat-square)](./plugin.json)
[![Skills](https://img.shields.io/badge/skills-7%20ready-10b981?style=flat-square)](#available-skills)
[![License](https://img.shields.io/badge/license-MIT-64748b?style=flat-square)](./plugin.json)
[![Runtime](https://img.shields.io/badge/runtime-Antigravity%20CLI%20%7C%20Claude%20Code-0f172a?style=flat-square)](#installation)

[Available Skills](#available-skills) • [GSPE IoT Suite](#gspe-iot-product-suite) • [Prerequisites](#prerequisites--mcp-setup) • [Installation](#installation) • [Repository Structure](#repository-structure)

</div>

---

## Overview

`am-skills` is a modular plugin bundle (`am-skills:*` namespace) providing **7 production-tested Agent Skills** across two complementary tracks:

1. **General Software & Web Engineering** — Automated multi-type software documentation (`dev-docs`), animated 1080p software demo videos (`software-video-demo`), and browser-first web/LMS automation (`web-quiz-assistant`).
2. **PT Graha Sumber Prima Elektronik (GSPE) IoT Product Suite** — Standardized User Manuals (`UM-001`), Installed Device Inventories (`ID-001`), Northbound Protocol Specifications (`PC-001`), and GSPE Broadcast Demo Videos for NexaBrick / SmartRack / PowerMeter / PTU systems.

---

## Available Skills

### General Software & Web Automation

| Skill | Slash Command | Highlights | Outputs | Docs |
|---|---|---|---|---|
| **`dev-docs`** | `/am-skills:dev-docs` | **7 document types** (`system-overview`, `feature-*`, `user-manual`, `api-reference`, `deployment-guide`, `database-schema`, `release-notes`), multi-type runs, Cover + **1-page TOC**, **Document Scope**, Mermaid scaling, live browser capture (`chrome-devtools` MCP), `id`/`en`/`dual` | `<doc-type>_<app>_<date>.{md,pdf}` + `assets/` | [README](./skills/dev-docs/README.md) |
| **`software-video-demo`** | `/am-skills:software-video-demo` | Custom motion-graphics scenes (Intro, Workflow, Outro) + 1080p Playwright UI with **per-page badges (`#demo-badge`)**, smooth cursor & CSS GPU spotlight, **Anti-Blank & Anti-White-Flash** gates, **1-Scene Approval**, Edge-TTS (`id`/`en`), `-16 LUFS` | `1920×1080` MP4 | [README](./skills/software-video-demo/README.md) |
| **`web-quiz-assistant`** | `/am-skills:web-quiz-assistant` | Preflight check, SSO/2FA/CAPTCHA human pause, read-only DOM + Network API analysis, 3 execution modes (Draft / UI Assist / Session API), explicit confirm before Submit | Draft answers or filled web forms | [README](./skills/web-quiz-assistant/README.md) |

### GSPE IoT Product Suite

| Skill | Slash Command | Standard | Highlights | Outputs | Docs |
|---|---|---|---|---|---|
| **`iot-product-manual`** | `/am-skills:iot-product-manual` | `GSPE-<PRODUCT>-UM-001` | Product-scoped analysis, approved seed/`dummy_publisher`, `<product>@gmail.com` login, Anti-Blank screenshots, A4 Portrait GSPE PDF (`id`/`en`/`dual`) | `GSPE-*-UM-001.{md,pdf}` + `assets/` | [README](./skills/iot-product-manual/README.md) |
| **`iot-product-device`** | `/am-skills:iot-product-device` | `GSPE-<PRODUCT>-ID-001` | Deterministic parsing of `installed_devices_*.json` & `seed-devices.js`, LAN IP/MAC & bus mapping (zero fabrication), callout boxes, A4 Portrait GSPE PDF | `GSPE-*-ID-001.{md,pdf}` | [README](./skills/iot-product-device/README.md) |
| **`iot-product-protocol`** | `/am-skills:iot-product-protocol` | `GSPE-<PRODUCT>-PC-001` | Deterministic parsing of `snmp-config.seed.json` & `PROTOCOL_OUT_SERVER`, SNMP OID/Trap & Modbus TCP register maps, BMS CLI test guides, **A4 Landscape** GSPE PDF | `GSPE-*-PC-001.{md,pdf}` | [README](./skills/iot-product-protocol/README.md) |
| **`iot-product-video-demo`** | `/am-skills:iot-product-video-demo` | GSPE 1080p Broadcast | App prep (seed, middleware, `dummy_publisher`), 1080p cursor/zoom capture, Anti-Blank & 1-Scene Approval gates, Edge-TTS VO (`id`/`en`), sidechain BGM (`-16 LUFS`) | `1920×1080` MP4 | [README](./skills/iot-product-video-demo/README.md) |

---

## GSPE IoT Product Suite Standards

For **PT Graha Sumber Prima Elektronik (GSPE)** / NexaBrick products (`apps/<product>/`), the four `iot-product-*` skills share a unified engineering standard:

- **Consistent Branding & Numbering:** Official GSPE navy (`#1b365c`) styling and `GSPE-<PRODUCT>-{UM,ID,PC}-001` document numbering.
- **Multilingual Output:** Supports Indonesian (`id`), English (`en`), or dual-language (`dual`) generation.
- **Product-Scoped Auth:** Uses `<product>@gmail.com` accounts instead of generic admin logins for accurate role-scoped screenshots.

---

## Prerequisites & MCP Setup

### Core Requirements
- **Python 3** (stdlib only for PDF generation and GSPE parsers)
- **Node.js (v18+)** & `npx`
- **Google Chrome** or **Chromium** (headless PDF export and browser automation)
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

### Video Skill Requirements (`software-video-demo` & `iot-product-video-demo`)
- **`ffmpeg` & `ffprobe`** (1080p encoding, `-16 LUFS` loudness normalization, sidechain BGM auto-ducking)
- **Playwright** (`1920×1080` live browser capture)
- **`edge-tts`** (`>= 7.x` recommended for `id-ID` / `en-US` voiceovers) and optionally `cinematic-motion-engine` / Remotion

---

## Installation

```bash
git clone https://github.com/AlfiMaulanaA/am-skills.git am-skills
cd am-skills
bash install.sh
```

| Command | Behavior |
|---|---|
| `bash install.sh` | Checks prerequisites and symlinks the plugin to `~/.gemini/config/plugins/am-skills` |
| `bash install.sh --copy` | Copies plugin files instead of creating symlinks |
| `bash install.sh --check` | Verifies `python3`, `node`, `npx`, and Chrome/Chromium without installing |

After installing, **open a new session / restart your CLI** so all `/am-skills:<skill>` commands appear in the `/` menu.

---

## Repository Structure

```text
am-skills/
├── .antigravity-plugin/
│   └── plugin.json
├── plugin.json
├── install.sh
├── README.md
└── skills/
    ├── dev-docs/                   # Multi-type software docs (MD + styled PDF)
    ├── iot-product-device/         # GSPE Hardware & Device Inventory (ID-001)
    ├── iot-product-manual/         # GSPE Product User Manual (UM-001)
    ├── iot-product-protocol/       # GSPE Northbound Protocol Spec (PC-001)
    ├── iot-product-video-demo/     # GSPE IoT Broadcast Demo Video
    ├── software-video-demo/        # General Software Animated Demo Video
    └── web-quiz-assistant/         # Browser-First Web & LMS Assistant
```
