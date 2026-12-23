# `software-video-demo` (`/am-skills:software-video-demo`)

Automated **1080p animated product demo video** generator for **any general web application or software system** (Next.js, React, SaaS, internal portals). Combines **custom Remotion / motion-graphics scenes** (Intro, Architecture/Workflow explainers, kinetic callouts, Outro) with **staged Playwright UI captures**, natural Edge-TTS voiceover, and auto-ducked BGM.

---

## Features

- **Custom Motion-Graphics & Remotion Scenes**: Never ships raw unframed browser recordings or blank static slides—includes animated Intro, animated Architecture/Workflow explainers, 30/70 split-screen UI showcase cards, and Outro.
- **Stack-Agnostic Web Support**: Works with Next.js, Vite, React, Docker Compose, or live URLs without IoT-specific assumptions.
- **Anti-Blank & 1-Scene Approval Gate**: Waits for skeletons/charts to finish rendering and stops after 1 pilot scene (inspected via `read_file`) for user approval before batch rendering.
- **Broadcast Audio Mixing (`scripts/assemble_demo.sh`)**: Real Edge-TTS narration (`id`/`en`) + optional real royalty-free BGM with sidechain auto-ducking mastered to `-16 LUFS` (never synthetic clicking WAVs or jittery `ffmpeg zoompan`).

---

## Usage Examples

```text
/am-skills:software-video-demo buatkan video demo 1080p untuk aplikasi DocMS di http://localhost:3300 dengan animasi alur approval dan voiceover bahasa Indonesia
```

---

## Skill Files

- [SKILL.md](./SKILL.md) — 4-phase workflow, motion-scene rules, and approval gates.
- [references/motion-scenes.md](./references/motion-scenes.md) — Storyboard structure, `cinematic-motion-engine` / Remotion commands, and Playwright capture helpers.
- [scripts/assemble_demo.sh](./scripts/assemble_demo.sh) — FFmpeg concat + sidechain BGM auto-ducking + `-16 LUFS` mastering.
