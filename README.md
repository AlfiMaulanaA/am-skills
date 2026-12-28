<div align="center">

# `am-skills`

**Reusable Agent Skills Plugin for Software Engineering, GSPE IoT Product Docs, Animated Demo Videos & Browser Automation**

[![Version](https://img.shields.io/badge/version-1.4.0-2563eb?style=flat-square)](./plugin.json)
[![Skills](https://img.shields.io/badge/skills-8%20ready-10b981?style=flat-square)](#available-skills)
[![License](https://img.shields.io/badge/license-MIT-64748b?style=flat-square)](./plugin.json)
[![Runtime](https://img.shields.io/badge/runtime-Agent%20Skills%20Open%20Standard-0f172a?style=flat-square)](#supported-ai-agents)

[Available Skills](#available-skills) • [Supported AI Agents](#supported-ai-agents) • [GSPE IoT Suite](#gspe-iot-product-suite) • [Prerequisites](#prerequisites--mcp-setup) • [Installation](#installation) • [Testing](#testing)

</div>

---

## Overview

`am-skills` is a portable, modular Agent Skills bundle (`am-skills:*` plugin namespace + standalone `skills/<name>/SKILL.md` directories) providing **8 production-tested Agent Skills** across two complementary tracks:

1. **General Software & Web Engineering** — Automated multi-type software documentation (`dev-docs`), animated 1080p software demo videos (`software-video-demo`), and browser-first web/LMS automation (`web-quiz-assistant`).
2. **PT Graha Sumber Prima Elektronik (GSPE) IoT Product Suite** — Standardized User Manuals (`UM-001`), Installed Device Inventories (`ID-001`), Northbound Protocol Specifications (`PC-001`), and GSPE Broadcast Demo Videos for NexaBrick / SmartRack / PowerMeter / PTU systems.

---

## Available Skills

### General Software & Web Automation

| Skill | Slash Command | Highlights | Outputs | Docs |
|---|---|---|---|---|
| **`dev-docs`** | `/am-skills:dev-docs` | **7 document types** (`system-overview`, `feature-*`, `user-manual`, `api-reference`, `deployment-guide`, `database-schema`, `release-notes`), multi-type runs, Cover + **1-page TOC**, dynamic light/dark theme & brand accent, local offline Mermaid option (`--mermaid-js` / `MERMAID_JS_PATH`), live browser capture (`chrome-devtools` MCP), `id`/`en`/`dual` | `<doc-type>_<app>_<date>[_ID\|_EN].{md,pdf}` + `assets/` | [README](./skills/dev-docs/README.md) |
| **`software-video-demo`** | `/am-skills:software-video-demo` | Custom motion-graphics scenes (Intro, Workflow, Outro) + 1080p Playwright UI with **per-page badges (`#demo-badge`)**, visible cursor (`injectCursor`) & CSS GPU spotlight, **Anti-Blank & Anti-White-Flash** gates, **1-Scene Approval**, Edge-TTS (`id`/`en`), full-duration audio padding & `-16 LUFS` | `1920×1080` MP4 | [README](./skills/software-video-demo/README.md) |
| **`web-quiz-assistant`** | `/am-skills:web-quiz-assistant` | Preflight check, SSO/2FA/CAPTCHA human pause, read-only DOM + Network API analysis, 3 execution modes (Draft / UI Assist / Session API), explicit confirm before Submit | Draft answers or filled web forms | [README](./skills/web-quiz-assistant/README.md) |

### GSPE IoT Product Suite

| Skill | Slash Command | Standard | Highlights | Outputs | Docs |
|---|---|---|---|---|---|
| **`iot-product-manual`** | `/am-skills:iot-product-manual` | `GSPE-<PRODUCT>-UM-001` | Product-scoped analysis, approved seed/`dummy_publisher`, `<product>@gmail.com` login, Anti-Blank screenshots, A4 Portrait GSPE PDF (`id`/`en`/`dual`) | `GSPE-*-UM-001.{md,pdf}` + `assets/` | [README](./skills/iot-product-manual/README.md) |
| **`iot-product-device`** | `/am-skills:iot-product-device` | `GSPE-<PRODUCT>-ID-001` | Deterministic brace-balanced parsing of `installed_devices_*.json` & `seed-devices.js`, LAN IP/MAC & bus mapping (zero fabrication), callout boxes, A4 Portrait GSPE PDF | `GSPE-*-ID-001.{md,pdf}` | [README](./skills/iot-product-device/README.md) |
| **`iot-product-protocol`** | `/am-skills:iot-product-protocol` | `GSPE-<PRODUCT>-PC-001` | Deterministic parsing of `snmp-config.seed.json` (with per-section file & OID counts) & `PROTOCOL_OUT_SERVER`, SNMP OID/Trap & Modbus TCP register maps, BMS CLI test guides, **A4 Landscape** GSPE PDF | `GSPE-*-PC-001.{md,pdf}` | [README](./skills/iot-product-protocol/README.md) |
| **`iot-product-video-demo`** | `/am-skills:iot-product-video-demo` | GSPE 1080p Broadcast | App prep (seed, middleware, `dummy_publisher`), 1080p cursor/zoom capture, Anti-Blank & 1-Scene Approval gates, Edge-TTS VO (`id`/`en`), full-duration sidechain BGM (`-16 LUFS`) | `1920×1080` MP4 | [README](./skills/iot-product-video-demo/README.md) |
| **`iot-docms-pack`** | `/am-skills:iot-docms-pack` | DocMS 5-Pack / 34 Codes | Automated **Source Readiness Gate (`SOURCE_READINESS.md`)**, deterministic `EL`/`RM`/`FM`/`CFG`/`API` extractors, `/dev-docs`-styled PDFs (Portrait/Landscape/Brochure/Datasheet), strict DocMS naming validator & bulk-import ZIP packager | `docs/docms-<product>/` (5 Packs + `.pdf`) | [README](./skills/iot-docms-pack/README.md) |

---

## Supported AI Agents

All 8 skills follow the open **Agent Skills (`SKILL.md`)** standard, keep each skill self-contained (zero cross-skill Python imports, Python stdlib only), and resolve scripts relative to `<skill-dir>` instead of hardcoding a single runtime path.

| AI Agent / Runtime | Discovery Path | Install Command | Skill Support |
|---|---|---|---|
| **Google Antigravity (CLI / App / IDE)** | `~/.gemini/config/plugins/am-skills` | `bash install.sh` *(or `--target antigravity`)* | **8/8** (native `/am-skills:<skill>` namespace) |
| **Claude Code** | `~/.claude/plugins/am-skills` & `~/.claude/skills/` | `bash install.sh --target claude` | **8/8** (includes `.claude-plugin/plugin.json`) |
| **OpenAI Codex CLI** | `~/.agents/skills/` | `bash install.sh --target codex` *(alias: `--target agents`)* | **8/8** |
| **Cursor** | `~/.cursor/skills/` or `~/.agents/skills/` | `bash install.sh --target cursor` | **8/8** |
| **Gemini CLI** | `~/.gemini/skills/` or `~/.agents/skills/` | `bash install.sh --target gemini` | **8/8** |
| **OpenCode** | `~/.config/opencode/skills/` or `~/.agents/skills/` | `bash install.sh --target opencode` | **8/8** |
| **GitHub Copilot (VS Code / CLI), Windsurf, Cline, Roo Code** | `~/.agents/skills/` or repo `.agents/skills/` | `bash install.sh --target agents` | **8/8** |

### Per-Track Capability Requirements
- **CLI / File-only skills** (`iot-product-device`, `iot-product-protocol`, and `dev-docs` Track C: `database-schema`, `deployment-guide`, `release-notes`) — work in **any** agent with file read/write and shell tools (no MCP required).
- **Browser / MCP skills** (`web-quiz-assistant`, `iot-product-manual`, and `dev-docs` Track A/B) — require **`chrome-devtools` MCP** configured in the agent client.
- **Video demo skills** (`software-video-demo`, `iot-product-video-demo`) — require shell access plus `ffmpeg`, `ffprobe`, Playwright, and `edge-tts` (with `cinematic-motion-engine` or Remotion for motion-graphics scenes).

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
| `bash install.sh` | Checks prerequisites and symlinks the plugin to `~/.gemini/config/plugins/am-skills` (Antigravity default) |
| `bash install.sh --target claude` | Installs plugin + skills for Claude Code (`~/.claude/plugins/am-skills` & `~/.claude/skills/`) |
| `bash install.sh --target agents` | Installs all 7 skills to `~/.agents/skills/` (Codex CLI, Cursor, Copilot, Windsurf, OpenCode) |
| `bash install.sh --target cursor\|gemini\|opencode` | Installs all 7 skills to that agent's dedicated global skill directory |
| `bash install.sh --target all` | Installs to all supported AI agent directories in one run |
| `bash install.sh --copy [--target <target>]` | Copies clean files (excluding `.git`, tests, and caches) instead of creating symlinks |
| `bash install.sh --check` | Verifies `python3`, `node`, `npx`, Chrome/Chromium, `ffmpeg`, `ffprobe`, and `edge-tts` without installing |

After installing, **open a new session / restart your agent CLI/IDE** so all skills appear.

---

## Testing

Run the automated regression suite (requires `pytest`; video tests use `ffmpeg`/`ffprobe` when installed):

```bash
pytest -v
python3 -m py_compile skills/*/scripts/*.py
bash -n install.sh skills/*/scripts/*.sh
```

---

## Repository Structure

```text
am-skills/
├── .antigravity-plugin/
│   └── plugin.json
├── .claude-plugin/
│   └── plugin.json
├── plugin.json
├── install.sh
├── README.md
├── tests/                          # pytest regression suite for PDFs, parsers, video & installer
└── skills/
    ├── dev-docs/                   # Multi-type software docs (MD + styled PDF)
    ├── iot-docms-pack/             # Full 34-code DocMS Product Suite (Source Audit + /dev-docs PDFs)
    ├── iot-product-device/         # GSPE Hardware & Device Inventory (ID-001)
    ├── iot-product-manual/         # GSPE Product User Manual (UM-001)
    ├── iot-product-protocol/       # GSPE Northbound Protocol Spec (PC-001)
    ├── iot-product-video-demo/     # GSPE IoT Broadcast Demo Video
    ├── software-video-demo/        # General Software Animated Demo Video
    └── web-quiz-assistant/         # Browser-First Web & LMS Assistant
```
