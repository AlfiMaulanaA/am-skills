# `dev-docs` (`/am-skills:dev-docs`)

Automated documentation generator for **any software feature or full system**. Combines source code inspection with live browser capture (`chrome-devtools` MCP) to produce structured **Markdown + PDF** documentation complete with **verified UI screenshots, Mermaid flow diagrams, redacted API specs, and data schemas**.

---

## Features

- **7 Document Types (Single or Multi-Type Run)**: Supports `system-overview`, `feature-<slug>`, `user-manual`, `api-reference`, `deployment-guide`, `database-schema`, and `release-notes` — each with its own evidence track (Code+Browser, Code+API, or Code/Infra/Git-only). If unspecified, prompts the user to pick one or multiple types.
- **Live Browser Capture (`chrome-devtools` MCP)**: Sets a consistent `1440 × 900` viewport, supports Light/Dark UI themes, captures key pages/flows, and records live REST/GraphQL network requests with automatic credential/token redaction (`Bearer <TOKEN>`).
- **Anti-Blank & Anti-Error Screenshot Gate**: Waits for `"Loading..."`, spinners, skeleton placeholders, and `<canvas>`/`<svg>` elements to finish rendering, rejects `404`/`403`/`500` pages, and visually verifies every saved PNG via `read_file` before embedding.
- **Language Support**: Generates **Indonesian (`id`)**, **English (`en`)**, or **Dual (`id` + `en`)** documents sharing the same `./assets/` screenshots.
- **Revision Mode**: When revising existing documentation, edits only the requested sections or affected screenshots without re-running unrelated setup.
- **Zero-Dependency PDF Export (`scripts/md_to_pdf.py`)**: Converts Markdown + Mermaid diagrams + relative images into clean styled PDFs with an optional cover page, a dedicated **1-page Table of Contents (Daftar Isi)**, custom header/footer, and logo via headless Chrome/Chromium.

---

## Workflow

1. **Scope & Kickoff**: Confirm Single Feature vs Full System, Developer Docs vs User Manual, language (`id`/`en`/`dual`), UI theme (`light`/`dark`), and special auth credentials if needed.
2. **Gather Evidence**: Inspect codebase routes/models/configs, open or start the web app, capture and visually verify screenshots in `assets/`, and record redacted API specs.
3. **Author Markdown**: Write `<doc-type>_<app-name>_<YYYY-MM-DD>.md` using [references/doc-template.md](./references/doc-template.md) with YAML frontmatter, Mermaid flow diagrams, relative `./assets/*.png` links, API tables, and schemas.
4. **Export & Verify PDF**: Run `scripts/md_to_pdf.py` and confirm both `.md` and `.pdf` exist and are non-empty.

---

## Usage Examples

```text
/am-skills:dev-docs buatkan dokumentasi developer lengkap untuk fitur authentication (bahasa Indonesia, dark mode)
```

```text
/am-skills:dev-docs generate full system overview documentation in dual language (id + en) for http://localhost:3000
```

```text
/am-skills:dev-docs revisi bagian API Reference di docs/checkout/checkout.md dan perbarui screenshot halaman pembayaran
```

---

## Output Structure

Automatically detects `docs/` or `documentation/` at the project root (creates `docs/` if neither exists):

```text
docs/
  <scope-slug>/                                # e.g., checkout/ or system-overview/
    <doc-type>_<app-name>_<YYYY-MM-DD>.md      # or _ID.md + _EN.md for dual language
    <doc-type>_<app-name>_<YYYY-MM-DD>.pdf     # e.g., system-overview_docms_2026-12-23.pdf
    assets/
      01-overview.png
      02-flow.png
```

---

## Prerequisites

- **Python 3** (stdlib only, no `pip install` needed)
- **Google Chrome** or **Chromium** (headless PDF & Mermaid rendering)
- **`chrome-devtools` MCP** (optional for static-only repos; required for live app screenshots & network API capture)

---

## Standalone Scripts

```bash
python3 skills/dev-docs/scripts/md_to_pdf.py path/to/doc.md \
  --lang en \
  --title "Checkout Service" \
  --subtitle "System Architecture & API Guide" \
  --author "Engineering Team" \
  --version "v1.0" \
  --header "MyApp Docs" \
  --footer "Confidential - Internal Use" \
  --logo path/to/logo.png
```

Available flags: `--lang {id,en}`, `--theme {light,dark}`, `--accent <hex|preset>`, `--title`, `--subtitle`, `--author`, `--version`, `--header`, `--footer`, `--logo`, `--no-cover`, `--no-toc` (or configure via YAML frontmatter in the `.md` file).

---

## Skill Files

- [SKILL.md](./SKILL.md) — 4-phase workflow, Anti-Blank/Anti-Error gates, and Revision Mode rules.
- [references/doc-template.md](./references/doc-template.md) — Standard Markdown + YAML frontmatter structure.
- [scripts/md_to_pdf.py](./scripts/md_to_pdf.py) — Standalone Markdown + Mermaid to PDF converter.
