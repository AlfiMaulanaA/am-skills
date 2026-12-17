# `dev-docs` (`am-skills:dev-docs`)

Automated documentation generator for software features and full systems. Combines source code analysis with live browser inspection (`chrome-devtools` MCP) to produce structured **Markdown + PDF** documentation complete with **screenshots, Mermaid flow diagrams, API specs, and data schemas**.

## Prerequisites

- **Python 3** (stdlib only, no `pip install` needed)
- **Google Chrome** or **Chromium** (used headless to render HTML + Mermaid diagrams into PDF)
- **`chrome-devtools` MCP** (optional for static-only repos, required for live app screenshots & network API capture)

## Output Structure

Automatically detects `docs/` or `documentation/` at the project root (creates `docs/` if neither exists) and writes:

```text
docs/
  <feature-slug>/          # or system-overview/
    <feature-slug>.md
    <feature-slug>.pdf
    assets/
      01-overview.png
      02-flow.png
```

## Standalone PDF Converter

You can also run the bundled Markdown-to-PDF script directly (generates a blue-themed PDF with cover page, custom header/footer, and clean typography):

```bash
python3 skills/dev-docs/scripts/md_to_pdf.py path/to/doc.md \
  --subtitle "System Architecture & API Guide" \
  --author "Engineering Team" \
  --header "MyApp Docs" \
  --footer "Confidential - Internal Use"
```

Or define `title`, `subtitle`, `author`, `version`, `header`, `footer`, or `cover: false` in YAML frontmatter at the top of your `.md` file.
