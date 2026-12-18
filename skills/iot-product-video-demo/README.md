# `iot-product-video-demo` (`/am-skills:iot-product-video-demo`)

Unified 1080p **GSPE Showcase Demo Video** orchestrator for NexaBrick / GSPE IoT apps and web applications—combining live app prep, precision cursor/zoom UI recording, broadcast motion-graphics staging, natural TTS voiceover, and auto-ducked background music.

---

## Features

- **Mandatory Kickoff & App Prep**: Confirms target `apps/<product>/` (or live URL), whether to run database/3D presets (`db:seed`), whether to start product middleware + `dummy_publisher`, UI theme (**Light Mode** / **Dark Mode**), narration language (**`id`** / **`en`**), and intro/outro + BGM preferences before mutating state.
- **Product-Specific Auth & Feature Planning**: Reads `profile.js`, `seed.js`, `product.manifest.ts`, `scripts/presets/`, and `packages/module-*/MODULE.md` to log in with `<product>@gmail.com` (never `admin@gmail.com`) and plan 5–8 highlight scenes.
- **Anti-Blank Pre-Record Gate & 1-Scene Approval Gate**: Waits until `"Loading..."`, `"Loading chart..."`, skeletons, and `<canvas>`/`<svg>` charts fully render before capturing; films **1 pilot scene** first (`1920 × 1080` with smooth cursor + spotlight zoom), inspects a still frame via `read_file`, and **stops for user approval** before filming remaining scenes.
- **GSPE Broadcast Stage (`cinematic-motion-engine`)**: Renders `#07111f` blueprint grid stage with GSPE logo, Intro pill badges, **30/70 split-screen showcase** (kinetic typography left + floating rounded UI screenshot/clip right), and optional Topology pan-and-spotlight mode.
- **Natural Voiceover & Auto-Ducked Audio (`scripts/assemble_demo.sh`)**: Uses natural anti-AI Edge-TTS voices (`id-ID-ArdiNeural` / `id-ID-GadisNeural` or `en-US`), mixes clips + VO + BGM with `ffmpeg` sidechain auto-ducking normalized to `-16 LUFS`, and stops all started daemon processes afterward.

---

## Workflow

1. **Kickoff & Product Inspection**: Ask Kickoff Questions and inspect product credentials, manifests, and modules.
2. **Start Stack & Film 1 Pilot Scene**: Run approved seed, start middleware + `dummy_publisher` + web app daemons, log in as `<product>@gmail.com`, pass Anti-Blank Gate, film 1 pilot scene, inspect still frame, and **stop for user approval**.
3. **Film All Scenes & Motion**: Capture remaining scenes, generate natural Edge-TTS narration + intro/outro + BGM via `cinematic-motion-engine`.
4. **Assemble & Cleanup**: Mix final `1920×1080` MP4 via `scripts/assemble_demo.sh` and stop all started daemons.

---

## Usage Examples

```text
/am-skills:iot-product-video-demo buatkan video demo 1080p untuk apps/smartrack (bahasa Indonesia, dark mode, dengan intro & BGM)
```

```text
/am-skills:iot-product-video-demo record an English product walkthrough demo of apps/powermeter in light mode
```

---

## Prerequisites

- **Node.js (v18+)** and **Playwright**
- **`ffmpeg`** (for video concatenation and `-16 LUFS` sidechain BGM auto-ducking)
- **`cinematic-motion-engine`** skill (optional, for Remotion/motion-graphics intro/outro and Edge-TTS/BGM)

---

## Standalone Scripts

```bash
bash skills/iot-product-video-demo/scripts/assemble_demo.sh \
  --list concat.txt \
  --out demo-out/demo-final.mp4 \
  --vo vo.mp3 \
  --bgm bgm.mp3 \
  --bgm-vol 0.22
```

---

## Skill Files

- [SKILL.md](./SKILL.md) — 4-phase orchestration workflow, Anti-Blank Gate, and 1-Scene Approval Gate.
- [references/pipeline.md](./references/pipeline.md) — GSPE broadcast stage layout, cursor/zoom recording recipe, and audio specs.
- [scripts/assemble_demo.sh](./scripts/assemble_demo.sh) — `ffmpeg` video concat + voiceover + sidechain auto-ducking BGM mixer.
