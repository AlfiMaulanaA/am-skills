---
name: iot-product-video-demo
description: >
  Use when asked to create a narrated, animated product demo video for a
  NexaBrick / GSPE IoT app or web application—combining app prep (seed,
  middleware, dummy_publisher, product login), 1080p cursor/zoom UI
  recording, Remotion/motion-graphics intro/outro, natural TTS voiceover,
  and auto-ducked background music.
license: MIT
metadata:
  version: "1.0"
  mode: orchestrator
compatibility: Requires ffmpeg, Node.js, Playwright, and optionally cinematic-motion-engine for motion graphics/TTS/BGM.
---

# `iot-product-video-demo` — GSPE Broadcast Product Demo Video

Generates 1080p **GSPE Showcase Demo Videos** matching the exact visual style of `GSPE-NexaBrick-Software-Demo.mp4` and `GSPE-NexaBrick-Node-Demo.mp4`: dark `#07111f` blueprint grid stage, GSPE logo, Intro card with cyan pill badges, **split-screen showcase** (animated kinetic typography on the left 30% + floating rounded UI screenshot/clip frame on the right 70%), natural anti-AI Edge-TTS voiceover, and auto-ducked BGM.

**Core principle:** Capture crisp, verified, non-blank UI screenshots/clips from the live app first, then stage and render them inside `cinematic-motion-engine`'s GSPE broadcast template—never ship raw, unframed browser recordings.

**New Demo vs Revision Gate (Per Product):**
- **New Demo (ALWAYS ask Kickoff Questions)**: If no demo corpus exists yet for `<product>` OR the prompt asks for a new demo video, **ALWAYS ask the Phase 1 Kickoff Questions** before mutating DB/MQTT or recording.
- **Revision Mode**: When revising specific scenes, narration, zoom, or BGM on an existing demo, re-record/re-render only the affected scene(s) and re-assemble.

---

## 4-Phase Orchestration Workflow

| Phase | Goal | Mandatory Actions | Primary Tools |
|---|---|---|---|
| **1. Kickoff & App Prep** | Confirm scope & inspect `apps/<product>/` | Ask **seed?**, **middleware + `dummy_publisher`?**, **Light/Dark mode?**, **language (`id`/`en`)?**, **intro/BGM?**; inspect `product.manifest.ts`, `profile.js`, `seed.js` | Chat, `read_file` |
| **2. Start Stack & Film 1 Scene** | Boot app & verify 1 pilot scene | Start approved seed, `middleware.manifest.py`, `dummy_publisher.py`, & web app; log in as **`<product>@gmail.com`**; pass **Anti-Blank Gate**; film **1 scene** & inspect still via `read_file`; **STOP for user approval** | `run_command`, `read_file` |
| **3. Film All Scenes & Motion** | Capture tour + intro/outro + VO + BGM | Propose/film remaining scenes; generate intro/outro & natural anti-AI TTS via `cinematic-motion-engine` (`id-ID-ArdiNeural` / `GadisNeural` or `en-US`) | `run_command`, `write_file` |
| **4. Assemble & Cleanup** | Mix 1080p MP4 & stop daemons | Run `scripts/assemble_demo.sh` (concat + sidechain BGM auto-ducking + `-16 LUFS`); stop all started daemons & close browser | `run_command` |

---

### Phase 1: Kickoff & Product Inspection
1. **Kickoff Questions (skip items already answered by the user)**:
   - **Target Product / URL**: Which `apps/<product>/` or live URL?
   - **Run Seed?**: Execute `db:seed` (and which preset/3D scene variant if multiple exist)?
   - **Run Middleware & `dummy_publisher`?**: Start `apps/<product>/middleware.manifest.py` and `dummy_publisher.py` (auto-build from `DUMMY_SIMULATION_GUIDE.md` + `seed-devices*.js` + dashboard templates if missing)?
   - **UI Theme**: **Light Mode** or **Dark Mode**? *(Ask explicitly; do not guess.)*
   - **Narration Language & Audio**: **Indonesian (`id`)** or **English (`en`)** voiceover, plus **Intro/Outro animation & BGM backsound** (`ya/tidak`)?
2. **Product Auth & Features**:
   - Read `apps/<product>/profile.js` and `seed.js` to extract the product-specific account (e.g., `smartrack@gmail.com`, `powermeter@gmail.com`, `fullapps@gmail.com`). **NEVER use `admin@gmail.com`** when a product account exists. Note if `mustChangePassword: true` triggers `/change-password`.
   - Read `product.manifest.ts`, `scripts/presets/`, and `packages/module-*/MODULE.md` to plan 5–8 highlight scenes (e.g., dynamic/3D dashboard, power analytics, rule chains, alarm management, protocol out).

### Phase 2: Live Stack, Anti-Blank Gate & 1-Scene Approval Gate
1. Start approved seed, `python3 -u apps/<product>/middleware.manifest.py` (`IsDaemon: true`), `dummy_publisher.py` (`IsDaemon: true`), and the web app (`IsDaemon: true`).
2. **Anti-Blank Pre-Record Gate**: Before recording each scene, wait until `"Loading..."`, `"Loading chart..."`, `"Loading menu..."`, and `animate-pulse` skeletons disappear, `<canvas>`/`<svg>` elements have non-zero size, and MQTT/telemetry values are populated. Never record `404` or `Access Denied` screens.
3. **1-Scene Approval Gate (Mandatory)**:
   - Film **1 pilot scene** at `1920×1080` with smooth cursor + zoom spotlight (`references/pipeline.md`), extract a still frame (`ffmpeg`), and inspect it with `read_file`.
   - **STOP and ask the user** to review the 1-scene MP4 (zoom scale, pace, theme, narration register) before filming the remaining scenes.

### Phase 3 & 4: GSPE Broadcast Stage (`cinematic-motion-engine`) & Final Assembly
See [references/pipeline.md](./references/pipeline.md) for the exact **GSPE Broadcast Stage** layout (`#07111f` blueprint grid, GSPE logo, Intro pill badges, 30/70 split-screen showcase with floating UI card, and optional Topology pan-and-spotlight mode).
- Write natural, human-sounding narration (zero AI clichés).
- Generate Edge-TTS voiceover (`id-ID-ArdiNeural` / `id-ID-GadisNeural` or `en-US`) and render the 1080p stage via `cinematic-motion-engine` (`24fps`/`30fps`, `-16 LUFS` auto-ducked BGM).
- If post-mixing separate clips/VO/BGM via `ffmpeg`, run `assemble_demo.sh` with `bash` (never bare path; resolve `<skill-dir>` from this `SKILL.md`'s parent directory):

```bash
bash <skill-dir>/scripts/assemble_demo.sh \
  --list concat.txt --out demo-out/demo-final.mp4 --vo vo.mp3 --bgm bgm.mp3
```

- Stop all daemon processes we started once `demo-final.mp4` is verified.

---

## Rationalizations & Red Flags

| Excuse | Reality |
|---|---|
| *"Film all 8 scenes immediately without stopping"* | Always pass the **1-Scene Approval Gate** first so pacing, zoom, and voice register are approved before filming the rest. |
| *"Use `video-demo` verbatim on a Next.js app"* | `video-demo`'s `build` mode requires static `index.html` and forbids music/intro/cloud TTS. Use this orchestrator pipeline instead. |
| *"Record immediately after `page.goto()`"* | Dashboards/3D scenes show `"Loading chart..."` or blank canvases. Always pass the **Anti-Blank Gate** first. |
