# `software-video-demo` — Custom Motion-Graphics & Playwright Reference

## 1. Recommended 7-Scene Storyboard (General Software / SaaS)

| # | Scene Type | Motion / Visual Treatment | Purpose |
|---|---|---|---|
| 1 | **Intro Opener** *(Remotion / CME)* | Kinetic title + 3 animated cyan/blue pill badges + grid stage | Hook & value proposition (5–7s) |
| 2 | **Architecture / Workflow Explainer** *(Custom Motion)* | Animated nodes + flowing connection arrows + step badges | Explain *how the system works* before UI (8–12s) |
| 3 | **Dashboard & KPIs** *(30/70 Staged UI)* | Floating 1080p UI card + left kinetic headline + spotlight zoom | Show live metrics & navigation (12–15s) |
| 4 | **Core Creation / Action Flow** *(30/70 Staged UI)* | Cursor movement + click ripple + form/upload spotlight | Show primary user action (15–20s) |
| 5 | **Search / Analytics / Approval** *(30/70 Staged UI)* | Smooth scroll + filter highlight + kinetic callout pill | Show speed, governance, or insights (12–15s) |
| 6 | **Security / Audit / Admin** *(30/70 Staged UI or Motion)* | Animated callout cards + audit log/RBAC spotlight | Highlight reliability & compliance (10–14s) |
| 7 | **Outro Summary** *(Remotion / CME)* | 3 animated takeaway cards + app branding + CTA | Clean, memorable ending (6–8s) |

---

## 2. Generating Custom Motion-Graphics Scenes (`cinematic-motion-engine` / Remotion)

Use `cinematic-motion-engine` (`~/.agents/skills/cinematic-motion-engine/scripts/cme.mjs`) or a dedicated Remotion composition to render custom 1080p motion scenes (never plain static HTML):

```bash
# 1. Scaffold an animated opener / explainer project
node ~/.agents/skills/cinematic-motion-engine/scripts/cme.mjs init ./demo-build/motion-stage \
  --mode=opener --style=bento-saas-pro --ratio=16x9

# 2. Synthesize natural anti-AI Edge-TTS voiceover (-16 LUFS mastered)
node ~/.agents/skills/cinematic-motion-engine/scripts/cme.mjs vo \
  --voice id-ID-ArdiNeural --text "..." --out ./demo-build/audio/01_intro.mp3

# 3. Audit & export 1080p motion scene
node ~/.agents/skills/cinematic-motion-engine/scripts/cme.mjs audit ./demo-build/motion-stage/index.html --strict
node ~/.agents/skills/cinematic-motion-engine/scripts/cme.mjs export ./demo-build/motion-stage/index.html \
  ./demo-build/clips/01_intro.mp4 --fps=30 --ratio=16x9
```

When building custom **Animated Architecture / Workflow Explainer** scenes:
- Animate SVG paths (`stroke-dashoffset` flow arrows), staggered node entrances, and pulsing status indicators synced to voiceover beats.
- Use a dark tech stage (`#07111f` or `#0f172a`) with subtle blueprint grid or light clean SaaS bento cards (`#f8fafc` + `#2563eb` accent) matching the user's chosen theme.

---

## 3. Playwright 1080p Capture Helpers (Anti-Blank + Spotlight Zoom)

```js
// 1. Anti-Blank Gate: wait until skeletons, spinners & loading text clear
export async function waitForAppReady(page, timeoutMs = 15000) {
  await page.waitForLoadState("networkidle");
  await page.waitForFunction(() => {
    const txt = document.body.innerText || "";
    const loading = /Loading\.\.\.|Loading chart|Memuat\.\.\./i.test(txt);
    const skeletons = document.querySelectorAll(".animate-pulse, [class*='skeleton']").length > 0;
    const graphics = [...document.querySelectorAll("canvas, svg")];
    const readyGraphics = graphics.length === 0 || graphics.some(el => {
      const r = el.getBoundingClientRect();
      return r.width > 20 && r.height > 20;
    });
    return !loading && !skeletons && readyGraphics && txt.trim().length > 20;
  }, { timeout: timeoutMs });
  await page.waitForTimeout(600);
}

// 2. On-Screen Page/Step Badge (e.g., "01 · Login", "02 · Dashboard")
export async function setPageBadge(page, stepLabel) {
  await page.addStyleTag({ content: `
    #demo-badge {
      position: fixed; top: 24px; left: 28px; z-index: 999998;
      padding: 8px 16px; border-radius: 999px;
      background: rgba(15, 23, 42, 0.86); color: #f8fafc;
      border: 1px solid rgba(148, 163, 184, 0.3);
      backdrop-filter: blur(8px);
      font-family: "Inter", sans-serif; font-size: 14px; font-weight: 600;
      letter-spacing: 0.02em; pointer-events: none;
      box-shadow: 0 8px 24px rgba(0,0,0,0.25);
    }
  `});
  await page.evaluate((label) => {
    let b = document.getElementById("demo-badge");
    if (!b) { b = document.createElement("div"); b.id = "demo-badge"; document.body.appendChild(b); }
    b.textContent = label;
  }, stepLabel);
}

// 3. Visible Cursor + Smooth Spotlight Zoom
export async function injectCursor(page) {
  await page.addStyleTag({ content: `
    #demo-cursor {
      position: fixed; width: 18px; height: 18px; border-radius: 50%;
      background: rgba(37, 99, 235, 0.85); border: 2px solid #fff;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.35); pointer-events: none;
      z-index: 999999; transform: translate(-50%, -50%);
      transition: left 0.35s ease, top 0.35s ease;
    }
  `});
  await page.evaluate(() => {
    if (!document.getElementById("demo-cursor")) {
      const d = document.createElement("div");
      d.id = "demo-cursor";
      document.body.appendChild(d);
    }
  });
}

export async function spotlight(page, locator, scale = 1.45, holdMs = 2000) {
  const box = await locator.boundingBox();
  if (!box) return;
  const cx = box.x + box.width / 2;
  const cy = box.y + box.height / 2;
  await page.evaluate(([x, y, s]) => {
    const c = document.getElementById("demo-cursor");
    if (c) { c.style.left = `${x}px`; c.style.top = `${y}px`; }
    document.documentElement.style.transition = "transform 0.55s cubic-bezier(0.22, 1, 0.36, 1)";
    document.documentElement.style.transformOrigin = `${x}px ${y}px`;
    document.documentElement.style.transform = `scale(${s})`;
  }, [cx, cy, scale]);
  await page.waitForTimeout(holdMs);
  await page.evaluate(() => { document.documentElement.style.transform = "scale(1)"; });
  await page.waitForTimeout(450);
}
```
