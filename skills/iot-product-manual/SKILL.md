---
name: iot-product-manual
description: >
  Use when asked to create an official GSPE User Manual (UM-001) for any
  NexaBrick / GSPE IoT product app (e.g., smartrack, powermeter, fullapps,
  ptu), including product-focused analysis, seed/dummy-publisher setup,
  product-account login, per-page screenshots, Markdown, and GSPE PDF.
license: MIT
metadata:
  version: "1.0"
  standard: GSPE-UM-001
compatibility: Requires python3, Google Chrome/Chromium, and chrome-devtools MCP for live app screenshots.
---

# `iot-product-manual` — GSPE Official IoT User Manual (`UM-001`)

Generates official **PT Graha Sumber Prima Elektronik (GSPE)** User Manuals matching the `GSPE-<PRODUCT>-UM-001` standard (A4 Portrait, `#1b365c` navy, Times New Roman, GSPE cover & 3-column header, Lembar Pengesahan, live screenshots, and `.md` + `.pdf` output).

**Core principle:** Discuss target product & simulation options first, analyze only that product app deeply (menus, protocols, seeds, `dummy_publisher`, product-specific auth), run/login as that product's own user, capture live UI screenshots, and export `UM-001`.

**Revision Mode vs New Manual Gate (Per Product):**
- **New Manual (ALWAYS ask Kickoff Questions)**: If no manual exists yet for the requested `<product>` OR the user's prompt indicates creating a new/fresh manual (even if another product was documented earlier in the same session), **ALWAYS ask the Phase 1 Kickoff Questions** (Run Seed + variant?, Run `dummy_publisher` & Middleware?, Light/Dark Mode?, Language `id`/`en`/`dual`?) before running anything.
- **Revision Mode (Partial Updates)**: Only when a manual for `<product>` already exists AND the user's prompt clearly asks to revise/fix/update it, **do NOT re-run database seeds, `dummy_publisher`, or unrelated screenshots**. Edit only the requested `.md` sections or re-capture only the affected screenshots, then re-run `gspe_um_pdf.py`.

---

## Output Location & Naming

Save outputs inside the project's `docs/` or `documentation/` directory (prefer `docs/` if both or neither exist) under `<docs_dir>/<product>-user-manual/`:
- **Indonesian (`id`, default)**: `GSPE-<PRODUCT>-UM-001_User_Manual_<Product>.md` & `.pdf` (or `_ID` when Dual)
- **English (`en`)**: `GSPE-<PRODUCT>-UM-001_User_Manual_<Product>_EN.md` & `.pdf`
- **Dual (`id` + `en`)**: Generates **2 separate documents** sharing the same `assets/` screenshots:
  - `GSPE-<PRODUCT>-UM-001_User_Manual_<Product>_ID.{md,pdf}`
  - `GSPE-<PRODUCT>-UM-001_User_Manual_<Product>_EN.{md,pdf}`
- `assets/` — PNG screenshots (`01-login.png`, `02-dashboard-overview.png`, ...) embedded via `./assets/...`

---

## 4-Phase Workflow

| Phase | Goal | Mandatory Actions | Primary Tools |
|---|---|---|---|
| **1. Kickoff & Deep Analysis** | Confirm scope & analyze `apps/<product>/` | Discuss **target product app**, **run seed?**, **run `dummy_publisher`?**; inspect manifests, menus, protocols, all seeds, `dummy_publisher`, & product auth | Chat, `read_file`, `run_command` |
| **2. Prepare, Run & Capture** | Seed, simulate, login & screenshot | Run approved seed & `dummy_publisher` (`IsDaemon: true`); start web app; **login using product-specific account** (NOT `admin@gmail.com`); capture every active page/tab | `run_command`, `new_page`, `take_snapshot`, `take_screenshot` |
| **3. Author `UM-001` MD** | Write GSPE-standard manual | Include Lembar Kendali, RBAC, numbered bold-action steps, `Gambar X.Y` captions, LED/hardware & troubleshooting | `write_file` |
| **4. Export GSPE PDF** | Generate & verify `.pdf` | Verify `assets/*.png` exist & are embedded, then run `gspe_um_pdf.py` | `run_command` |

---

### Phase 1: Kickoff Discussion & Product-Focused Analysis
1. **Kickoff Questions (ask concisely before mutating/running anything; skip items the user already answered)**:
   - **Target Product App**: Which product app in `apps/<product>/` (e.g., `smartrack`, `powermeter`, `fullapps`, `ptu`)?
   - **Run Seed?**: Should database/menu/device seeds be executed before capturing (`ya/tidak`), and if multiple preset/3D-scene variants exist (e.g., `3dcontainer` scene v1 vs v2), which variant should be seeded?
   - **Run `dummy_publisher` & Product Middleware?**: Should `dummy_publisher` and the product's device middleware (`apps/<product>/middleware.manifest.py`) be started so the dashboard, device pollers, and protocol pages show live data during screenshots (`ya/tidak`)?
   - **UI Theme**: **Light Mode** or **Dark Mode** for screenshots? *(Default: Light Mode.)*
   - **Document Language**: **Indonesian (`id`)**, **English (`en`)**, or **Dual (`id` + `en`, generates 2 separate `.md` + `.pdf` files)**? *(Default: `id`.)*
2. **Product-Focused Inspection** *(focus strictly on `apps/<product>/`)*:
   - **Menus & Modules**: Read `product.manifest.ts` (`productModules`, `productExcludedRoutes`), `scripts/presets/<product>-preset.js` (or `seed-menu.js`), `templates/dashboard-templates/*.json`, and `app/**/page.tsx` to list all active sidebar menus and dashboard tabs.
   - **Module Docs (`MODULE.md`)**: For each active module in `productModules` (and `@nexabrick/module-*` in `package.json`), read `packages/module-<name>/MODULE.md` (plus `documentation/MODULE_CATALOG.md` or `WIDGET_AND_MODULE_CATALOG.md` if needed) so every feature and widget description is accurate and never guessed.
   - **Protocols**: Read `product.manifest.ts` (`productDeviceInternalPollers`), `middleware.manifest.py`, `protocol.json`, `snmp-config.seed.json`, and `*.mib` to map supported protocols for this product.
   - **All Available Seeds**: Inspect `package.json` (`db:seed`), `seed.js`, and all `scripts/seed*.js` inside `apps/<product>/` to see what data, devices, alarms, logging configs, and presets are seeded.
   - **How to Run or Build `dummy_publisher`**:
     - If `apps/<product>/dummy_publisher.py` (or `deploy/dummy-telemetry.py`) exists: read it along with `.env` / `.env.example` to identify CLI flags, MQTT broker host/port, and startup command.
     - **If no dummy publisher exists yet** and simulation is requested: read `documentation/development/DUMMY_SIMULATION_GUIDE.md` plus `apps/<product>/scripts/seed-devices*.js`, `installed_devices_*.json`, `templates/dashboard-templates/*.json`, `scripts/seed-logging-configs.js`, and `scripts/seed-mqtt-config.js`, then create `apps/<product>/dummy_publisher.py` whose MQTT topics and JSON payload keys match what the dashboard widgets and logging configs consume.
   - **Product-Specific User Auth**: Extract the product's own user account from `apps/<product>/seed.js` / `profile.js` (e.g., `fullapps@gmail.com`, `ptu@gmail.com`, `powermeter@gmail.com`, `smartrack@gmail.com`). **NEVER use generic `admin@gmail.com`** when a product-specific account exists.

### Phase 2: Prepare Environment, Login & Capture Live Screenshots
1. **Optional Seed, Middleware & Simulation** *(only if user approved in Phase 1)*:
   - Run the product's seed command (e.g., `pnpm --filter @nexabrick/app-<product> db:seed` or `node seed.js`).
   - Start the product-specific middleware (`python3 -u apps/<product>/middleware.manifest.py`) as a daemon (`IsDaemon: true`) so poller/protocol/device pages reflect the exact product (`<product>`).
   - Start `dummy_publisher.py` (existing or newly created) as a daemon (`IsDaemon: true`) using the exact command/env from Phase 1.
2. **Start Web App**: If not already running on the port in `apps/<product>/package.json` / `.env`, start it via `run_command` (`IsDaemon: true`) and wait until ready. Stop all daemons we started once done.
3. **Login, Set Theme & Capture Precision Screenshots via `chrome-devtools` MCP**:
   - Set a consistent desktop viewport (`resize_page` to `1440 × 900`) before capturing so sidebars, tables, and charts render without squished or collapsed layouts.
   - Open `/login` using `navigate_page` on the existing page (avoid opening duplicate `about:blank` tabs), apply the requested **Light Mode** or **Dark Mode** (via topbar theme toggle or app theme setting), wait for full render, and capture `01-login.png`.
   - Log in with the **product-specific account** found in `apps/<product>/seed.js` / `profile.js` (pause and ask the user if 2FA/CAPTCHA appears or if no product account exists).
   - Inspect sidebar & tabs (`take_snapshot`), verify the requested Light/Dark theme persists after login, then visit each active page and dashboard tab:
     - **Wait for full hydration & data render before every screenshot**: After navigating or switching tabs, run `evaluate_script` / `wait_for` until `"Loading..."`, `"Loading chart..."`, `"Loading menu..."`, `"Loading time..."`, and skeleton placeholders (`animate-pulse`) disappear AND any `<canvas>` / `<svg>` chart or 3D scene has non-zero bounding box and has rendered.
     - **Reject error & loading captures immediately**: Check `take_snapshot` before calling `take_screenshot`. If the page shows **`Access Denied`**, **`You don't have permission`**, **`404`**, **`Not Found`**, or **`500`**, **do NOT save a screenshot**—skip that restricted/excluded route cleanly.
     - **Mandatory visual inspection (`read_file`)**: Open **every** saved PNG in `<docs_dir>/<product>-user-manual/assets/` with `read_file` before leaving Phase 2. If any image still shows a loading spinner, `"Loading chart..."`, skeleton boxes, or a blank 3D/chart area, wait longer and re-capture it (never keep a loading/blank PNG).
4. **Cleanup After Capture**: Once all screenshots are verified, **close all opened browser tabs** (`close_page` / `list_pages`) and stop any daemon processes (`web app`, `middleware`, `dummy_publisher`) that we started.

### Phase 3: Author `UM-001` Markdown
Follow [references/um-structure.md](./references/um-structure.md) strictly:
- Include YAML frontmatter (`lang`, `product`, `title`, `subtitle`, `doc_no`, `revision`, `date`, `author`). Set `lang: id` or `lang: en` to match the document language.
- If **Dual (`id` + `en`)** was chosen, write both `_ID.md` and `_EN.md` sharing the same `./assets/*.png` screenshots.
- Start with **LEMBAR KENDALI DOKUMEN & PENGESAHAN** (or **DOCUMENT CONTROL & APPROVAL** in English), followed by `<!-- pagebreak -->`.
- Write in formal technical Indonesian or English with `# BAB 1. ...` / `# CHAPTER 1. ...` (ALL CAPS), `## X.Y ... (<route>)`, numbered steps with **bold action phrases**, framed `Gambar X.Y` / `Figure X.Y` captions, and **no long raw code blocks**.

### Phase 4: Export & Verify GSPE PDF
Confirm every PNG in `assets/` was visually verified with `read_file` (zero loading/skeleton/Access-Denied/404 images) and is referenced in the `.md`, then run (via `python3`, never bare path; resolve `<skill-dir>` from this `SKILL.md`'s parent directory):

```bash
python3 <skill-dir>/scripts/gspe_um_pdf.py <path/to/GSPE-<PRODUCT>-UM-001_User_Manual_<Product>.md>
```

Confirm both `.md` and `.pdf` exist and are non-empty.

---

## Rationalizations & Red Flags

| Excuse | Reality |
|---|---|
| *"Use `admin@gmail.com` to login quickly"* | Always use the product's own seeded account (`<product>@gmail.com`) so menus and branding match that product. |
| *"Skip asking about seed and `dummy_publisher`"* | Running seeds or publishers mutates DB/MQTT state. Always confirm with the user in Phase 1 first. |
| *"Skip starting the local server / screenshots"* | User Manuals without live UI screenshots fail the GSPE standard. Always capture each active tab/page. |
| *"Include API endpoints & JSON schemas"* | Protocol specs belong in `iot-product-protocol`, not `UM-001`. Keep `UM-001` focused on UI operations. |
