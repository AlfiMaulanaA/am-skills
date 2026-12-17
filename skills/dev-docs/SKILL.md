---
name: dev-docs
description: >
  Use when asked to generate complete software documentation for a single
  feature or an entire system, including live app screenshots, flow
  diagrams, API specs, schemas, Markdown, and PDF output.
license: MIT
metadata:
  version: "1.0"
compatibility: Requires python3 and Google Chrome/Chromium for PDF export; uses chrome-devtools MCP when capturing live app screenshots and network APIs.
---

# `dev-docs` — Automated Feature & System Documentation

Generates complete, human-readable software documentation (**Markdown + PDF + real screenshots + Mermaid flows + API & schema specs**) saved directly into the project's root `docs/` or `documentation/` directory.

**Core principle:** Ground every diagram, API, schema, and screenshot in real code and live runtime observation—never guess behavior or stop at `.md` only.

---

## Output Location Convention

1. Check the project root for an existing `docs/` or `documentation/` directory. Use whichever exists; if neither exists, create `docs/`.
2. Create a dedicated subfolder per scope:
   - Single feature: `<docs_dir>/<feature-slug>/` (e.g., `docs/checkout/` or `docs/feature-a/`)
   - Full system: `<docs_dir>/system-overview/`
3. Place all outputs inside that subfolder:
   - `<scope-slug>.md` — Main documentation file
   - `<scope-slug>.pdf` — Generated PDF (mandatory)
   - `assets/` — Captured PNG screenshots referenced via relative paths (`./assets/...`)

---

## 4-Phase Workflow

| Phase | Goal | Mandatory Actions | Primary Tools |
|---|---|---|---|
| **1. Scope & Sources** | Identify scope & inputs | Determine **1 Feature** vs **Full System**, repo path, and running URL (if any) | Chat / `rg` / `find` |
| **2. Gather Evidence** | Inspect code + live app | Read source/schemas/routes; start/open app, **autonomously visit key pages/features**, capture screenshots to `assets/` & live APIs | `read_file`, `new_page`, `take_screenshot`, `list_network_requests` |
| **3. Author Markdown** | Write complete `.md` | Include Overview, Mermaid Flows, **embedded `./assets/*.png` per page/feature**, API Reference, and Schemas | `write_file` |
| **4. Export & Verify PDF** | Build `.pdf` from `.md` | **Verify `assets/*.png` exist & are embedded**, then run `md_to_pdf.py` | `run_command` |

---

### Phase 1: Determine Scope, Audience & Sources
- **Scope**: Decide whether this is **Single Feature** or **Full System**.
- **Audience Mode**:
  - **Developer Docs (Default)**: Technical architecture, Mermaid flows, UI screenshots, API specs, and data/DB schemas.
  - **User Manual** (when requested): Clear, non-technical step-by-step usage guide with UI screenshots and troubleshooting/FAQ—omit internal API/DB schemas unless requested.
- **Running App**: If a URL is already running, use it. If the app is local and not running yet, inspect `package.json`, `pyproject.toml`, `docker-compose.yml`, or `README.md` to start the dev server in the background (`IsDaemon: true`), wait until the port responds, and stop the daemon when documentation is complete.
- **Auth / Special User**: Before opening/navigating a web app that may require login or specific roles (e.g., admin vs member), ask concisely once whether there is a **specific user account / auth credential** to use (skip if credentials were already provided or the app is clearly public).

### Phase 2: Gather Real Evidence (Code + Live Browser)
1. **Codebase Inspection**: Read entry points, routes, controllers/handlers, database models/migrations, validation schemas, and `.env.example` / config files.
2. **Live App Inspection & Autonomous Screenshot Capture (`chrome-devtools` MCP)** *(MANDATORY whenever a URL or runnable web UI exists)*:
   - Open the URL (`new_page` / `navigate_page`).
   - If login is required: use test/demo credentials provided by the user (or ask concisely if missing); **STOP** and ask the user if SSO, 2FA, or CAPTCHA appears.
   - **Autonomously discover & capture every key page/feature**: Inspect the router/navigation/sidebar (`take_snapshot`) and visit each relevant screen (e.g., Login, Dashboard, and each highlighted feature or workflow step). Save **at least 1 PNG screenshot per page/step** directly into `<docs_dir>/<scope-slug>/assets/` (`take_screenshot` with `filePath`, using `fullPage: false` for focused viewports or `fullPage: true` for long dashboards).
   - For Developer Docs, also capture live API requests (`list_network_requests`, `get_network_request`), redacting any tokens/passwords (`Bearer <TOKEN>`).
   - *Only skip screenshots if the project has no web UI (e.g., pure CLI/library) or the user explicitly declines login/startup—and state the reason clearly.*

### Phase 3: Author Complete Markdown
Write `<docs_dir>/<scope-slug>/<scope-slug>.md` using [references/doc-template.md](./references/doc-template.md):
- **Developer Docs**: Overview, Detailed Mermaid Flows, Visual Walkthrough (`./assets/*.png`), API Documentation, and Data & Schema Reference.
- **User Manual**: Introduction & Prerequisites, Step-by-Step Guide with annotated screenshots (`./assets/*.png`), Tips/Common Errors, and FAQ.

Keep explanations clear, direct, and free of filler prose.

### Phase 4: Generate & Verify PDF
Before running the PDF converter, **verify the asset gate**:
- If the project has a web UI, confirm `<docs_dir>/<scope-slug>/assets/*.png` is non-empty and every screenshot is embedded in `<scope-slug>.md` with `![Caption](./assets/filename.png)`.

Convert the Markdown file to a styled PDF (with cover page, custom header/footer, and no Chrome `file://` URLs) using the bundled script (run via `python3`, never bare path):

```bash
python3 ~/.gemini/config/plugins/am-skills/skills/dev-docs/scripts/md_to_pdf.py <docs_dir>/<scope-slug>/<scope-slug>.md \
  --subtitle "Feature Technical Documentation" \
  --author "<Author/Team>" \
  --version "v1.0" \
  --header "<Project / Feature Header>" \
  --footer "<Company / Team Footer>"
```

*(You can also set `title`, `subtitle`, `author`, `version`, `header`, `footer`, or `cover: false` in YAML frontmatter at the top of the `.md` file.)*

*(If running from the `am-skills` repo directly, `python3 skills/dev-docs/scripts/md_to_pdf.py ...` also works.)*

Verify that `<scope-slug>.md`, `<scope-slug>.pdf` (non-empty), and `assets/` screenshots are all present.

---

## Rationalizations & Red Flags

| Excuse | Reality |
|---|---|
| *"User didn't mention PDF, so `.md` is enough"* | This skill ALWAYS outputs both `.md` and `.pdf`. Run `md_to_pdf.py`. |
| *"Reading code is faster than opening `localhost:3000`"* | Static code misses real UI appearance and runtime payloads. Open/start the app and capture real screenshots + network calls whenever a web UI exists. |
| *"User didn't specify which pages to screenshot"* | Explore the navigation menu, sidebar, and router files yourself to capture every key page and highlighted feature. |
| *"I can describe the UI in text without screenshots"* | Text-only docs fail the skill contract when a web UI is runnable. Capture at least 1 screenshot per page/step in `assets/`. |
| *"Save screenshots to `/tmp` or artifact dir"* | Relative `./assets/` inside `<docs_dir>/<scope-slug>/` keeps `.md` and `.pdf` portable in the repo. |
| *"Skip API/schema sections because it's a UI feature"* | Document the backing endpoints, state models, or client-side schemas that power the UI. |
