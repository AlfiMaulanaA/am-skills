---
name: dev-docs
description: >
  Use when asked to generate complete software documentation for a single
  feature or an entire system, including live app screenshots, flow
  diagrams, API specs, schemas, Markdown, and PDF output.
license: MIT
metadata:
  version: "1.1"
  scope: general-software
compatibility: Requires python3 and Google Chrome/Chromium for PDF export; uses chrome-devtools MCP when capturing live app screenshots and network APIs.
---

# `dev-docs` — Automated Feature & System Documentation

Generates complete, human-readable documentation (**Markdown + PDF + verified screenshots + Mermaid flows + API & schema specs**) for **any software project**, saved directly into the project's root `docs/` or `documentation/` directory.

**Core principle:** Ground every diagram, API, schema, and screenshot in real code and live runtime observation—never guess behavior, never ship blank/error screenshots, and never stop at `.md` only.

**New Doc vs Revision Gate:**
- **New Doc (Ask concise kickoff)**: If no doc exists yet for the requested scope OR the user asks for fresh docs, ask only undecided items: **Document Language** (`id` / `en` / `dual`), **UI Theme** (`light` / `dark`, if capturing web screenshots), and **Special Auth Credentials** (only if login/roles exist and weren't provided).
- **Revision Mode**: When revising an existing doc, **do NOT re-run full setup or re-capture unrelated screenshots**—edit only the requested sections/images and re-export the PDF.

---

## Output Location Convention

1. Check the project root for an existing `docs/` or `documentation/` directory (prefer existing; create `docs/` if neither exists).
2. Create a dedicated subfolder `<docs_dir>/<scope-slug>/` (e.g., `docs/checkout/` or `docs/system-overview/`):
   - **Single language**: `<scope-slug>.md` & `<scope-slug>.pdf` (with `_EN` or `_ID` suffix when needed)
   - **Dual (`id` + `en`)**: `<scope-slug>_ID.{md,pdf}` and `<scope-slug>_EN.{md,pdf}` sharing `./assets/`
   - `assets/` — Captured PNG screenshots referenced via relative paths (`./assets/...`)

---

## 4-Phase Workflow

| Phase | Goal | Mandatory Actions | Primary Tools |
|---|---|---|---|
| **1. Scope & Kickoff** | Confirm scope & inputs | Determine **1 Feature** vs **Full System**, **Dev Docs** vs **User Manual**, language (`id`/`en`/`dual`), UI theme, & auth | Chat, `read_file`, `run_command` |
| **2. Gather Evidence** | Inspect code + live app | Read source/schemas/routes; start/open app, **visit key pages/features**, wait for full render, capture & visually verify PNGs + live APIs, then close tabs | `read_file`, `navigate_page`, `take_screenshot`, `list_network_requests`, `close_page` |
| **3. Author Markdown** | Write complete `.md` | Include Overview, Mermaid Flows, **verified `./assets/*.png`**, API Reference (secrets redacted), & Schemas | `write_file` |
| **4. Export & Verify PDF** | Build `.pdf` from `.md` | Confirm every `assets/*.png` was checked via `read_file` & embedded, then run `md_to_pdf.py` | `run_command` |

---

### Phase 1: Determine Scope, Audience & Sources
- **Scope & Mode**: Decide **Single Feature** vs **Full System**, and **Developer Docs (Default)** vs **User Manual** (clear non-technical step-by-step guide + FAQ; omit internal API/DB schemas unless requested).
- **Running App**: If a URL is already running, use it. If local and not running yet, inspect `package.json`, `pyproject.toml`, `docker-compose.yml`, or `README.md` to start the dev server (`IsDaemon: true`), wait until ready, and stop the daemon when finished.
- **Auth / Theme / Language**: Ask concisely once if special login credentials, Light/Dark theme, or language (`id`/`en`/`dual`) are undecided. Skip anything already answered.

### Phase 2: Gather Real Evidence (Code + Live Browser)
1. **Codebase Inspection**: Read entry points, routes, controllers/handlers, database models/migrations, validation schemas, and `.env.example` / config files.
2. **Live App Inspection (`chrome-devtools` MCP)** *(MANDATORY whenever a URL or runnable web UI exists)*:
   - Set a consistent desktop viewport (`resize_page` to `1440 × 900`). Open the URL using `navigate_page` on the existing page (avoid duplicate `about:blank` tabs).
   - If login is required: use provided credentials; **STOP** and ask the user if SSO, 2FA, or CAPTCHA appears. Apply requested Light/Dark mode.
   - **Autonomously discover & capture key pages/features**: Inspect navigation/sidebar/router (`take_snapshot`) and visit every relevant page/step.
   - **Anti-Blank & Anti-Error Gate**: Before every `take_screenshot`, wait (`evaluate_script` / `wait_for`) until `"Loading..."`, spinners, and skeleton placeholders disappear and `<canvas>`/`<svg>` elements render. **Never save `404`, `403 / Access Denied`, `Unauthorized`, or `500` error pages.**
   - **Mandatory Visual Check (`read_file`)**: Open **every** saved PNG in `assets/` with `read_file` to confirm it is crisp and non-blank before proceeding.
   - For Developer Docs, capture live API requests (`list_network_requests`, `get_network_request`) and **redact all tokens/passwords/keys** (`Bearer <TOKEN>`).
   - **Cleanup**: Close opened browser tabs (`close_page`) and stop any dev server daemon we started.

### Phase 3: Author Complete Markdown
Write `<docs_dir>/<scope-slug>/<scope-slug>.md` using [references/doc-template.md](./references/doc-template.md) (include `lang: id|en`, `title`, `subtitle`, `author`, `version`, `header`, `footer`, and optional `logo` in YAML frontmatter).

### Phase 4: Generate & Verify PDF
Confirm every PNG in `assets/` was visually verified with `read_file` and embedded in `.md`, then run via `python3` (never bare path):

```bash
python3 ~/.gemini/config/plugins/am-skills/skills/dev-docs/scripts/md_to_pdf.py <docs_dir>/<scope-slug>/<scope-slug>.md
```

Verify both `.md` and `.pdf` exist and are non-empty.

---

## Rationalizations & Red Flags

| Excuse | Reality |
|---|---|
| *"User didn't mention PDF, so `.md` is enough"* | `dev-docs` ALWAYS outputs both `.md` and `.pdf`. Run `md_to_pdf.py`. |
| *"Reading code is faster than opening `localhost:3000`"* | Static code misses real UI appearance and runtime payloads. Open/start the app whenever a web UI exists. |
| *"Save screenshots to `/tmp` or artifact dir"* | Relative `./assets/` inside `<docs_dir>/<scope-slug>/` keeps `.md` and `.pdf` portable in the repo. |
| *"Skip `read_file` on screenshots to save turns"* | Skeleton/loading or `404`/`403` screenshots slip through without `read_file` inspection. Check every PNG. |
