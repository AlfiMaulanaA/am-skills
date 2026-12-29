#!/usr/bin/env python3
"""
Standalone `/dev-docs`-styled Markdown-to-PDF exporter, DocMS filename validator,
and bulk-import ZIP packager for `iot-docms-pack`.
Zero external dependencies (Python 3 stdlib + Headless Chrome/Chromium).

Features:
  - Visual parity with `dev-docs` (Cover Page, 1-page TOC, dynamic light/dark theme & accent,
    Mermaid diagrams with offline `--mermaid-js` / `MERMAID_JS_PATH`, running header & footer)
  - Orientation support: `--orientation portrait|landscape`
  - Layout modes: `--layout standard|brochure|datasheet`
  - Exact DocMS filename builder & validator (`DocsMS/lib/docms/naming.ts` contract)
  - `--validate-dir <dir>` and `--package-zip <out.zip> --source-dir <dir>`

Usage:
    python3 docms_pdf.py <input.md> [output.pdf] [--orientation portrait|landscape] \
        [--layout standard|brochure|datasheet] [--variant-in-name] [--mermaid-js <path>]
    python3 docms_pdf.py --validate-dir docs/docms-smart-rack-customer
    python3 docms_pdf.py --package-zip out.zip --source-dir docs/docms-smart-rack-customer
"""

import argparse
import base64
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import textwrap
import zipfile
from datetime import date
from pathlib import Path

KNOWN_DOCMS_PRODUCTS: list[str] = [
    "NexaBrick",
    "Container",
    "Containment",
    "Smart_Rack",
    "PTU",
    "BMS",
    "General_IoT",
]

DOCMS_PACK_DIRS: tuple[str, ...] = (
    "01_Sales_Pack",
    "02_User_Pack",
    "03_Delivery_Pack",
    "04_Support_Pack",
    "05_Engineering_Source",
)

NAMING_RE_NO_VARIANT = re.compile(
    r"^([A-Za-z0-9][A-Za-z0-9_-]*?)_([A-Z][A-Z0-9]+)_([A-Za-z0-9][A-Za-z0-9-]*)_v(\d+\.\d+)_(\d{8})\.([A-Za-z0-9]+)$"
)
NAMING_RE_WITH_VARIANT = re.compile(
    r"^([A-Za-z0-9][A-Za-z0-9_-]*?)_([A-Za-z0-9][A-Za-z0-9-]*?)_([A-Z][A-Z0-9]+)_([A-Za-z0-9][A-Za-z0-9-]*)_v(\d+\.\d+)_(\d{8})\.([A-Za-z0-9]+)$"
)


def validate_docms_name(
    file_name: str,
    known_products: list[str] | None = None,
) -> tuple[bool, list[str], dict]:
    """Validate filename against exact `DocsMS/lib/docms/naming.ts` convention."""
    errors: list[str] = []
    if not file_name or not isinstance(file_name, str):
        return False, ["fileName is required"], {}
    trimmed = file_name.strip()

    product = variant = code = name = version = doc_date = ext = None

    if known_products:
        for p in sorted(known_products, key=len, reverse=True):
            prefix = p + "_"
            if not trimmed.startswith(prefix):
                continue
            rest = trimmed[len(prefix) :]
            mv = re.match(
                r"^([A-Za-z0-9][A-Za-z0-9-]*?)_([A-Z][A-Z0-9]+)_([A-Za-z0-9][A-Za-z0-9-]*)_v(\d+\.\d+)_(\d{8})\.([A-Za-z0-9]+)$",
                rest,
            )
            if mv:
                variant, code, name, version, doc_date, ext = mv.groups()
                product = p
                break
            mn = re.match(
                r"^([A-Z][A-Z0-9]+)_([A-Za-z0-9][A-Za-z0-9-]*)_v(\d+\.\d+)_(\d{8})\.([A-Za-z0-9]+)$",
                rest,
            )
            if mn:
                code, name, version, doc_date, ext = mn.groups()
                product = p
                break

    if not product:
        m_no_var = NAMING_RE_NO_VARIANT.match(trimmed)
        if m_no_var:
            product, code, name, version, doc_date, ext = m_no_var.groups()
        else:
            m_var = NAMING_RE_WITH_VARIANT.match(trimmed)
            if m_var:
                product, variant, code, name, version, doc_date, ext = m_var.groups()

    if not product:
        errors.append(
            "File name does not match DocMS convention: "
            "[Product]_[Code]_[Name]_v[X.Y]_[YYYYMMDD].[ext] (variant optional between product and code)"
        )
        return False, errors, {}

    yyyy = int(doc_date[:4])
    mm = int(doc_date[4:6])
    dd = int(doc_date[6:8])
    if mm < 1 or mm > 12:
        errors.append(f"Invalid month in date ({mm})")
    if dd < 1 or dd > 31:
        errors.append(f"Invalid day in date ({dd})")
    if yyyy < 1990 or yyyy > 2200:
        errors.append(f"Suspicious year in date ({yyyy})")

    parsed = {
        "product": product,
        "variant": variant,
        "code": code,
        "name": name,
        "version": version,
        "date": doc_date,
        "ext": ext.lower(),
    }
    return len(errors) == 0, errors, parsed


def _sanitize_name_segment(raw: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9-]+", "-", raw.strip().replace("_", "-")).strip("-")
    return clean or "Document"


def _normalize_version(raw: str) -> str:
    v = raw.strip().lstrip("vV")
    m = re.match(r"^(\d+)(?:\.(\d+))?", v)
    if not m:
        return "1.0"
    major = m.group(1)
    minor = m.group(2) if m.group(2) is not None else "0"
    return f"{major}.{minor}"


def _normalize_date(raw: str) -> str:
    digits = re.sub(r"[^0-9]", "", raw or "")
    if len(digits) == 8:
        return digits
    return date.today().strftime("%Y%m%d")


def build_docms_filename(
    product: str,
    code: str,
    name: str,
    version: str,
    doc_date: str,
    ext: str = "pdf",
    variant: str | None = None,
    variant_in_name: bool = False,
    lang_suffix: str | None = None,
) -> str:
    prod_clean = re.sub(r"[^A-Za-z0-9_-]+", "_", product.strip()).strip("_") or "Product"
    code_clean = re.sub(r"[^A-Z0-9]+", "", code.strip().upper()) or "DOC"
    name_clean = _sanitize_name_segment(name)
    var_clean = _sanitize_name_segment(variant) if variant else None

    if var_clean and variant_in_name:
        if not name_clean.lower().startswith(var_clean.lower() + "-"):
            name_clean = f"{var_clean}-{name_clean}"
        var_clean = None

    if lang_suffix:
        ls = lang_suffix.strip().upper()
        if ls in ("ID", "EN") and not name_clean.upper().endswith(f"-{ls}"):
            name_clean = f"{name_clean}-{ls}"

    ver = _normalize_version(version)
    dt = _normalize_date(doc_date)
    ext_clean = ext.strip().lstrip(".").lower() or "pdf"

    if var_clean:
        return f"{prod_clean}_{var_clean}_{code_clean}_{name_clean}_v{ver}_{dt}.{ext_clean}"
    return f"{prod_clean}_{code_clean}_{name_clean}_v{ver}_{dt}.{ext_clean}"


def find_chrome() -> str:
    for candidate in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        path = shutil.which(candidate)
        if path:
            return path
    raise RuntimeError("Google Chrome or Chromium not found in PATH.")


def _strip_yaml_inline_comment(val: str) -> str:
    """Strip unquoted `# ...` YAML comments while preserving `#` inside quotes."""
    val = val.strip()
    if not val:
        return ""
    if val[0] in ('"', "'"):
        q = val[0]
        i = 1
        while i < len(val):
            if val[i] == "\\" and q == '"' and i + 1 < len(val):
                i += 2
                continue
            if val[i] == q:
                return val[1:i]
            i += 1
        return val[1:]
    # Unquoted value: strip `#` preceded by whitespace (or leading `#`)
    if val.startswith("#"):
        return ""
    m = re.search(r"\s+#", val)
    if m:
        val = val[: m.start()].rstrip()
    return val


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
                if ":" in raw and not raw.lstrip().startswith("#"):
                    k, v = raw.split(":", 1)
                    meta[k.strip().lower()] = _strip_yaml_inline_comment(v)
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


def split_md_table_row(row: str) -> list[str]:
    """Split a Markdown table row on unescaped `|`, handling `\\|` and `\\\\|` cleanly."""
    s = row.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        # Count trailing backslashes before final |
        bs = len(s) - 1 - len(s[:-1].rstrip("\\"))
        if bs % 2 == 0:
            s = s[:-1]

    cells = []
    buf = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch == "\\" and i + 1 < n and s[i + 1] == "|":
            buf.append("|")
            i += 2
            continue
        if ch == "|" :
            cells.append("".join(buf).strip())
            buf = []
            i += 1
            continue
        buf.append(ch)
        i += 1
    cells.append("".join(buf).strip())
    return cells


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
        lambda m: f'<a href="{html.escape(html.unescape(m.group(2).strip()), quote=True)}">{m.group(1)}</a>',
        escaped,
    )
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)

    for idx, span in enumerate(code_spans):
        escaped = escaped.replace(f"\x00CODE{idx}\x00", span)
    return escaped


def md_to_html_body(md_text: str, base_dir: Path) -> tuple[str, bool, list[tuple[int, str, str]]]:
    lines = md_text.splitlines()
    out = []
    i = 0
    has_mermaid = False
    toc_entries: list[tuple[int, str, str]] = []
    sec_counter = 0

    while i < len(lines):
        line = lines[i]

        if line.strip() in ("<!-- pagebreak -->", "\\newpage"):
            out.append('<div class="page-break"></div>')
            i += 1
            continue

        fence_match = re.match(r"^\s*```(\w*)\s*$", line)
        if fence_match:
            lang = fence_match.group(1).lower()
            i += 1
            code_lines = []
            while i < len(lines) and not re.match(r"^\s*```\s*$", lines[i]):
                code_lines.append(lines[i])
                i += 1
            i += 1
            code_content = textwrap.dedent("\n".join(code_lines))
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
            raw_heading = h_match.group(2).strip()
            content = inline_format(raw_heading, base_dir)
            if level in (2, 3):
                sec_counter += 1
                anchor_id = f"sec-{sec_counter}"
                plain_heading = re.sub(r"`([^`]+)`", r"\1", raw_heading)
                plain_heading = re.sub(r"\*\*([^*]+)\*\*", r"\1", plain_heading)
                plain_heading = re.sub(r"\*([^*]+)\*", r"\1", plain_heading)
                toc_entries.append((level, plain_heading, anchor_id))
                out.append(f'<h{level} id="{anchor_id}">{content}</h{level}>')
            else:
                out.append(f"<h{level}>{content}</h{level}>")
            i += 1
            continue

        if "|" in line and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:-]+\|", lines[i + 1]):
            headers = split_md_table_row(line)
            i += 2
            rows = []
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                rows.append(split_md_table_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{inline_format(h, base_dir)}</th>" for h in headers)
            tbody = ""
            for r in rows:
                cells = ""
                for c in r:
                    cell_html = inline_format(c, base_dir)
                    cls = ' class="nowrap"' if re.match(r"^`?\d{4}-\d{2}-\d{2}`?$", c.strip()) else ""
                    cells += f"<td{cls}>{cell_html}</td>"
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
            and not re.match(r"^(#{1,6}\s|\s*```|---+\s*$|\s*[-*+]\s+|\s*\d+\.\s+|\s*>)", lines[i])
        ):
            para_lines.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline_format(' '.join(para_lines), base_dir)}</p>")

    return "\n".join(out), has_mermaid, toc_entries


def css_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"')


def image_data_uri(img_path: Path | None) -> str:
    if not img_path or not img_path.exists():
        return ""
    ext = img_path.suffix.lower().lstrip(".")
    mime = "image/svg+xml" if ext == "svg" else f"image/{'jpeg' if ext in ('jpg', 'jpeg') else ext}"
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def build_toc_html(toc_entries: list[tuple[int, str, str]], is_id: bool) -> str:
    if not toc_entries:
        return ""
    toc_title = "Daftar Isi" if is_id else "Table of Contents"
    toc_subtitle = (
        "Ringkasan struktur bagian dan subbagian dokumen."
        if is_id
        else "Overview of document sections and subsections."
    )
    items_html = []
    for level, text, anchor_id in toc_entries:
        cls = "toc-item toc-h2" if level == 2 else "toc-item toc-h3"
        items_html.append(
            f'<li class="{cls}"><a href="#{html.escape(anchor_id)}">{html.escape(text)}</a></li>'
        )
    return f"""
<section class="toc-page">
  <div class="toc-header">
    <h1 class="toc-title">{html.escape(toc_title)}</h1>
    <p class="toc-subtitle">{html.escape(toc_subtitle)}</p>
  </div>
  <ul class="toc-list">
    {"".join(items_html)}
  </ul>
</section>"""


def extract_summary_fallback(md_text: str) -> str:
    for block in re.split(r"\n\s*\n", md_text):
        s = block.strip()
        if not s or s.startswith(("#", "```", "|", ">", "-", "*", "+")) or re.match(r"^\d+\.", s):
            continue
        clean = re.sub(r"`([^`]+)`", r"\1", s)
        clean = re.sub(r"\*\*([^*]+)\*\*", r"\1", clean)
        clean = re.sub(r"\*([^*]+)\*", r"\1", clean)
        clean = re.sub(r"\s+", " ", clean).strip()
        if len(clean) > 30:
            return clean[:280].rstrip(" ,;:") + ("..." if len(clean) > 280 else "")
    return ""


ACCENT_PRESETS = {
    "blue": "#2563eb",
    "emerald": "#10b981",
    "green": "#10b981",
    "violet": "#7c3aed",
    "purple": "#7c3aed",
    "amber": "#d97706",
    "orange": "#d97706",
    "rose": "#e11d48",
    "red": "#e11d48",
    "cyan": "#0891b2",
    "teal": "#0891b2",
    "slate": "#475569",
    "zinc": "#52525b",
}


def _hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _mix(rgb1: tuple[int, int, int], rgb2: tuple[int, int, int], t: float) -> str:
    r = round(rgb1[0] * (1 - t) + rgb2[0] * t)
    g = round(rgb1[1] * (1 - t) + rgb2[1] * t)
    b = round(rgb1[2] * (1 - t) + rgb2[2] * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def resolve_palette(theme: str, accent_raw: str) -> dict[str, str]:
    is_dark = theme.strip().lower() == "dark"
    raw = accent_raw.strip().lower()
    accent = ACCENT_PRESETS.get(raw, raw if re.match(r"^#([0-9a-f]{3}|[0-9a-f]{6})$", raw) else "#2563eb")
    rgb = _hex_to_rgb(accent)
    accent_dark = _mix(rgb, (0, 0, 0), 0.35)
    accent_light = _mix(rgb, (255, 255, 255), 0.38)
    if is_dark:
        return {
            "is_dark": "1",
            "bg": "#0b1120",
            "surface": "#111827",
            "surface_alt": "#1e293b",
            "border": "#1f2937",
            "text": "#e2e8f0",
            "heading": "#f8fafc",
            "muted": "#94a3b8",
            "accent": accent_light,
            "accent_bar": accent,
            "accent_dark": accent_dark,
            "accent_light": accent_light,
            "badge_bg": _mix(rgb, (11, 17, 32), 0.8),
            "badge_border": _mix(rgb, (11, 17, 32), 0.45),
            "badge_text": accent_light,
            "code_bg": "#1e293b",
            "even_row": "#0f172a",
        }
    return {
        "is_dark": "0",
        "bg": "#ffffff",
        "surface": "#f8fafc",
        "surface_alt": "#f1f5f9",
        "border": "#e2e8f0",
        "text": "#1e293b",
        "heading": "#0f172a",
        "muted": "#64748b",
        "accent": accent,
        "accent_bar": accent,
        "accent_dark": accent_dark,
        "accent_light": accent_light,
        "badge_bg": _mix(rgb, (255, 255, 255), 0.9),
        "badge_border": _mix(rgb, (255, 255, 255), 0.7),
        "badge_text": accent_dark,
        "code_bg": "#f1f5f9",
        "even_row": "#fafbfc",
    }


def build_html(
    title: str,
    subtitle: str,
    author: str,
    version: str,
    doc_date: str,
    badge: str,
    doc_type_label: str,
    audience: str,
    classification: str,
    summary: str,
    header_text: str,
    footer_text: str,
    logo_uri: str,
    show_cover: bool,
    show_toc: bool,
    toc_entries: list[tuple[int, str, str]],
    body: str,
    has_mermaid: bool,
    lang: str = "en",
    palette: dict[str, str] | None = None,
    orientation: str = "portrait",
    layout: str = "standard",
    mermaid_js_content: str | None = None,
) -> str:
    p = palette or resolve_palette("light", "#2563eb")
    is_dark = p["is_dark"] == "1"
    is_id = lang.lower().startswith("id")
    orient = "landscape" if orientation.strip().lower() == "landscape" else "portrait"
    lay = layout.strip().lower() if layout.strip().lower() in ("standard", "brochure", "datasheet") else "standard"

    effective_cover = show_cover and lay == "standard"
    effective_toc = show_toc and lay == "standard"

    page_label = "Halaman" if is_id else "Page"
    of_label = "dari" if is_id else "of"
    lbl_author = "Penyusun" if is_id else "Author"
    lbl_version = "Versi" if is_id else "Version"
    lbl_date = "Tanggal" if is_id else "Date"
    lbl_type = "Tipe Dokumen" if is_id else "Document Type"
    lbl_audience = "Target Pembaca" if is_id else "Audience"
    lbl_class = "Klasifikasi" if is_id else "Classification"
    lbl_summary = "Ringkasan Dokumen" if is_id else "Document Summary"
    lbl_scope = "Cakupan Bahasan" if is_id else "Document Scope"
    notice_text = (
        "Dokumen standar DocMS. Pastikan kredensial lingkungan telah disamarkan dan bagian bertanda [TBD] telah dilengkapi sebelum status Released."
        if is_id
        else "DocMS standardized document. Verify all environment secrets are redacted and [TBD] fields are resolved before Released status."
    )

    mermaid_script = ""
    if has_mermaid:
        m_theme = "'dark'" if is_dark else "'base'"
        if mermaid_js_content:
            safe_js = re.sub(r"</script", r"<\\/script", mermaid_js_content, flags=re.IGNORECASE)
            mermaid_loader = f"<script>\n{safe_js}\n</script>"
        else:
            mermaid_loader = '<script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>'
        mermaid_script = f"""
{mermaid_loader}
<script>
  if (window.mermaid) {{
    mermaid.initialize({{
      startOnLoad: true,
      theme: {m_theme},
      flowchart: {{ useMaxWidth: true }},
      sequence: {{ useMaxWidth: true }},
      themeVariables: {{
        primaryColor: '{p["surface"]}',
        primaryTextColor: '{p["heading"]}',
        primaryBorderColor: '{p["accent"]}',
        lineColor: '{p["muted"]}',
        secondaryColor: '{p["surface_alt"]}',
        tertiaryColor: '{p["bg"]}'
      }}
    }});
  }}
</script>"""

    cover_html = ""
    first_page_css = ""
    if effective_cover:
        cover_height = "210mm" if orient == "landscape" else "297mm"
        first_page_css = """
  @page :first {
    margin: 0;
    @bottom-left { content: none; border: none; }
    @bottom-right { content: none; border: none; }
  }"""
        logo_cover = f'<img class="cover-logo" src="{logo_uri}" alt="Logo" />' if logo_uri else ""
        subtitle_html = f'<p class="cover-subtitle">{html.escape(subtitle)}</p>' if subtitle else ""
        meta_row1 = "".join([
            f'<div class="meta-item"><span class="meta-label">{lbl_author}</span><span class="meta-val">{html.escape(author)}</span></div>',
            f'<div class="meta-item"><span class="meta-label">{lbl_version}</span><span class="meta-val">{html.escape(version)}</span></div>',
            f'<div class="meta-item"><span class="meta-label">{lbl_date}</span><span class="meta-val">{html.escape(doc_date)}</span></div>',
        ])
        meta_row2 = "".join([
            f'<div class="meta-item"><span class="meta-label">{lbl_type}</span><span class="meta-val">{html.escape(doc_type_label)}</span></div>',
            f'<div class="meta-item"><span class="meta-label">{lbl_audience}</span><span class="meta-val">{html.escape(audience)}</span></div>',
            f'<div class="meta-item"><span class="meta-label">{lbl_class}</span><span class="meta-val">{html.escape(classification)}</span></div>',
        ])
        summary_html = (
            f'<div class="cover-summary"><div class="cover-summary-label">{lbl_summary}</div>'
            f'<p class="cover-summary-text">{html.escape(summary)}</p></div>'
            if summary
            else ""
        )
        h2_titles = [text for level, text, _ in toc_entries if level == 2][:8]
        scope_html = ""
        if h2_titles:
            scope_items = "".join(
                f'<div class="cover-scope-item"><span class="scope-dot"></span>{html.escape(t)}</div>'
                for t in h2_titles
            )
            scope_html = (
                f'<div class="cover-scope"><div class="cover-summary-label">{lbl_scope}</div>'
                f'<div class="cover-scope-grid">{scope_items}</div></div>'
            )
        cover_html = f"""
<section class="cover-page" style="height: {cover_height};">
  <div class="cover-top-bar"></div>
  <div class="cover-inner">
    {logo_cover}
    <div class="cover-badge">{html.escape(badge)}</div>
    <h1 class="cover-title">{html.escape(title)}</h1>
    {subtitle_html}
    <div class="cover-divider"></div>
    <div class="cover-meta">
      <div class="meta-row">{meta_row1}</div>
      <div class="meta-row meta-row-second">{meta_row2}</div>
    </div>
    {summary_html}
    {scope_html}
  </div>
  <div class="cover-bottom">
    <div class="cover-notice">{html.escape(notice_text)}</div>
    <div class="cover-footer-bar"><span>{html.escape(footer_text)}</span></div>
  </div>
</section>"""

    hero_banner_html = ""
    if lay in ("brochure", "datasheet"):
        logo_inline = f'<img class="hero-logo" src="{logo_uri}" alt="Logo" />' if logo_uri else ""
        sub_inline = f'<p class="hero-subtitle">{html.escape(subtitle)}</p>' if subtitle else ""
        hero_banner_html = f"""
<section class="compact-hero">
  <div class="hero-top">
    {logo_inline}
    <span class="cover-badge">{html.escape(badge)} · {html.escape(version)}</span>
  </div>
  <h1 class="hero-title">{html.escape(title)}</h1>
  {sub_inline}
</section>"""

    logo_hdr = f'<td class="rh-logo"><img src="{logo_uri}" alt="Logo" /></td>' if logo_uri else ""
    toc_html = build_toc_html(toc_entries, is_id) if effective_toc else ""
    doc_end_label = "Akhir Dokumen" if is_id else "End of Document"
    page_size_css = "A4 landscape" if orient == "landscape" else "A4"
    page_margin_css = "12mm 14mm 16mm 14mm" if orient == "landscape" else "14mm 16mm 18mm 16mm"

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
    size: {page_size_css};
    margin: {page_margin_css};
    background: {p["bg"]};
    @bottom-left {{
      content: "{css_escape(footer_text)}";
      font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 8pt;
      color: {p["muted"]};
      border-top: 1px solid {p["border"]};
      padding-top: 2.5mm;
    }}
    @bottom-right {{
      content: "{css_escape(page_label)} " counter(page) " {css_escape(of_label)} " counter(pages);
      white-space: nowrap;
      font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      font-size: 8pt;
      font-weight: 600;
      color: {p["accent"]};
      border-top: 1px solid {p["border"]};
      padding-top: 2.5mm;
    }}
  }}
  {first_page_css}

  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    font-size: 9.8pt;
    line-height: 1.56;
    color: {p["text"]};
    background: {p["bg"]};
    margin: 0;
  }}

  .cover-page {{ display: flex; flex-direction: column; justify-content: space-between; background: {p["bg"]}; page-break-after: always; }}
  .cover-top-bar {{ height: 6px; background: linear-gradient(90deg, {p["accent_dark"]} 0%, {p["accent_bar"]} 60%, {p["accent_light"]} 100%); }}
  .cover-inner {{ padding: 24mm 20mm 14mm 20mm; flex: 1; }}
  .cover-logo {{ height: 48px; width: auto; display: block; margin-bottom: 16px; }}
  .cover-badge {{
    display: inline-block; background: {p["badge_bg"]}; color: {p["badge_text"]};
    border: 1px solid {p["badge_border"]}; font-size: 8pt; font-weight: 700;
    letter-spacing: 0.08em; padding: 4px 11px; border-radius: 999px; margin-bottom: 14px;
  }}
  .cover-title {{ font-size: 26pt; font-weight: 800; line-height: 1.18; color: {p["heading"]}; margin: 0 0 10px 0; border: none; padding: 0; }}
  .cover-subtitle {{ font-size: 11.5pt; color: {p["muted"]}; margin: 0 0 18px 0; max-width: 88%; }}
  .cover-divider {{ width: 56px; height: 3.5px; background: {p["accent"]}; border-radius: 2px; margin: 14px 0 20px 0; }}
  .cover-meta {{ background: {p["surface"]}; border: 1px solid {p["border"]}; border-left: 4px solid {p["accent"]}; border-radius: 6px; padding: 14px 18px; }}
  .meta-row {{ display: table; width: 100%; table-layout: fixed; }}
  .meta-row-second {{ margin-top: 10px; padding-top: 10px; border-top: 1px solid {p["border"]}; }}
  .meta-item {{ display: table-cell; padding-right: 14px; vertical-align: top; }}
  .meta-label {{ display: block; font-size: 7.5pt; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: {p["muted"]}; }}
  .meta-val {{ display: block; font-size: 9.8pt; font-weight: 600; color: {p["heading"]}; margin-top: 2px; }}
  .cover-summary {{ margin-top: 16px; padding: 12px 16px; background: {p["bg"]}; border: 1px solid {p["border"]}; border-radius: 6px; }}
  .cover-summary-label {{ font-size: 7.5pt; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: {p["accent"]}; margin-bottom: 5px; }}
  .cover-summary-text {{ font-size: 9.2pt; line-height: 1.52; color: {p["text"]}; margin: 0; }}
  .cover-scope {{ margin-top: 12px; padding: 12px 16px; background: {p["surface"]}; border: 1px solid {p["border"]}; border-radius: 6px; }}
  .cover-scope-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px 16px; margin-top: 6px; }}
  .cover-scope-item {{ font-size: 8.6pt; color: {p["text"]}; display: flex; align-items: center; gap: 7px; }}
  .scope-dot {{ width: 6px; height: 6px; border-radius: 50%; background: {p["accent"]}; flex-shrink: 0; }}
  .cover-bottom {{ margin-top: auto; }}
  .cover-notice {{ padding: 0 20mm 10px 20mm; font-size: 8pt; color: {p["muted"]}; line-height: 1.45; }}
  .cover-footer-bar {{ padding: 12px 20mm; background: {p["surface"]}; border-top: 1px solid {p["border"]}; color: {p["muted"]}; font-size: 8.5pt; font-weight: 500; }}

  /* Compact hero for Brochure & Datasheet layouts */
  .compact-hero {{
    background: linear-gradient(135deg, {p["surface"]} 0%, {p["surface_alt"]} 100%);
    border: 1px solid {p["border"]};
    border-top: 4px solid {p["accent"]};
    border-radius: 8px;
    padding: 16px 20px;
    margin-bottom: 14px;
  }}
  .hero-top {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 8px; }}
  .hero-logo {{ height: 32px; width: auto; }}
  .hero-title {{ font-size: 20pt; font-weight: 800; color: {p["heading"]}; border: none; padding: 0; margin: 0 0 6px 0; }}
  .hero-subtitle {{ font-size: 10.5pt; color: {p["muted"]}; margin: 0; }}

  body.layout-brochure h2 {{ border-bottom: 2px solid {p["accent"]}; font-size: 12.5pt; margin-top: 14px; }}
  body.layout-brochure ul {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6px 16px; padding-left: 18px; }}
  body.layout-datasheet {{ font-size: 9pt; line-height: 1.45; }}
  body.layout-datasheet main.content table {{ font-size: 8.4pt; margin: 6px 0 10px 0; }}
  body.layout-datasheet main.content th, body.layout-datasheet main.content td {{ padding: 4px 7px; }}

  table.doc-shell {{ width: 100%; border-collapse: collapse; margin: 0; }}
  table.doc-shell > thead {{ display: table-header-group; }}
  table.doc-shell > thead > tr > td.shell-head-cell {{ border: none; padding: 0 0 5mm 0; background: transparent; }}
  table.doc-shell > tbody > tr > td.shell-body-cell {{ border: none; padding: 0; }}
  table.running-header {{ width: 100%; border-collapse: collapse; margin: 0; }}
  table.running-header td {{ border: none; border-bottom: 1.5px solid {p["border"]}; padding: 0 0 4px 0; vertical-align: middle; background: transparent; }}
  table.running-header td.rh-logo {{ width: 32px; padding-right: 8px; }}
  table.running-header td.rh-logo img {{ height: 22px; width: auto; display: block; }}
  table.running-header td.rh-left {{ font-size: 8.5pt; font-weight: 600; color: {p["text"]}; text-align: left; }}
  table.running-header td.rh-right {{ font-size: 8.5pt; font-weight: 600; color: {p["accent"]}; text-align: right; white-space: nowrap; }}

  h1 {{ font-size: 17pt; font-weight: 800; color: {p["heading"]}; border-bottom: 2px solid {p["accent"]}; padding-bottom: 6px; margin: 0 0 12px 0; }}
  h2 {{ font-size: 13pt; font-weight: 700; color: {p["heading"]}; border-bottom: 1px solid {p["border"]}; padding-bottom: 4px; margin: 18px 0 8px 0; page-break-after: avoid; }}
  h3 {{ font-size: 10.8pt; font-weight: 700; color: {p["text"]}; margin: 13px 0 6px 0; page-break-after: avoid; }}
  p, ul, ol {{ margin: 7px 0; }}
  li {{ margin: 3px 0; }}
  a {{ color: {p["accent"]}; text-decoration: none; }}
  code {{ font-family: "JetBrains Mono", ui-monospace, Menlo, Consolas, monospace; font-size: 8.4pt; background: {p["code_bg"]}; color: {p["heading"]}; padding: 1.5px 5px; border-radius: 4px; border: 1px solid {p["border"]}; }}
  pre {{ background: {p["surface"]}; color: {p["text"]}; border: 1px solid {p["border"]}; border-left: 3px solid {p["accent"]}; border-radius: 6px; padding: 10px 13px; overflow-x: auto; white-space: pre-wrap; word-break: break-word; page-break-inside: avoid; }}
  pre code {{ background: transparent; color: {p["text"]}; border: none; padding: 0; font-size: 8.4pt; }}
  main.content table {{ width: 100%; border-collapse: collapse; margin: 10px 0 14px 0; font-size: 8.8pt; }}
  main.content thead {{ display: table-header-group; }}
  main.content tr {{ page-break-inside: avoid; }}
  main.content th, main.content td {{ border: 1px solid {p["border"]}; padding: 5px 8px; text-align: left; vertical-align: top; overflow-wrap: break-word; }}
  main.content td.nowrap {{ white-space: nowrap; }}
  main.content th {{ background: {p["surface_alt"]}; color: {p["heading"]}; font-weight: 700; border-bottom: 2px solid {p["accent"]}; }}
  main.content tbody tr:nth-child(even) {{ background: {p["even_row"]}; }}
  blockquote {{ border-left: 3px solid {p["accent"]}; background: {p["surface"]}; margin: 10px 0; padding: 8px 12px; border-radius: 0 6px 6px 0; page-break-inside: avoid; }}
  figure {{ margin: 10px 0; text-align: center; page-break-inside: avoid; }}
  figure img {{ max-width: 100%; max-height: 380px; border: 1px solid {p["border"]}; border-radius: 6px; }}
  figcaption {{ font-size: 8.3pt; color: {p["muted"]}; margin-top: 4px; }}
  .mermaid {{ margin: 12px 0; padding: 10px; background: {p["bg"]}; border: 1px solid {p["border"]}; border-radius: 6px; text-align: center; page-break-inside: avoid; overflow: hidden; }}
  .mermaid svg {{ max-width: 100%; max-height: 175mm; width: auto; height: auto; }}
  .page-break {{ page-break-after: always; }}
  .doc-end {{ margin-top: 24px; text-align: center; font-size: 8.5pt; color: {p["muted"]}; letter-spacing: 0.06em; text-transform: uppercase; }}
  .toc-page {{ page-break-after: always; padding-top: 4px; }}
  .toc-title {{ font-size: 17pt; font-weight: 800; color: {p["heading"]}; border-bottom: 2px solid {p["accent"]}; padding-bottom: 6px; margin: 0 0 6px 0; }}
  .toc-subtitle {{ font-size: 9.2pt; color: {p["muted"]}; margin: 0 0 12px 0; }}
  .toc-list {{ list-style: none; padding: 0; margin: 0; }}
  .toc-item {{ border-bottom: 1px dotted {p["border"]}; padding: 5px 0; page-break-inside: avoid; }}
  .toc-item a {{ color: {p["heading"]}; text-decoration: none; display: block; }}
  .toc-h2 {{ font-size: 10pt; font-weight: 700; margin-top: 4px; }}
  .toc-h3 {{ font-size: 8.8pt; padding-left: 18px; color: {p["text"]}; }}
</style>
</head>
<body class="layout-{lay}">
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
{hero_banner_html}
{toc_html}
{body}
          <div class="doc-end">— {html.escape(doc_end_label)} —</div>
        </main>
      </td>
    </tr>
  </tbody>
</table>
{mermaid_script}
</body>
</html>
"""


def validate_directory(
    root_dir: Path,
    known_products: list[str] | None = None,
) -> tuple[bool, list[str], list[str]]:
    """Validate all `.pdf` and `.zip` deliverables under the 5 DocMS pack subdirectories."""
    root_dir = Path(root_dir).resolve()
    if not root_dir.exists() or not root_dir.is_dir():
        return False, [], [f"Directory not found: {root_dir}"]

    products = known_products if known_products is not None else KNOWN_DOCMS_PRODUCTS
    valid_files: list[str] = []
    errors: list[str] = []

    for pack in DOCMS_PACK_DIRS:
        pack_dir = root_dir / pack
        if not pack_dir.exists():
            continue
        for f in sorted(pack_dir.rglob("*")):
            if not f.is_file() or f.suffix.lower() not in (".pdf", ".zip"):
                continue
            rel = str(f.relative_to(root_dir))
            if f.stat().st_size == 0:
                errors.append(f"{rel}: empty (0 bytes)")
                continue
            ok, errs, _ = validate_docms_name(f.name, known_products=products)
            if not ok:
                errors.append(f"{rel}: {'; '.join(errs)}")
            else:
                valid_files.append(rel)

    if not valid_files and not errors:
        errors.append(f"No DocMS deliverables (.pdf/.zip) found under {root_dir}")

    return len(errors) == 0, valid_files, errors


def package_zip(
    source_dir: Path,
    out_zip: Path,
    known_products: list[str] | None = None,
) -> tuple[Path, list[str], list[str]]:
    """Bundle only valid `.pdf` and `PCB` `.zip` deliverables under the 5 pack folders."""
    source_dir = Path(source_dir).resolve()
    out_zip = Path(out_zip).resolve()
    products = known_products if known_products is not None else KNOWN_DOCMS_PRODUCTS

    ok, valid_files, errors = validate_directory(source_dir, known_products=products)
    if not ok:
        raise ValueError("Cannot package invalid DocMS directory:\n" + "\n".join(errors))

    included: list[str] = []
    warnings: list[str] = []
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in valid_files:
            fpath = source_dir / rel
            _, _, parsed = validate_docms_name(fpath.name, known_products=products)
            if fpath.suffix.lower() == ".zip" and parsed.get("code") != "PCB":
                continue
            if parsed.get("variant"):
                warnings.append(
                    f"{rel}: uses [Variant] token '{parsed['variant']}' — DocMS server bulk import omits knownProducts; "
                    "use single-file upload with variant selection or re-export with --variant-in-name."
                )
            elif parsed.get("product") not in products and "_" in str(parsed.get("product", "")):
                warnings.append(
                    f"{rel}: parsed product '{parsed['product']}' is not in default KNOWN_DOCMS_PRODUCTS and contains '_' — "
                    "if this includes a variant, DocMS bulk import may misread the product slug (use --variant-in-name)."
                )
            zf.write(fpath, arcname=rel)
            included.append(rel)
    return out_zip, included, warnings


def _select_content_md(md_no_fm: str, md_body: str, show_cover: bool, layout: str) -> str:
    """Strip leading `# Title` when Cover Page or compact hero banner already renders the title."""
    if show_cover or layout in ("brochure", "datasheet"):
        return md_body
    return md_no_fm


def resolve_output_pdf(md_path: Path, output_pdf_arg: str | None, args: argparse.Namespace) -> Path:
    if output_pdf_arg:
        return Path(output_pdf_arg).resolve()
    raw_md = md_path.read_text(encoding="utf-8")
    meta, _ = parse_frontmatter(raw_md)
    prod = meta.get("docms_product")
    code = meta.get("docms_code")
    if prod and code:
        name = meta.get("docms_name") or code
        version = args.version or meta.get("docms_version") or meta.get("version") or "v1.0"
        doc_date = meta.get("docms_date") or meta.get("date") or date.today().strftime("%Y%m%d")
        variant = meta.get("docms_variant") or None
        lang_suffix = None
        m_lang = re.search(r"-(ID|EN)(?=_v\d+\.\d+_)", md_path.stem, re.IGNORECASE)
        if m_lang:
            lang_suffix = m_lang.group(1).upper()
        filename = build_docms_filename(
            product=prod,
            code=code,
            name=name,
            version=version,
            doc_date=doc_date,
            ext="pdf",
            variant=variant,
            variant_in_name=bool(getattr(args, "variant_in_name", False)),
            lang_suffix=lang_suffix,
        )
        return md_path.with_name(filename).resolve()
    return md_path.with_suffix(".pdf").resolve()


def convert(md_path: Path, pdf_path: Path, args: argparse.Namespace) -> None:
    chrome = find_chrome()
    raw_md = md_path.read_text(encoding="utf-8")
    meta, md_no_fm = parse_frontmatter(raw_md)
    h1_title, md_body = extract_first_h1(md_no_fm)

    if not getattr(args, "allow_nonstandard_name", False) and (meta.get("docms_product") or meta.get("docms_code")):
        ok, errs, _ = validate_docms_name(pdf_path.name, known_products=KNOWN_DOCMS_PRODUCTS)
        if not ok:
            raise ValueError(f"Output PDF filename '{pdf_path.name}' violates DocMS convention: {'; '.join(errs)}")

    lang = (args.lang or meta.get("lang") or "id").lower()
    is_id = lang.startswith("id")
    orientation = args.orientation or meta.get("orientation") or "portrait"
    layout = args.layout or meta.get("layout") or "standard"

    title = args.title or meta.get("title") or h1_title or md_path.stem
    subtitle = args.subtitle or meta.get("subtitle") or ""
    author = args.author or meta.get("author") or "PT Graha Sumber Prima Elektronik (GSPE)"
    version = args.version or meta.get("docms_version") or meta.get("version") or "v1.0"
    doc_date = meta.get("docms_date") or meta.get("date") or date.today().isoformat()
    badge = meta.get("badge") or (meta.get("docms_pack") or ("DOKUMEN DOCMS" if is_id else "DOCMS DOCUMENTATION")).replace("_", " ").upper()
    doc_type_label = meta.get("doc_type") or (f"{meta.get('docms_name', 'Document')} ({meta.get('docms_code', 'DOC')})" if meta.get("docms_code") else "Technical Docs")
    audience = meta.get("audience") or ("Tim Engineering & Operasional" if is_id else "Engineering & Operations")
    classification = meta.get("classification") or "Internal"
    summary = meta.get("summary") or meta.get("description") or extract_summary_fallback(md_body)
    header_text = args.header or meta.get("header") or title
    footer_text = args.footer or meta.get("footer") or "PT Graha Sumber Prima Elektronik — DocMS"
    show_cover = not args.no_cover and meta.get("cover", "true").lower() != "false"
    show_toc = not args.no_toc and meta.get("toc", "true").lower() != "false"
    theme = args.theme or meta.get("theme") or "light"
    accent = args.accent or meta.get("accent") or "#2563eb"
    palette = resolve_palette(theme, accent)

    logo_arg = args.logo or meta.get("logo")
    logo_path = (md_path.parent / logo_arg).resolve() if (logo_arg and not Path(logo_arg).is_absolute()) else (Path(logo_arg) if logo_arg else None)
    logo_uri = image_data_uri(logo_path)

    mermaid_js_arg = getattr(args, "mermaid_js", None) or os.environ.get("MERMAID_JS_PATH")
    mermaid_js_content = None
    if mermaid_js_arg:
        mp = Path(mermaid_js_arg).expanduser().resolve()
        if not mp.exists():
            raise FileNotFoundError(f"Mermaid JS file not found: {mp}")
        mermaid_js_content = mp.read_text(encoding="utf-8")

    content_md = _select_content_md(md_no_fm, md_body, show_cover=show_cover, layout=layout)
    body, has_mermaid, toc_entries = md_to_html_body(content_md, md_path.parent)
    html_str = build_html(
        title=title,
        subtitle=subtitle,
        author=author,
        version=version,
        doc_date=doc_date,
        badge=badge,
        doc_type_label=doc_type_label,
        audience=audience,
        classification=classification,
        summary=summary,
        header_text=header_text,
        footer_text=footer_text,
        logo_uri=logo_uri,
        show_cover=show_cover,
        show_toc=show_toc,
        toc_entries=toc_entries,
        body=body,
        has_mermaid=has_mermaid,
        lang=lang,
        palette=palette,
        orientation=orientation,
        layout=layout,
        mermaid_js_content=mermaid_js_content,
    )

    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(html_str)
        tmp_path = Path(tmp.name)

    try:
        budget_ms = 10000 if has_mermaid else 5000
        cmd = [
            chrome,
            "--headless",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            f"--virtual-time-budget={budget_ms}",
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
    parser = argparse.ArgumentParser(description="Convert DocMS Markdown to /dev-docs-styled PDF, validate dir, or package ZIP.")
    parser.add_argument("input_md", nargs="?", help="Input Markdown file")
    parser.add_argument("output_pdf", nargs="?", help="Optional output PDF path")
    parser.add_argument("--title", help="Cover title override")
    parser.add_argument("--subtitle", help="Cover subtitle")
    parser.add_argument("--author", help="Author metadata")
    parser.add_argument("--version", help="Version label (e.g., v1.0)")
    parser.add_argument("--header", help="Running header text")
    parser.add_argument("--footer", help="Running footer text")
    parser.add_argument("--logo", help="Optional custom logo path")
    parser.add_argument("--lang", choices=["id", "en"], help="Document language")
    parser.add_argument("--theme", choices=["light", "dark"], help="Color theme")
    parser.add_argument("--accent", help="Accent hex or preset")
    parser.add_argument("--orientation", choices=["portrait", "landscape"], help="Page orientation")
    parser.add_argument("--layout", choices=["standard", "brochure", "datasheet"], help="Document layout mode")
    parser.add_argument("--variant-in-name", action="store_true", help="Place variant inside [Name] for DocMS bulk-import compatibility")
    parser.add_argument("--mermaid-js", help="Optional local mermaid.min.js path")
    parser.add_argument("--no-cover", action="store_true", help="Disable cover page")
    parser.add_argument("--no-toc", action="store_true", help="Disable TOC page")
    parser.add_argument("--allow-nonstandard-name", action="store_true", help="Bypass DocMS filename validation")
    parser.add_argument("--validate-dir", help="Validate all DocMS deliverables under a pack directory")
    parser.add_argument("--package-zip", help="Output ZIP path for DocMS bulk-import deliverables")
    parser.add_argument("--source-dir", help="Source pack directory for --package-zip")
    args = parser.parse_args()

    if args.validate_dir:
        ok, valid_files, errors = validate_directory(Path(args.validate_dir))
        print(f"Valid deliverables: {len(valid_files)}")
        for vf in valid_files:
            print(f"  [OK] {vf}")
        if errors:
            print(f"Errors: {len(errors)}", file=sys.stderr)
            for err in errors:
                print(f"  [ERR] {err}", file=sys.stderr)
            sys.exit(1)
        return

    if args.package_zip:
        if not args.source_dir:
            print("Error: --source-dir is required with --package-zip", file=sys.stderr)
            sys.exit(1)
        try:
            zip_path, included, warnings = package_zip(Path(args.source_dir), Path(args.package_zip))
        except ValueError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            sys.exit(1)
        print(f"Packaged {len(included)} deliverable(s) into {zip_path}")
        for w in warnings:
            print(f"[WARN] {w}", file=sys.stderr)
        return

    if not args.input_md:
        parser.error("input_md is required unless --validate-dir or --package-zip is used")

    md_path = Path(args.input_md).resolve()
    if not md_path.exists():
        print(f"Error: Markdown file not found: {md_path}", file=sys.stderr)
        sys.exit(1)

    pdf_path = resolve_output_pdf(md_path, args.output_pdf, args)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    convert(md_path, pdf_path, args)
    print(f"Generated DocMS PDF: {pdf_path} ({pdf_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
