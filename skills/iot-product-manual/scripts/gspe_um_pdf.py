#!/usr/bin/env python3
"""
GSPE Official User Manual (UM-001) Markdown-to-PDF Generator.
Produces A4 Portrait PDFs matching the PT Graha Sumber Prima Elektronik (GSPE) standard:
  - Cover Page: #1b365c company banner, GSPE logo, category, title, 6-row metadata table, disclaimer
  - Content Header: 3-column bordered header (GSPE logo | Company + Title + Subtitle | No. Dok, Revisi, Halaman X dari Y)
  - Content Footer: Thin top rule + italic centered official GSPE footer
  - Typography: Times New Roman / Liberation Serif, #1b365c navy headings, #1f2937 body, #4a5462 muted/italic
  - Callout boxes (> ...) with #eef2f7 tint & #1b365c border, framed screenshots with italic captions

Usage:
    python3 gspe_um_pdf.py <input.md> [output.pdf] [--doc-no GSPE-POWERMETER-UM-001] [--product "..."]
"""

import argparse
import base64
import html
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
from datetime import date
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_LOGO = SKILL_DIR / "assets" / "gspe-logo.jpg"


def find_chrome() -> str:
    for candidate in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        path = shutil.which(candidate)
        if path:
            return path
    raise RuntimeError("Google Chrome or Chromium not found in PATH.")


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
            abs_path = (base_dir / src).resolve()
            src = abs_path.as_uri()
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


def md_to_html_body(md_text: str, base_dir: Path) -> str:
    lines = md_text.splitlines()
    out = []
    i = 0

    while i < len(lines):
        line = lines[i]

        # Page break marker: <!-- pagebreak --> or \newpage
        if line.strip() in ("<!-- pagebreak -->", "\\newpage"):
            out.append('<div class="page-break"></div>')
            i += 1
            continue

        # Fenced code blocks
        fence_match = re.match(r"^\s*```(\w*)\s*$", line)
        if fence_match:
            i += 1
            code_lines = []
            while i < len(lines) and not re.match(r"^\s*```\s*$", lines[i]):
                code_lines.append(lines[i])
                i += 1
            i += 1
            code_content = textwrap.dedent("\n".join(code_lines))
            out.append(f"<pre><code>{html.escape(code_content)}</code></pre>")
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
            raw_heading = h_match.group(2).strip()
            content = inline_format(raw_heading, base_dir)
            if level == 1:
                out.append(f'<h1 class="chapter-title">{content}</h1>')
            else:
                out.append(f"<h{level}>{content}</h{level}>")
            i += 1
            continue

        # Tables
        if "|" in line and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:-]+\|", lines[i + 1]):
            def _split_row(r: str) -> list[str]:
                s = r.strip()
                if s.startswith("|"):
                    s = s[1:]
                if s.endswith("|") and not s.endswith(r"\|"):
                    s = s[:-1]
                return [c.strip().replace(r"\|", "|") for c in re.split(r"(?<!\\)\|", s)]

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

        # Blockquote / GSPE Callout box
        if line.lstrip().startswith(">"):
            bq_lines = []
            while i < len(lines) and lines[i].lstrip().startswith(">"):
                bq_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            out.append(f'<div class="callout">{inline_format(" ".join(bq_lines), base_dir)}</div>')
            continue

        # Unordered list
        if re.match(r"^\s*[-*+]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*+]\s+", lines[i]):
                item_text = re.sub(r"^\s*[-*+]\s+", "", lines[i])
                items.append(f"<li>{inline_format(item_text, base_dir)}</li>")
                i += 1
            out.append(f"<ul>{''.join(items)}</ul>")
            continue

        # Ordered list
        if re.match(r"^\s*\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_text = re.sub(r"^\s*\d+\.\s+", "", lines[i])
                items.append(f"<li>{inline_format(item_text, base_dir)}</li>")
                i += 1
            out.append(f"<ol>{''.join(items)}</ol>")
            continue

        # Paragraph
        para_lines = []
        while (
            i < len(lines)
            and lines[i].strip()
            and lines[i].strip() not in ("<!-- pagebreak -->", "\\newpage")
            and not re.match(r"^(#{1,6}\s|\s*```|---+\s*$|\s*[-*+]\s+|\s*\d+\.\s+|\s*>)", lines[i])
        ):
            para_lines.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline_format(' '.join(para_lines), base_dir)}</p>")

    return "\n".join(out)


def css_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def logo_data_uri(logo_path: Path) -> str:
    if logo_path.exists():
        b64 = base64.b64encode(logo_path.read_bytes()).decode("ascii")
        return f"data:image/jpeg;base64,{b64}"
    return ""


def build_html(
    company: str,
    category: str,
    title: str,
    subtitle: str,
    product_name: str,
    doc_no: str,
    revision: str,
    doc_date: str,
    author: str,
    footer_doc_label: str,
    logo_uri: str,
    body: str,
    lang: str = "id",
) -> str:
    is_en = lang.lower().startswith("en")
    page_label = "Page" if is_en else "Halaman"
    of_label = "of" if is_en else "dari"
    lbl_product = "System / Product Name" if is_en else "Nama Sistem / Produk"
    lbl_doc_no = "Document Number" if is_en else "Nomor Dokumen"
    lbl_rev = "Revision / Status" if is_en else "Revisi / Status"
    lbl_status_val = "Official" if is_en else "Resmi"
    lbl_date = "Release Date" if is_en else "Tanggal Terbit"
    lbl_author = "Prepared By" if is_en else "Disusun Oleh"
    lbl_company = "Company" if is_en else "Perusahaan"
    disclaimer_text = (
        f"This document is the property of {company} (GSPE) and is prepared as the official technical guide for operating and integrating the {product_name} system."
        if is_en
        else f"Dokumen ini merupakan milik {company} (GSPE) dan disusun sebagai panduan teknis resmi operasional serta integrasi sistem {product_name}."
    )
    logo_cover_html = (
        f'<img class="cover-logo" src="{logo_uri}" alt="GSPE Logo" />'
        if logo_uri
        else '<div class="cover-logo-fallback">GS<br/>PE</div>'
    )
    header_logo_css = (
        f'background-image: url("{logo_uri}"); background-size: auto 14mm; '
        f'background-repeat: no-repeat; background-position: center;'
        if logo_uri
        else 'content: "GSPE";'
    )

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8" />
<title>{html.escape(title)}</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 14mm 18mm 20mm 18mm;
    @bottom-left {{
      content: "{css_escape(company)} — {css_escape(product_name)} | {css_escape(footer_doc_label)} ({css_escape(doc_no)})";
      font-family: "Times New Roman", "Liberation Serif", Georgia, serif;
      font-size: 8.5pt;
      font-style: italic;
      color: #4a5462;
      border-top: 0.75pt solid #4a5462;
      padding-top: 2.5mm;
    }}
    @bottom-right {{
      content: "{css_escape(page_label)} : " counter(page) " {css_escape(of_label)} " counter(pages);
      white-space: nowrap;
      font-family: "Times New Roman", "Liberation Serif", Georgia, serif;
      font-size: 8.5pt;
      font-weight: 700;
      color: #1b365c;
      border-top: 0.75pt solid #4a5462;
      padding-top: 2.5mm;
    }}
  }}

  @page :first {{
    margin: 18mm 18mm 18mm 18mm;
    @bottom-left {{ content: none; border: none; }}
    @bottom-right {{ content: none; border: none; }}
  }}

  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Times New Roman", "Liberation Serif", Georgia, serif;
    font-size: 10.5pt;
    line-height: 1.5;
    color: #1f2937;
    margin: 0;
  }}

  /* Cover Page */
  .cover-page {{
    page-break-after: always;
    text-align: center;
  }}
  .cover-banner {{
    background: #1b365c;
    color: #ffffff;
    font-size: 11.5pt;
    font-weight: 700;
    letter-spacing: 0.04em;
    padding: 7px 14px;
    margin-bottom: 18px;
  }}
  .cover-logo {{
    height: 110px;
    width: auto;
    margin: 10px auto 16px auto;
    display: block;
  }}
  .cover-logo-fallback {{
    width: 72px;
    height: 110px;
    margin: 10px auto 16px auto;
    background: #1b365c;
    color: #ffffff;
    font-size: 26pt;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    border: 2px solid #1b365c;
  }}
  .cover-category {{
    font-size: 11pt;
    font-weight: 700;
    color: #1b365c;
    letter-spacing: 0.03em;
    margin: 8px 0 6px 0;
  }}
  .cover-title {{
    font-size: 21pt;
    font-weight: 700;
    color: #1b365c;
    margin: 0 0 8px 0;
    line-height: 1.25;
  }}
  .cover-subtitle {{
    font-size: 11.5pt;
    font-style: italic;
    color: #4a5462;
    margin: 0 0 22px 0;
  }}
  .cover-table {{
    width: 100%;
    border-collapse: collapse;
    margin: 14px 0 20px 0;
    text-align: left;
    font-size: 10pt;
  }}
  .cover-table td {{
    border: 0.75pt solid #1f2937;
    padding: 6px 10px;
    vertical-align: top;
  }}
  .cover-table td.label {{
    width: 34%;
    background: #eef2f7;
    color: #1b365c;
    font-weight: 700;
  }}
  .cover-disclaimer {{
    font-size: 9.5pt;
    font-style: italic;
    color: #4a5462;
    margin: 18px auto 0 auto;
    max-width: 92%;
    line-height: 1.45;
  }}

  /* Running 3-column seamless header shell for pages 2..N */
  table.doc-shell {{
    width: 100%;
    border-collapse: collapse;
    margin: 0;
  }}
  table.doc-shell > thead {{
    display: table-header-group;
  }}
  table.doc-shell > thead > tr > td.shell-head-cell {{
    border: none;
    padding: 0 0 6mm 0;
    background: transparent;
  }}
  table.doc-shell > tbody > tr > td.shell-body-cell {{
    border: none;
    padding: 0;
  }}
  table.running-header {{
    width: 100%;
    border-collapse: collapse;
    margin: 0;
    table-layout: fixed;
  }}
  table.running-header td {{
    border: 0.75pt solid #1f2937;
    padding: 2.5mm 3mm;
    vertical-align: middle;
    background: #ffffff;
  }}
  table.running-header td.rh-logo {{
    width: 18mm;
    text-align: center;
  }}
  table.running-header td.rh-logo img {{
    height: 15mm;
    width: auto;
    display: block;
    margin: 0 auto;
  }}
  table.running-header td.rh-title {{
    text-align: center;
    line-height: 1.3;
  }}
  .rh-company {{
    font-size: 8.5pt;
    font-weight: 700;
    color: #1b365c;
  }}
  .rh-doc-title {{
    font-size: 8.5pt;
    font-weight: 700;
    color: #1f2937;
  }}
  .rh-subtitle {{
    font-size: 7.5pt;
    font-style: italic;
    color: #4a5462;
  }}
  table.running-header td.rh-meta {{
    width: 44mm;
    font-size: 7.5pt;
    line-height: 1.4;
    color: #1f2937;
    text-align: left;
  }}

  /* Chapters & Headings */
  .page-break {{ page-break-before: always; }}
  h1.chapter-title {{
    font-size: 14pt;
    font-weight: 700;
    color: #1b365c;
    border-bottom: 1.75pt solid #1b365c;
    padding-bottom: 4px;
    margin: 16px 0 10px 0;
    page-break-after: avoid;
  }}
  h2 {{
    font-size: 11.5pt;
    font-weight: 700;
    color: #1b365c;
    margin: 14px 0 6px 0;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.5pt;
    font-weight: 700;
    color: #1b365c;
    margin: 10px 0 4px 0;
    page-break-after: avoid;
  }}
  p, ul, ol {{ margin: 6px 0; text-align: justify; }}
  li {{ margin: 3px 0; }}
  a {{ color: #1b365c; text-decoration: underline; }}

  /* Inline code & pre */
  code {{
    font-family: "Liberation Mono", "Courier New", monospace;
    font-size: 9pt;
    background: #f3f4f6;
    padding: 0.5px 4px;
    border-radius: 2px;
  }}
  pre {{
    background: #f8fafc;
    border: 0.75pt solid #cbd5e1;
    border-left: 3pt solid #1b365c;
    padding: 8px 10px;
    white-space: pre-wrap;
    word-break: break-word;
    font-size: 8.5pt;
    page-break-inside: avoid;
  }}
  pre code {{ background: transparent; padding: 0; }}

  /* Tables */
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 12px 0;
    font-size: 9.5pt;
  }}
  thead {{ display: table-header-group; }}
  tr {{ page-break-inside: avoid; }}
  th, td {{
    border: 0.75pt solid #1f2937;
    padding: 5px 8px;
    text-align: left;
    vertical-align: top;
    word-break: normal;
    overflow-wrap: break-word;
  }}
  th {{
    background: #eef2f7;
    color: #1b365c;
    font-weight: 700;
    text-align: center;
  }}

  /* Callout Box */
  .callout {{
    background: #eef2f7;
    border: 1.25pt solid #1b365c;
    padding: 8px 12px;
    margin: 10px 0 12px 0;
    font-size: 9.5pt;
    text-align: left;
    page-break-inside: avoid;
  }}

  /* Screenshots & Figures */
  figure {{
    margin: 10px 0 14px 0;
    text-align: center;
    page-break-inside: avoid;
  }}
  figure img {{
    max-width: 100%;
    max-height: 410px;
    border: 0.75pt solid #94a3b8;
    padding: 2px;
    background: #ffffff;
  }}
  figcaption {{
    font-size: 9pt;
    font-style: italic;
    color: #4a5462;
    margin-top: 4px;
    text-align: center;
  }}
  hr {{ border: none; border-top: 0.75pt solid #cbd5e1; margin: 14px 0; }}
</style>
</head>
<body>
<section class="cover-page">
  <div class="cover-banner">{html.escape(company.upper())}</div>
  {logo_cover_html}
  <div class="cover-category">{html.escape(category.upper())}</div>
  <h1 class="cover-title">{html.escape(title)}</h1>
  <p class="cover-subtitle">{html.escape(subtitle)}</p>
  <table class="cover-table">
    <tr><td class="label">{lbl_product}</td><td>{html.escape(product_name)}</td></tr>
    <tr><td class="label">{lbl_doc_no}</td><td>{html.escape(doc_no)}</td></tr>
    <tr><td class="label">{lbl_rev}</td><td>{html.escape(revision)} — {lbl_status_val}</td></tr>
    <tr><td class="label">{lbl_date}</td><td>{html.escape(doc_date)}</td></tr>
    <tr><td class="label">{lbl_author}</td><td>{html.escape(author)}</td></tr>
    <tr><td class="label">{lbl_company}</td><td>{html.escape(company)} (GSPE)</td></tr>
  </table>
  <p class="cover-disclaimer">
    {html.escape(disclaimer_text)}
  </p>
</section>

<table class="doc-shell">
  <thead>
    <tr>
      <td class="shell-head-cell">
        <table class="running-header">
          <tr>
            <td class="rh-logo">{f'<img src="{logo_uri}" alt="GSPE" />' if logo_uri else 'GSPE'}</td>
            <td class="rh-title">
              <div class="rh-company">{html.escape(company.upper())}</div>
              <div class="rh-doc-title">{html.escape(title.upper())}</div>
              <div class="rh-subtitle">{html.escape(subtitle)}</div>
            </td>
            <td class="rh-meta">
              <div><strong>No. Dok :</strong> {html.escape(doc_no)}</div>
              <div><strong>Revisi :</strong> {html.escape(revision)}</div>
              <div><strong>Status :</strong> {lbl_status_val}</div>
            </td>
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
</body>
</html>
"""


def convert(md_path: Path, pdf_path: Path, args: argparse.Namespace) -> None:
    chrome = find_chrome()
    raw_md = md_path.read_text(encoding="utf-8")
    meta, md_body = parse_frontmatter(raw_md)

    lang = (args.lang or meta.get("lang") or "id").lower()
    is_en = lang.startswith("en")
    company = args.company or meta.get("company") or "PT Graha Sumber Prima Elektronik"
    category = meta.get("category") or (
        "OFFICIAL TECHNICAL DOCUMENT — USER MANUAL"
        if is_en
        else "DOKUMEN TEKNIS RESMI — PANDUAN PENGGUNA (USER MANUAL)"
    )
    product_name = args.product or meta.get("product") or "NexaBrick IoT System"
    title = args.title or meta.get("title") or (
        f"{product_name} Application User Manual"
        if is_en
        else f"User Manual Aplikasi {product_name}"
    )
    subtitle = (
        args.subtitle
        or meta.get("subtitle")
        or (
            "System Operation, Monitoring, Configuration, and Maintenance Guide"
            if is_en
            else "Panduan Operasional, Pemantauan, Konfigurasi, dan Pemeliharaan Sistem"
        )
    )
    doc_no = args.doc_no or meta.get("doc_no") or "GSPE-PRODUCT-UM-001"
    revision = args.revision or meta.get("revision") or "Rev. 00"
    doc_date = args.date or meta.get("date") or date.today().strftime("%d %B %Y")
    author = args.author or meta.get("author") or f"Engineering & IoT Software Team — {company}"
    footer_doc_label = meta.get("footer_label") or (
        "Official User Manual" if is_en else "User Manual Resmi"
    )
    logo_path = Path(args.logo).resolve() if args.logo else DEFAULT_LOGO
    logo_uri = logo_data_uri(logo_path)

    body_html = md_to_html_body(md_body, md_path.parent)
    html_str = build_html(
        company=company,
        category=category,
        title=title,
        subtitle=subtitle,
        product_name=product_name,
        doc_no=doc_no,
        revision=revision,
        doc_date=doc_date,
        author=author,
        footer_doc_label=footer_doc_label,
        logo_uri=logo_uri,
        body=body_html,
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
            "--virtual-time-budget=4000",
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
    parser = argparse.ArgumentParser(description="Generate official GSPE UM-001 User Manual PDF.")
    parser.add_argument("input_md", help="Input Markdown file")
    parser.add_argument("output_pdf", nargs="?", help="Optional output PDF path")
    parser.add_argument("--product", help="Product/system name")
    parser.add_argument("--title", help="Document title")
    parser.add_argument("--subtitle", help="Document subtitle")
    parser.add_argument("--doc-no", help="Document number (e.g., GSPE-POWERMETER-UM-001)")
    parser.add_argument("--revision", help="Revision label (default: Rev. 00)")
    parser.add_argument("--date", help="Release date")
    parser.add_argument("--author", help="Author / department")
    parser.add_argument("--company", help="Company name")
    parser.add_argument("--logo", help="Custom logo path")
    parser.add_argument("--lang", choices=["id", "en"], help="Document language (id or en)")
    args = parser.parse_args()

    md_path = Path(args.input_md).resolve()
    if not md_path.exists():
        print(f"Error: Markdown file not found: {md_path}", file=sys.stderr)
        sys.exit(1)

    pdf_path = Path(args.output_pdf).resolve() if args.output_pdf else md_path.with_suffix(".pdf")
    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    convert(md_path, pdf_path, args)
    print(f"Generated GSPE PDF: {pdf_path} ({pdf_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
