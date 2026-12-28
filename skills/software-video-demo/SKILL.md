---
name: software-video-demo
description: >
  Use when asked to create a narrated, animated product demo video for any
  general web application or software system (Next.js, React, SaaS, internal
  portals), combining custom Remotion or motion-graphics scenes, kinetic
  callouts, 1080p Playwright UI captures, Edge-TTS voiceover, and auto-ducked BGM.
license: MIT
metadata:
  version: "1.0"
  mode: orchestrator
compatibility: Requires ffmpeg, Node.js, Playwright, and cinematic-motion-engine (or Remotion) for motion-graphics scenes, TTS, and BGM.
---

# `software-video-demo` — Animated Software & SaaS Demo Video

Produces 1080p narrated software demo videos that blend **custom Remotion / motion-graphics scenes** (animated intro, architecture/workflow explainers, kinetic callouts, outro) with **staged 1080p Playwright UI captures**, natural anti-AI Edge-TTS voiceover, and auto-ducked BGM (`-16 LUFS`).

**Core principle:** Never ship raw, unframed browser screen recordings or static blank-page title slides. Every demo MUST combine custom motion-graphics scenes with framed UI showcase beats, pass the Anti-Blank Gate, and clear the 1-Scene Approval Gate before batch rendering.

**New Demo vs Revision Gate:**
- **New Demo (ALWAYS ask Kickoff Questions)**: If no demo exists yet for the target app OR the user asks for a new demo, **ALWAYS ask undecided Phase 1 Kickoff Questions** before seeding or filming.
- **Revision Mode**: When revising specific scenes, motion graphics, narration, or BGM, re-render only the affected scene(s) and re-assemble.

---

## 4-Phase Orchestration Workflow

| Phase | Goal | Mandatory Actions | Primary Tools |
|---|---|---|---|
| **1. Kickoff & App Inspection** | Confirm scope, brand & stack | Ask **Target URL/Repo**, **UI Theme (`light`/`dark`)**, **Language (`id`/`en`)**, **Brand style/logo**, **Auth & Seed?**; inspect routes, roles & key flows | Chat, `read_file` |
| **2. Pilot Scene & Approval Gate** | Boot app & verify 1 pilot scene | Start app/seed if local; pass **Anti-Blank Gate**; render **1 pilot scene** (motion-staged UI + kinetic callout); inspect still via **`read_file`**; **STOP for user approval** | `run_command`, `read_file` |
| **3. Custom Motion + All Scenes** | Render motion scenes, UI & VO | Build custom **Remotion / `cinematic-motion-engine` motion scenes** (Intro, Architecture/Workflow animation, 30/70 Staged UI beats, Outro) + Edge-TTS VO | `run_command`, `write_file` |
| **4. Assemble & QA Verify** | Mix 1080p MP4 & verify stills | Run `bash scripts/assemble_demo.sh` (`-16 LUFS` + sidechain BGM); inspect final transition stills via **`read_file`**; stop started daemons | `run_command`, `read_file` |

---

### Phase 1: Kickoff & Stack Inspection
1. **Kickoff Questions (skip items already answered by the user)**:
   - **Target App / URL**: Which repo path or running URL (e.g., `http://localhost:3300`)?
   - **Seed / Demo Data**: Should we use existing data or run a clean demo seed (avoiding `test123`/`asdf` clutter)?
   - **UI Theme**: **Light Mode** or **Dark Mode**? *(Ask explicitly; do not guess.)*
   - **Narration & Badge Language**: **Indonesian (`id`)** or **English (`en`)** — applies to both Edge-TTS voiceover and on-screen page badges/callouts, plus **BGM backsound** (`yes/no`).
   - **Visual Brand**: Custom logo/accent color, or clean neutral slate/blue tech aesthetic?
2. **Codebase Inspection**: Read routes, auth flow, and core modules (`package.json`, `docker-compose.yml`, `prisma/schema.prisma`) to design a **5–8 scene storyboard** mixing motion graphics and live UI.

### Phase 2: Custom Motion + Staged UI Scene Rules (Mandatory)
Every demo video MUST include all three scene types (see [references/motion-scenes.md](./references/motion-scenes.md)):
1. **Custom Motion-Graphics / Remotion Scenes** (minimum 3 per demo):
   - **Intro Opener**: Animated brand/app title, kinetic subtitle, and 3 feature pill badges (`cinematic-motion-engine` / Remotion).
   - **Animated Architecture or Workflow Explainer**: Custom animated nodes, data-flow arrows, or kinetic metric cards explaining *how the system works* (never a static text slide).
   - **Outro Summary Card**: Animated 3-point takeaway + CTA.
2. **Staged UI Showcase Beats (Floating Badge + Smooth Cursor/Spotlight)**:
   - Inject an on-screen **Page/Step Badge (`#demo-badge`)** on every UI scene (e.g., `01 · Login`, `02 · Dashboard`, `03 · Analytics`, `04 · Settings`, localized to `id` or `en`) so viewers always know which screen they are seeing.
   - Embed Playwright 1080p UI captures with visible cursor movement and smooth CSS GPU spotlight zoom (`spotlight()`).
3. **Anti-Blank, Anti-White-Flash & 1-Scene Approval Gate**:
   - Wait (`waitForAppReady`) until `"Loading..."`, spinners, and skeleton loaders disappear and `<canvas>`/`<svg>` elements render. Never capture `404`/`403`/`500` pages.
   - **Prevent `about:blank` White Flash**: Playwright `new_page()` starts on white `about:blank` before `goto()` paints. Trim leading `0.6s` (`-ss 0.6`) from raw `.webm` clips (or navigate within a single dark-primed page) and use smooth fade/crossfade transitions between scenes.
   - Render **1 pilot scene** first, extract a still frame via `ffmpeg`, inspect it with **`read_file`**, and **STOP to ask the user** for approval on pacing, motion style, zoom, and voice register before rendering remaining scenes.

### Phase 3 & 4: Voiceover, Assembly & Verification
- Synthesize natural anti-AI Edge-TTS voiceover via `edge-tts` (check `~/.local/bin/edge-tts` if not in `PATH`, using `id-ID-ArdiNeural` / `id-ID-GadisNeural` or `en-US-AndrewNeural`) or `cme.mjs vo`.
- **Audio & Motion Quality Rules (Non-Negotiable):**
  - **NEVER use `ffmpeg zoompan` on still PNGs** — integer-pixel rounding causes visible ringing/jitter. Render real smooth 30/60fps motion in Remotion / Playwright / browser.
  - **NEVER use synthetic percussive WAVs (`cme.mjs audio`) as BGM** — they sound like typing/clicking artifacts. Use a real royalty-free music file (`--bgm music.mp3`) or clean VO-only (`-16 LUFS`) when no real music track exists.
  - **NEVER ship a silent demo when VO is expected** and **NEVER use generic AI-slop dark-grid buzzword cards** — match the actual app's real visual identity and focus on real UI actions.
- Assemble scenes, VO, and sidechain-ducked BGM (`-16 LUFS`) via `bash` (never bare path; resolve `<skill-dir>` from this `SKILL.md`'s parent directory):

```bash
bash <skill-dir>/scripts/assemble_demo.sh \
  --list concat.txt --out demo-out/demo-final.mp4 --vo vo.mp3 --bgm bgm.mp3
```

- Extract transition stills from the final MP4 and inspect with **`read_file`**, then stop any dev server daemons we started.

---

## Rationalizations & Red Flags

| Excuse | Reality |
|---|---|
| *"User is in a hurry, skip custom motion graphics and just record raw Playwright"* | Raw unframed screen recordings look amateur. Always use `cinematic-motion-engine` / Remotion for Intro, Architecture/Workflow animation, and 30/70 Staged UI frames. |
| *"Render a static HTML blank page for Intro/Outro to save time"* | Static slides violate the motion-graphics requirement. Use kinetic typography, animated pills/nodes, and transitions. |
| *"Film all 7 scenes at once to finish faster"* | Always pass the **1-Scene Approval Gate** first—fixing pacing/zoom/voice on 1 pilot scene saves re-rendering the whole video. |
| *"Skip `read_file` on stills because Playwright succeeded"* | Skeleton loaders, clipped frames, or blank canvases only show up on visual inspection. Always check stills with `read_file`. |
| *"Use `ffmpeg zoompan` on PNGs or synthetic `cme.mjs audio` BGM"* | `zoompan` causes ringing/jitter and synthetic WAVs sound like typing clicks. Use real browser/Remotion motion and real music (or VO-only). |
