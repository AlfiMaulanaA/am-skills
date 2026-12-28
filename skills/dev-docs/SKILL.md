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
- **New Doc (Ask concise kickoff)**: If no doc exists yet for the requested scope OR the user asks for fresh docs, ask only undecided items:
  - **Document Type(s)** (single or multiple from the 7 types): `system-overview`, `feature-<slug>`, `user-manual`, `api-reference`, `deployment-guide`, `database-schema`, `release-notes`
  - **Document Language**: `id` / `en` / `dual`
  - **UI Theme**: `light` / `dark` (only if a selected type captures web screenshots)
  - **Special Auth Credentials**: only if login/roles exist and weren't provided
- **Revision Mode**: When revising an existing doc, **do NOT re-run full setup or re-capture unrelated screenshots**—edit only the requested sections/images and re-export the PDF.

---

## Output Location & Naming Convention

1. Check the project root for an existing `docs/` or `documentation/` directory (prefer existing; create `docs/` if neither exists).
2. Create a dedicated subfolder `<docs_dir>/<app-name>/` (or `<docs_dir>/<feature-slug>/` when documenting a standalone single feature). When generating **multiple types** in one run, place all `.md`/`.pdf` files in `<docs_dir>/<app-name>/` sharing one `./assets/` folder.
3. **File Naming Format**: `<doc-type>_<app-name>_<YYYY-MM-DD>` (lowercase slug, underscore-separated; e.g., `system-overview_docms_2026-12-23.pdf`, `api-reference_docms_2026-12-23.pdf`):
   - **Single language**: `<doc-type>_<app-name>_<YYYY-MM-DD>.md` & `.pdf` (append `_ID` or `_EN` before the extension when needed)
   - **Dual (`id` + `en`)**: `<doc-type>_<app-name>_<YYYY-MM-DD>_ID.{md,pdf}` and `<doc-type>_<app-name>_<YYYY-MM-DD>_EN.{md,pdf}` sharing `./assets/`
   - `assets/` — Captured PNG screenshots referenced via relative paths (`./assets/...`)

---

## 4-Phase Workflow

| Phase | Goal | Mandatory Actions | Primary Tools |
|---|---|---|---|
| **1. Scope & Kickoff** | Confirm type(s) & inputs | Select 1 or more of the **7 `doc_type`s**, language (`id`/`en`/`dual`), UI theme (if UI track), & auth | Chat, `read_file`, `run_command` |
| **2. Gather Evidence** | Collect type-appropriate evidence | Follow **Track A / B / C** per selected `doc_type` (reuse shared evidence across multi-type runs); verify PNGs & redact secrets | `read_file`, `run_command`, `navigate_page`, `take_screenshot`, `list_network_requests`, `close_page` |
| **3. Author Markdown** | Write complete `.md`(s) | Use each type's section template in `references/doc-template.md`; compact Mermaid, full API/Schema tables | `write_file` |
| **4. Export & Verify PDF** | Build & inspect `.pdf`(s) | Confirm every `assets/*.png` was checked via `read_file`, run `md_to_pdf.py`, and visually inspect each `.pdf` via `read_file` | `run_command`, `read_file` |

---

### Phase 1: Determine Scope, Types & Sources
- **Document Type(s)**: If the user did not specify a type, present the 7 types (`system-overview`, `feature-<slug>`, `user-manual`, `api-reference`, `deployment-guide`, `database-schema`, `release-notes`) and allow picking one or multiple.
- **Running App** *(Track A, or Track B if live API capture is needed)*: If a URL is already running, use it. If local and not running yet, inspect `package.json`, `pyproject.toml`, `docker-compose.yml`, or `README.md` to start the dev server (`IsDaemon: true`), wait until ready, and stop the daemon when finished.
- **Auth / Theme / Language**: Ask concisely once if special login credentials, Light/Dark theme (Track A only), or language (`id`/`en`/`dual`) are undecided. Skip anything already answered.

### Phase 2: Gather Real Evidence (By Document Type Track)

When multiple types are selected, gather shared codebase/browser evidence **once** and reuse it across all outputs.
- **Brand, Theme & Org Detection (Never Hardcode GSPE)**: Inspect `package.json`, `README.md`, `globals.css` / `tailwind.config.*`, or live computed styles to detect the target app's **actual project/organization name** (for `author`/`header`/`footer`), **UI mode** (`theme: light` or `dark`), and **primary brand accent color** (`accent: "#<hex>"` or preset). Only use GSPE branding if the target repository is actually a GSPE project.

| Track | Document Types | Mandatory Sources & Actions |
|---|---|---|
| **Track A: Code + Live Browser** | `system-overview`, `feature-<slug>`, `user-manual` | Inspect routes/UI/models/configs + open live web UI (`chrome-devtools` MCP) at `1440×900`, apply Light/Dark theme, pass Anti-Blank/Anti-Error gate, visually verify every PNG in `assets/` via `read_file`. *(Omit internal API/DB details in `user-manual`.)* |
| **Track B: Code + Optional Live API** | `api-reference` | Inspect all route handlers, controllers, middleware, OpenAPI/Swagger, and request/response validators. If app is running, capture live network payloads (`list_network_requests`, `get_network_request`) and **redact all secrets** (`Bearer <TOKEN>`). Browser screenshots not required. |
| **Track C: Code / Infra / Git Only** | `database-schema`, `deployment-guide`, `release-notes` | **No browser needed.** `database-schema`: read Prisma/SQL/ORM models, migrations, indexes, enums. `deployment-guide`: read `Dockerfile`, `docker-compose*`, `.env.example`, CI/CD workflows, backup scripts. `release-notes`: read `git log`, tags, `CHANGELOG.md`, and migration diffs. |

For Track A live browser inspection (`chrome-devtools` MCP):
- Use `navigate_page` on the existing page (avoid duplicate `about:blank` tabs); **STOP** and ask the user if SSO, 2FA, or CAPTCHA appears.
- **Anti-Blank & Anti-Error Gate**: Wait (`evaluate_script` / `wait_for`) until `"Loading..."`, spinners, and skeleton placeholders disappear and `<canvas>`/`<svg>` elements render. **Never save `404`, `403`, `Unauthorized`, or `500` error pages.**
- **Cleanup**: Close opened browser tabs (`close_page`) and stop any dev server daemon we started.

### Phase 3: Author Complete Markdown
Write `<docs_dir>/<scope-slug>/<doc-type>_<app-name>_<YYYY-MM-DD>.md` using [references/doc-template.md](./references/doc-template.md) (include `lang: id|en`, `doc_type`, `app_name`, `date`, `title`, `subtitle`, `author`, `version`, `header`, `footer`, `theme: light|dark`, `accent: "#<hex>"`, `toc: true`, and optional `logo` in YAML frontmatter).
- **Mermaid Diagram Sizing**: Prefer `flowchart LR` or split large workflows into focused diagrams (< 10–12 nodes each) so diagrams never overflow or clip on A4 pages.
- **API Reference Completeness**: List **every** endpoint/method in its own dedicated row (never merge multiple routes like `/api/packs, /api/codes, /api/templates` into a single row) and include concrete **Request Body** and **Response (`200 OK`)** JSON examples (with secrets redacted) for core endpoints.
- **Data & Schema Completeness**: Include explicit column **Type** and **Constraints** in database model tables, plus a **Payload / Config Schema** section.
- **Closing Section**: End the document with a **Document Control & Revision History** section (version, date, author, summary of changes, and maintainer contact) so the final page concludes cleanly.
- **Fenced Code Blocks**: Place ` ```json ` / ` ```bash ` blocks unindented at column 0 (or cleanly indented) and never leave raw backtick artifacts.

### Phase 4: Generate & Verify PDF
Confirm every PNG in `assets/` was visually verified with `read_file` and embedded in `.md`, then run via `python3` (never bare path; resolve `<skill-dir>` from this `SKILL.md`'s parent directory):

```bash
python3 <skill-dir>/scripts/md_to_pdf.py <docs_dir>/<scope-slug>/<doc-type>_<app-name>_<YYYY-MM-DD>.md
```

`md_to_pdf.py` automatically generates a **Cover Page** followed by a dedicated **1-page Table of Contents (Daftar Isi)** (`toc: true` default; use `--no-toc` to disable).

Verify both `.md` and `.pdf` exist and are non-empty, then **open the generated `.pdf` with `read_file` (`DocumentOptions`)** to visually confirm there are no blank pages, cut-off Mermaid diagrams, or broken code blocks before finishing.

---

## Rationalizations & Red Flags

| Excuse | Reality |
|---|---|
| *"User didn't mention PDF, so `.md` is enough"* | `dev-docs` ALWAYS outputs both `.md` and `.pdf`. Run `md_to_pdf.py`. |
| *"Reading code is faster than opening `localhost:3000`"* | Static code misses real UI appearance and runtime payloads. Open/start the app whenever a web UI exists. |
| *"Save screenshots to `/tmp` or artifact dir"* | Relative `./assets/` inside `<docs_dir>/<scope-slug>/` keeps `.md` and `.pdf` portable in the repo. |
| *"Skip `read_file` on screenshots to save turns"* | Skeleton/loading or `404`/`403` screenshots slip through without `read_file` inspection. Check every PNG. |
| *"Skip `read_file` on the final `.pdf`"* | Cut-off Mermaid diagrams, blank pages, or broken code fences only show up when you visually inspect the rendered PDF. |
