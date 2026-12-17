#!/usr/bin/env python3
"""
Zero-dependency Markdown to PDF converter using Python stdlib + headless Chrome.
Designed for general software & developer documentation:
  - Dedicated clean Cover Page (@page :first) with optional custom logo
  - Seamless running header via HTML <thead> (repeats on pages 2..N)
  - Custom footer with Page X of Y / Halaman X dari Y
  - Balanced neutral slate styling with subtle blue accents
  - Supports Mermaid diagrams, tables, code blocks, callouts, and relative images
  - Supports Indonesian (id) and English (en) via frontmatter `lang` or `--lang`

Usage:
    python3 md_to_pdf.py <input.md> [output.pdf] [--lang en|id] [--header "..."] [--footer "..."] [--logo logo.png]
"""

import argparse
import base64
import html
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path


def find_chrome() -> str:
    for candidate in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        path = shutil.which(candidate)
        if path:
            return path
    raise RuntimeError(
        "Google Chrome or Chromium not found in PATH. Install Chrome/Chromium to generate PDFs."
    )


def parse_frontmatter(md_text: str) -> tuple[dict, str]:
    meta = {}
    lines = md_text.splitlines()
    if len(lines) >= 3 and lines[0].strip() == "---":
        end_idx = None
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                end_idx = idx
                break
        if end_idx is not None:
            for raw in lines[1:end_idx]:
                if ":" in raw:
                    k, v = raw.split(":", 1)
                    meta[k.strip().lower()] = v.strip().strip('"').strip("'")
            md_text = "\n".join(lines[end_idx + 1 :]).lstrip("\n")
    return meta, md_text


def extract_first_h1(md_text: str) -> tuple[str | None, str]:
    lines = md_text.splitlines()
    for idx, line in enumerate(lines):
        if not line.strip():
            continue
        m = re.match(r"^#\s+(.+)$", line.strip())
        if m:
            remaining = "\n".join(lines[:idx] + lines[idx + 1 :]).lstrip("\n")
            return m.group(1).strip(), remaining
        break
    return None, md_text


def inline_format(text: str, base_dir: Path) -> str:
    escaped = html.escape(text, quote=False)
    code_spans = []

    def _save_code(match):
        code_spans.append(f"<code>{match.group(1)}</code>")
        return f"\x00CODE{len(code_spans) - 1}\x00"

    escaped = re.sub(r"`([^`]+)`", _save_code, escaped)

    def _replace_img(match):
        alt = match.group(1)
        src = match.group(2).strip()
        if not re.match(r"^(https?://|data:|file://)", src):
            src = (base_dir / src).resolve().as_uri()
        return (
            f'<figure><img src="{html.escape(src)}" alt="{html.escape(alt)}" />'
            f"<figcaption>{alt}</figcaption></figure>"
        )

    escaped = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", _replace_img, escaped)
    escaped = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{html.escape(m.group(2).strip())}">{m.group(1)}</a>',
        escaped,
    )
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)

    for idx, span in enumerate(code_spans):
        escaped = escaped.replace(f"\x00CODE{idx}\x00", span)

    return escaped


def md_to_html_body(md_text: str, base_dir: Path) -> tuple[str, bool]:
    lines = md_text.splitlines()
    out = []
    i = 0
    has_mermaid = False

    while i < len(lines):
        line = lines[i]

        if line.strip() in ("<!-- pagebreak -->", "\\newpage"):
            out.append('<div class="page-break"></div>')
            i += 1
            continue

        fence_match = re.match(r"^```(\w*)\s*$", line)
        if fence_match:
            lang = fence_match.group(1).lower()
            i += 1
            code_lines = []
            while i < len(lines) and not re.match(r"^```\s*$", lines[i]):
                code_lines.append(lines[i])
                i += 1
            i += 1
            code_content = "\n".join(code_lines)
            if lang == "mermaid":
                has_mermaid = True
                out.append(f'<div class="mermaid">\n{html.escape(code_content)}\n</div>')
            else:
                cls = f' class="language-{html.escape(lang)}"' if lang else ""
                out.append(f"<pre><code{cls}>{html.escape(code_content)}</code></pre>")
            continue

        if not line.strip():
            i += 1
            continue

        if re.match(r"^---+\s*$", line):
            out.append("<hr />")
            i += 1
            continue

        h_match = re.match(r"^(#{1,6})\s+(.*)$", line)
        if h_match:
            level = len(h_match.group(1))
            content = inline_format(h_match.group(2).strip(), base_dir)
            out.append(f"<h{level}>{content}</h{level}>")
            i += 1
            continue

        if "|" in line and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:-]+\|", lines[i + 1]):
            def _split_row(r: str) -> list[str]:
                r = r.strip().strip("|")
                return [c.strip() for c in r.split("|")]

            headers = _split_row(line)
            i += 2
            rows = []
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                rows.append(_split_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{inline_format(h, base_dir)}</th>" for h in headers)
            tbody = ""
            for r in rows:
                cells = "".join(f"<td>{inline_format(c, base_dir)}</td>" for c in r)
                tbody += f"<tr>{cells}</tr>"
            out.append(f"<table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table>")
            continue

        if line.lstrip().startswith(">"):
            bq_lines = []
            while i < len(lines) and lines[i].lstrip().startswith(">"):
                bq_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append(f"<blockquote>{inline_format(' '.join(bq_lines), base_dir)}</blockquote>")
            continue

        if re.match(r"^\s*[-*+]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*+]\s+", lines[i]):
                item_text = re.sub(r"^\s*[-*+]\s+", "", lines[i])
                items.append(f"<li>{inline_format(item_text, base_dir)}</li>")
                i += 1
            out.append(f"<ul>{''.join(items)}</ul>")
            continue

        if re.match(r"^\s*\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_text = re.sub(r"^\s*\d+\.\s+", "", lines[i])
                items.append(f"<li>{inline_format(item_text, base_dir)}</li>")
                i += 1
            out.append(f"<ol>{''.join(items)}</ol>")
            continue

        para_lines = []
        while (
            i < len(lines)
            and lines[i].strip()
            and lines[i].strip() not in ("<!-- pagebreak -->", "\\newpage")
            and not re.match(r"^(#{1,6}\s|```|---+\s*$|\s*[-*+]\s+|\s*\d+\.\s+|\s*>)", lines[i])
        ):
            para_lines.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline_format(' '.join(para_lines), base_dir)}</p>")

    return "\n".join(out), has_mermaid


def css_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def image_data_uri(img_path: Path | None) -> str:
    if not img_path or not img_path.exists():
        return ""
    ext = img_path.suffix.lower().lstrip(".")
    mime = "image/svg+xml" if ext == "svg" else f"image/{'jpeg' if ext in ('jpg', 'jpeg') else ext}"
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def build_html(
    title: str,
    subtitle: str,
    author: str,
    version: str,
    doc_date: str,
    badge: str,
    header_text: str,
    footer_text: str,
    logo_uri: str,
    show_cover: bool,
    body: str,
    has_mermaid: bool,
    lang: str = "en",
) -> str:
    is_id = lang.lower().startswith("id")
    page_label = "Halaman" if is_id else "Page"
    of_label = "dari" if is_id else "of"
    lbl_author = "Penyusun" if is_id else "Author"
    lbl_version = "Versi" if is_id else "Version"
    lbl_date = "Tanggal" if is_id else "Date"

    mermaid_script = ""
    if has_mermaid:
        mermaid_script = """
<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
<script>
  if (window.mermaid) {
    mermaid.initialize({
      startOnLoad: true,
      theme: 'base',
      themeVariables: {
        primaryColor: '#f8fafc',
        primaryTextColor: '#0f172a',
        primaryBorderColor: '#2563eb',
        lineColor: '#475569',
        secondaryColor: '#f1f5f9',
        tertiaryColor: '#ffffff'
      }
    });
  }
</script>"""

    cover_html = ""
    first_page_css = ""
    if show_cover:
        first_page_css = """
  @page :first {
    margin: 0;
    @bottom-left { content: none; border: none; }
    @bottom-right { content: none; border: none; }
  }"""
        logo_cover = f'<img class="cover-logo" src="{logo_uri}" alt="Logo" />' if logo_uri else ""
        subtitle_html = f'<p class="cover-subtitle">{html.escape(subtitle)}</p>' if subtitle else ""
        meta_rows = []
        if author:
            meta_rows.append(f'<div class="meta-item"><span class="meta-label">{lbl_author}</span><span class="meta-val">{html.escape(author)}</span></div>')
        if version:
            meta_rows.append(f'<div class="meta-item"><span class="meta-label">{lbl_version}</span><span class="meta-val">{html.escape(version)}</span></div>')
        if doc_date:
            meta_rows.append(f'<div class="meta-item"><span class="meta-label">{lbl_date}</span><span class="meta-val">{html.escape(doc_date)}</span></div>')
        meta_grid = f'<div class="cover-meta">{"".join(meta_rows)}</div>' if meta_rows else ""

        cover_html = f"""
<section class="cover-page">
  <div class="cover-top-bar"></div>
  <div class="cover-inner">
    {logo_cover}
    <div class="cover-badge">{html.escape(badge)}</div>
    <h1 class="cover-title">{html.escape(title)}</h1>
    {subtitle_html}
    <div class="cover-divider"></div>
    {meta_grid}
  </div>
  <div class="cover-footer-bar">
    <span>{html.escape(footer_text)}</span>
  </div>
</section>"""

    logo_hdr = f'<td class="rh-logo"><img src="{logo_uri}" alt="Logo" /></td>' if logo_uri else ""

    return f"""<!DOCTYPE html>
<html lang="{'id' if is_id else 'en'}">
<head>
<meta charset="utf-8" />
<title>{html.escape(title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
<style>
  @page {{
    size: A4;
    margin: 14mm 16mm 18mm 16mm;
    @bottom-left {{
      content: "{css_escape(footer_text)}";
      font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 8pt;
      color: #64748b;
      border-top: 1px solid #e2e8f0;
      padding-top: 2.5mm;
    }}
    @bottom-right {{
      content: "{css_escape(page_label)} " counter(page) " {css_escape(of_label)} " counter(pages);
      white-space: nowrap;
      font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 8pt;
      font-weight: 600;
      color: #2563eb;
      border-top: 1px solid #e2e8f0;
      padding-top: 2.5mm;
    }}
  }}
  {first_page_css}

  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 10pt;
    line-height: 1.58;
    color: #1e293b;
    margin: 0;
  }}

  /* Cover Page */
  .cover-page {{
    height: 297mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: #ffffff;
    page-break-after: always;
  }}
  .cover-top-bar {{
    height: 6px;
    background: linear-gradient(90deg, #1e3a8a 0%, #2563eb 60%, #38bdf8 100%);
  }}
  .cover-inner {{ padding: 48mm 22mm 20mm 22mm; flex: 1; }}
  .cover-logo {{ height: 52px; width: auto; display: block; margin-bottom: 18px; }}
  .cover-badge {{
    display: inline-block;
    background: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #bfdbfe;
    font-size: 8pt;
    font-weight: 700;
    letter-spacing: 0.08em;
    padding: 4px 11px;
    border-radius: 999px;
    margin-bottom: 16px;
  }}
  .cover-title {{
    font-size: 27pt;
    font-weight: 800;
    line-height: 1.18;
    color: #0f172a;
    margin: 0 0 12px 0;
    border: none;
    padding: 0;
  }}
  .cover-subtitle {{ font-size: 12pt; color: #475569; margin: 0 0 22px 0; max-width: 88%; }}
  .cover-divider {{ width: 56px; height: 3.5px; background: #2563eb; border-radius: 2px; margin: 18px 0 26px 0; }}
  .cover-meta {{
    display: table;
    width: 100%;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-left: 4px solid #2563eb;
    border-radius: 6px;
    padding: 14px 18px;
  }}
  .meta-item {{ display: table-cell; padding-right: 16px; }}
  .meta-label {{ display: block; font-size: 7.5pt; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: #64748b; }}
  .meta-val {{ display: block; font-size: 10pt; font-weight: 600; color: #0f172a; margin-top: 2px; }}
  .cover-footer-bar {{ padding: 14px 22mm; background: #f8fafc; border-top: 1px solid #e2e8f0; color: #64748b; font-size: 8.5pt; font-weight: 500; }}

  /* Seamless running header via HTML <thead> */
  table.doc-shell {{ width: 100%; border-collapse: collapse; margin: 0; }}
  table.doc-shell > thead {{ display: table-header-group; }}
  table.doc-shell > thead > tr > td.shell-head-cell {{ border: none; padding: 0 0 6mm 0; background: transparent; }}
  table.doc-shell > tbody > tr > td.shell-body-cell {{ border: none; padding: 0; }}
  table.running-header {{ width: 100%; border-collapse: collapse; margin: 0; }}
  table.running-header td {{ border: none; border-bottom: 1.5px solid #e2e8f0; padding: 0 0 4px 0; vertical-align: middle; background: transparent; }}
  table.running-header td.rh-logo {{ width: 32px; padding-right: 8px; }}
  table.running-header td.rh-logo img {{ height: 22px; width: auto; display: block; }}
  table.running-header td.rh-left {{ font-size: 8.5pt; font-weight: 600; color: #334155; text-align: left; }}
  table.running-header td.rh-right {{ font-size: 8pt; color: #64748b; text-align: right; white-space: nowrap; }}

  /* Content */
  .page-break {{ page-break-before: always; }}
  h1 {{ font-size: 18pt; font-weight: 800; color: #0f172a; border-bottom: 2px solid #2563eb; padding-bottom: 6px; margin: 0 0 12px 0; }}
  h2 {{ font-size: 13.5pt; font-weight: 700; color: #0f172a; border-bottom: 1px solid #e2e8f0; padding-bottom: 4px; margin: 20px 0 8px 0; page-break-after: avoid; }}
  h3 {{ font-size: 11pt; font-weight: 700; color: #1e293b; margin: 14px 0 6px 0; page-break-after: avoid; }}
  p, ul, ol {{ margin: 7px 0; }}
  li {{ margin: 3px 0; }}
  a {{ color: #2563eb; text-decoration: none; }}

  code {{
    font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 8.5pt;
    background: #f1f5f9;
    color: #0f172a;
    padding: 1.5px 5px;
    border-radius: 4px;
    border: 1px solid #e2e8f0;
  }}
  pre {{
    background: #f8fafc;
    color: #1e293b;
    border: 1px solid #e2e8f0;
    border-left: 3px solid #2563eb;
    border-radius: 6px;
    padding: 10px 13px;
    overflow-x: auto;
    white-space: pre-wrap;
    word-break: break-word;
    page-break-inside: avoid;
  }}
  pre code {{ background: transparent; color: #1e293b; border: none; padding: 0; font-size: 8.5pt; }}

  table.content-table, main.content table {{
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 14px 0;
    font-size: 9pt;
  }}
  main.content thead {{ display: table-header-group; }}
  main.content tr {{ page-break-inside: avoid; }}
  main.content th, main.content td {{
    border: 1px solid #e2e8f0;
    padding: 6px 8px;
    text-align: left;
    vertical-align: top;
    word-break: normal;
    overflow-wrap: break-word;
  }}
  main.content th {{
    background: #f1f5f9;
    color: #0f172a;
    font-weight: 700;
    border-bottom: 2px solid #2563eb;
  }}
  main.content tbody tr:nth-child(even) {{ background: #fafbfc; }}

  blockquote {{
    border-left: 3px solid #2563eb;
    background: #f8fafc;
    margin: 10px 0;
    padding: 8px 12px;
    border-radius: 0 6px 6px 0;
    color: #334155;
    page-break-inside: avoid;
  }}
  figure {{ margin: 12px 0; text-align: center; page-break-inside: avoid; }}
  figure img {{ max-width: 100%; max-height: 430px; border: 1px solid #e2e8f0; border-radius: 6px; box-shadow: 0 2px 8px rgba(15, 23, 42, 0.06); }}
  figcaption {{ font-size: 8.5pt; color: #64748b; margin-top: 4px; }}
  .mermaid {{ margin: 12px 0; padding: 10px; background: #ffffff; border: 1px solid #e2e8f0; border-radius: 6px; text-align: center; page-break-inside: avoid; }}
  hr {{ border: none; border-top: 1px solid #e2e8f0; margin: 16px 0; }}
</style>
</head>
<body>
{cover_html}
<table class="doc-shell">
  <thead>
    <tr>
      <td class="shell-head-cell">
        <table class="running-header">
          <tr>
            {logo_hdr}
            <td class="rh-left">{html.escape(header_text)}</td>
            <td class="rh-right">{html.escape(version)}</td>
          </tr>
        </table>
      </td>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td class="shell-body-cell">
        <main class="content">
{body}
        </main>
      </td>
    </tr>
  </tbody>
</table>
{mermaid_script}
</body>
</html>
"""


def convert(md_path: Path, pdf_path: Path, args: argparse.Namespace) -> None:
    chrome = find_chrome()
    raw_md = md_path.read_text(encoding="utf-8")
    meta, md_no_fm = parse_frontmatter(raw_md)
    h1_title, md_body = extract_first_h1(md_no_fm)

    lang = (args.lang or meta.get("lang") or "en").lower()
    is_id = lang.startswith("id")

    title = args.title or meta.get("title") or h1_title or md_path.stem.replace("-", " ").title()
    subtitle = args.subtitle or meta.get("subtitle") or ""
    author = args.author or meta.get("author") or "Engineering Team"
    version = args.version or meta.get("version") or "v1.0"
    doc_date = meta.get("date") or date.today().isoformat()
    badge = meta.get("badge") or ("DOKUMENTASI PERANGKAT LUNAK" if is_id else "SOFTWARE DOCUMENTATION")
    header_text = args.header or meta.get("header") or title
    footer_text = args.footer or meta.get("footer") or ("Dokumentasi Teknis" if is_id else "Technical Documentation")
    show_cover = not args.no_cover and meta.get("cover", "true").lower() != "false"

    logo_arg = args.logo or meta.get("logo")
    logo_path = (md_path.parent / logo_arg).resolve() if (logo_arg and not Path(logo_arg).is_absolute()) else (Path(logo_arg) if logo_arg else None)
    logo_uri = image_data_uri(logo_path)

    content_md = md_body if show_cover else md_no_fm
    body, has_mermaid = md_to_html_body(content_md, md_path.parent)
    html_str = build_html(
        title=title,
        subtitle=subtitle,
        author=author,
        version=version,
        doc_date=doc_date,
        badge=badge,
        header_text=header_text,
        footer_text=footer_text,
        logo_uri=logo_uri,
        show_cover=show_cover,
        body=body,
        has_mermaid=has_mermaid,
        lang=lang,
    )

    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(html_str)
        tmp_path = Path(tmp.name)

    try:
        cmd = [
            chrome,
            "--headless",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            "--virtual-time-budget=5000",
            f"--print-to-pdf={pdf_path.resolve()}",
            tmp_path.resolve().as_uri(),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if result.returncode != 0:
            raise RuntimeError(f"Chrome PDF generation failed: {result.stderr.strip()}")
        if not pdf_path.exists() or pdf_path.stat().st_size == 0:
            raise RuntimeError(f"PDF output was not created or is empty: {pdf_path}")
    finally:
        tmp_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description="Convert Markdown to clean PDF with cover page and running header.")
    parser.add_argument("input_md", help="Path to input Markdown file")
    parser.add_argument("output_pdf", nargs="?", help="Optional output PDF path")
    parser.add_argument("--title", help="Cover title override")
    parser.add_argument("--subtitle", help="Cover subtitle")
    parser.add_argument("--author", help="Cover author metadata")
    parser.add_argument("--version", help="Cover & header version label")
    parser.add_argument("--header", help="Custom header text on content pages")
    parser.add_argument("--footer", help="Custom footer text on content pages")
    parser.add_argument("--logo", help="Optional path to custom logo image")
    parser.add_argument("--lang", choices=["id", "en"], help="Document language (id or en)")
    parser.add_argument("--no-cover", action="store_true", help="Disable the cover page")
    args = parser.parse_args()

    md_path = Path(args.input_md).resolve()
    if not md_path.exists():
        print(f"Error: Markdown file not found: {md_path}", file=sys.stderr)
        sys.exit(1)

    pdf_path = Path(args.output_pdf).resolve() if args.output_pdf else md_path.with_suffix(".pdf")
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    convert(md_path, pdf_path, args)
    print(f"Generated PDF: {pdf_path} ({pdf_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
