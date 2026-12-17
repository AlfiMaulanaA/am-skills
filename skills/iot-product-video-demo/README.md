# `iot-product-video-demo` (`am-skills:iot-product-video-demo`)

Unified 1080p product demo video orchestrator for NexaBrick / GSPE IoT and web applications.

## Combines

1. **Product Prep (`iot-product-manual`)**: Product-specific seed, middleware (`middleware.manifest.py`), `dummy_publisher.py`, Light/Dark theme, and product-account login (`<product>@gmail.com`).
2. **1080p Cursor/Zoom Capture**: Playwright 1080p recording with visible cursor, spotlight zoom, Anti-Blank Gate, and 1-Scene Approval Gate.
3. **Motion Graphics & Audio (`cinematic-motion-engine` + `ffmpeg`)**: Intro/outro animations, natural anti-AI Edge-TTS voiceover (`id`/`en`), and BGM with sidechain auto-ducking (`-16 LUFS`).

## Prerequisites

- **Node.js (v18+)** & **Playwright**
- **`ffmpeg`**
- **`cinematic-motion-engine`** skill (optional, for animated intro/outro & Edge-TTS/BGM)
