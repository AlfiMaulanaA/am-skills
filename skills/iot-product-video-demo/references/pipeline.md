# `iot-product-video-demo` Pipeline & Integration Reference

## 1. Highlighted Features to Cover (Full Product Tour)

When filming a NexaBrick / GSPE IoT product, propose 5–8 focused scenes covering:
1. **Intro Opener** (`cinematic-motion-engine`): Brand & product title card + value proposition.
2. **System Login & Theme** (`/login`): Product account login (`<product>@gmail.com`), Light/Dark mode.
3. **Dynamic / 3D Dashboard** (`/`): Overview tab, 3D Rack/Container visualization, live telemetry metrics.
4. **Power / Environment / Cooling Tabs**: Real-time charts & analytics (PUE, Power Analyzer).
5. **Installed Devices & Protocol Out** (`/devices/*`, `/network/protocol-config`): Active pollers, MQTT, SNMP/Modbus status.
6. **Rule Chains & Automation** (`/manage-rule-chains`): Visual rule-chain orchestration.
7. **Alarm Management & Reports** (`/security/alarm-management`, `/report/*`): Thresholds, active alarms, historical logs.
8. **Outro Card** (`cinematic-motion-engine`): Summary & PT GSPE branding.

---

## 2. Narration Style (Natural, Anti-AI)

- **Conversational & direct**: Write spoken lines as a product engineer demonstrating the app to a customer or team member.
- **No AI clichés**: Avoid *"Selamat datang di era baru..."*, *"Secara keseluruhan..."*, *"Penting untuk dicatat..."*, or stiff textbook phrasing.
- **Action-synced**: Describe what the cursor just clicked or zoomed into (`spotlight`), one idea per beat (~12–18 words per 5s beat).

---

## 3. GSPE Broadcast Stage Design (`GSPE-NexaBrick-*-Demo.mp4` Style)

To match the official GSPE demo videos (`1920×1080`, `24fps`), render inside `cinematic-motion-engine` using this exact visual layout:
- **Stage Background**: Deep navy `#07111f` with subtle blueprint grid lines and ambient particles.
- **Brand Watermarks**:
  - GSPE logo (`skills/iot-product-manual/assets/gspe-logo.jpg`) in top-right corner on content beats (top-left on Intro).
  - Bottom-right muted label: `GSPE · <Product Name>`.
- **Intro Card (0–5s)**: `PT Graha Sumber Prima Elektronik` + large bold product title + 3 cyan-bordered pill badges (`#38bdf8`).
- **Content Beats (30% / 70% Split-Screen)**:
  - **Left 30%**: Monospace cyan kicker → bold white headline → cyan metric highlight (e.g., `11 Pollers · 6 Out Bridges`) → concise 1–2 line summary.
  - **Right 70%**: Floating rounded app card (`border-radius: 14px`, soft drop shadow) displaying the verified crisp UI screenshot (or short clip) with smooth slide-in & subtle zoom—no raw full-screen browser chrome.
- **Topology / Architecture Beats** *(optional)*: Camera pan & glowing amber/cyan spotlight boxes over the architecture diagram with a lower-left numbered pill (`02 · <Title>`).

## 4. Combining `cinematic-motion-engine` + Playwright + `assemble_demo.sh`

1. **Natural Voiceover (Edge-TTS)**:
   Use `node <cme-dir>/scripts/cme.mjs vo` (where `<cme-dir>` is your installed `cinematic-motion-engine` skill path, e.g. `~/.agents/skills/cinematic-motion-engine`, using Indonesian `id-ID-ArdiNeural`/`id-ID-GadisNeural` or English `en-US-AndrewNeural`) to synthesize `vo.mp3` with `-16 LUFS` mastering.
2. **Render Stage (`cinematic-motion-engine`)**:
   Scaffold/compile the split-screen GSPE stage (`node <cme-dir>/scripts/cme.mjs init ...` / `export`) embedding the verified UI screenshots/clips from step 3 below.
3. **Live UI Scene Capture (Playwright 1920×1080)**:
   - Launch Chromium at `1920×1080` with `recordVideo: { dir, size: { width: 1920, height: 1080 } }`.
   - Use these exact helpers so cursor movement, zoom spotlights, and Anti-Blank checks work reliably on Next.js + MQTT dashboards:
     ```js
     // 1. Anti-Blank Gate: wait for skeletons/loading text & non-zero canvas/svg
     async function waitForAppReady(page, timeoutMs = 15000) {
       await page.waitForFunction(() => {
         const txt = document.body.innerText || "";
         const loading = /Loading\.\.\.|Loading chart|Loading menu|Loading time/i.test(txt);
         const skeletons = document.querySelectorAll(".animate-pulse, [class*='skeleton']").length > 0;
         const canvases = [...document.querySelectorAll("canvas, svg")];
         const hasVisibleGraphic = canvases.length === 0 || canvases.some(el => {
           const r = el.getBoundingClientRect();
           return r.width > 20 && r.height > 20;
         });
         return !loading && !skeletons && hasVisibleGraphic;
       }, { timeout: timeoutMs });
       await page.waitForTimeout(800); // settle animations
     }

     // 2. Visible Cursor + Smooth Spotlight Zoom
     async function injectCursor(page) {
       await page.addStyleTag({ content: `
         #demo-cursor { position: fixed; width: 18px; height: 18px; border-radius: 50%;
           background: rgba(37, 99, 235, 0.85); border: 2px solid #fff;
           box-shadow: 0 2px 8px rgba(0,0,0,0.35); pointer-events: none;
           z-index: 999999; transform: translate(-50%, -50%); transition: left 0.35s ease, top 0.35s ease; }
         html { transition: transform 0.6s cubic-bezier(0.22, 1, 0.36, 1), transform-origin 0.6s ease; }
       `});
       await page.evaluate(() => {
         if (!document.getElementById("demo-cursor")) {
           const d = document.createElement("div"); d.id = "demo-cursor"; document.body.appendChild(d);
         }
       });
     }

     async function spotlight(page, locator, scale = 1.5, holdMs = 2200) {
       const box = await locator.boundingBox();
       if (!box) return;
       const cx = box.x + box.width / 2, cy = box.y + box.height / 2;
       await page.evaluate(([x, y, s]) => {
         const c = document.getElementById("demo-cursor");
         if (c) { c.style.left = x + "px"; c.style.top = y + "px"; }
         document.documentElement.style.transformOrigin = `${x}px ${y}px`;
         document.documentElement.style.transform = `scale(${s})`;
       }, [cx, cy, scale]);
       await page.waitForTimeout(holdMs);
       await page.evaluate(() => { document.documentElement.style.transform = "scale(1)"; });
       await page.waitForTimeout(500);
     }
     ```
4. **Final Assembly (`assemble_demo.sh`)**:
   Create `concat.txt`:
   ```text
   file 'intro.mp4'
   file 'scene-01-dashboard.mp4'
   file 'outro.mp4'
   ```
   Then run (resolving `<skill-dir>` from this skill's directory):
   ```bash
   bash <skill-dir>/scripts/assemble_demo.sh \
     --list concat.txt --out demo-out/demo-final.mp4 --vo vo.mp3 --bgm bgm.mp3
   ```
