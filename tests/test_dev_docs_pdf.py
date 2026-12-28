import argparse
import importlib.util
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parent.parent / "skills" / "dev-docs" / "scripts" / "md_to_pdf.py"
spec = importlib.util.spec_from_file_location("md_to_pdf", MODULE_PATH)
md_to_pdf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(md_to_pdf)


def _ns(**kwargs):
    defaults = dict(doc_type=None, app_name=None, lang=None, mermaid_js=None)
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


def test_resolve_output_pdf_preserves_dual_language_suffixes(tmp_path):
    fm = "---\ndoc_type: system-overview\napp_name: docms\ndate: 2026-12-28\n---\n# Title\n"
    id_md = tmp_path / "system-overview_docms_2026-12-28_ID.md"
    en_md = tmp_path / "system-overview_docms_2026-12-28_EN.md"
    plain_md = tmp_path / "system-overview_docms_2026-12-28.md"
    for p in (id_md, en_md, plain_md):
        p.write_text(fm, encoding="utf-8")

    assert md_to_pdf.resolve_output_pdf(id_md, None, _ns()).name == "system-overview_docms_2026-12-28_ID.pdf"
    assert md_to_pdf.resolve_output_pdf(en_md, None, _ns()).name == "system-overview_docms_2026-12-28_EN.pdf"
    assert md_to_pdf.resolve_output_pdf(plain_md, None, _ns()).name == "system-overview_docms_2026-12-28.pdf"


def test_table_with_escaped_pipes_keeps_column_count(tmp_path):
    md = "| Field | Type | Notes |\n|---|---|---|\n| `status` | `active \\| idle` | `a \\| b` |\n"
    html_body, _, _ = md_to_pdf.md_to_html_body(md, tmp_path)
    assert html_body.count("<td>") == 3
    assert "active | idle" in html_body
    assert "a | b" in html_body


def test_build_html_inlines_local_mermaid_js_when_provided():
    palette = md_to_pdf.resolve_palette("light", "#2563eb")
    html_str = md_to_pdf.build_html(
        title="Doc", subtitle="", author="Team", version="v1.0", doc_date="2026-12-28",
        badge="DOCS", doc_type_label="System Overview", audience="Eng",
        classification="Internal", summary="Summary", header_text="Doc", footer_text="Footer",
        logo_uri="", show_cover=True, show_toc=False, toc_entries=[],
        body='<div class="mermaid">flowchart LR\nA-->B</div>', has_mermaid=True,
        lang="en", palette=palette, mermaid_js_content="window.mermaid = { initialize() {} };",
    )
    assert "window.mermaid = { initialize() {} };" in html_str
    assert "cdn.jsdelivr.net/npm/mermaid" not in html_str
