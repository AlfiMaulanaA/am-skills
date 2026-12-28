import importlib.util
import zipfile
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parent.parent / "skills" / "iot-docms-pack" / "scripts" / "docms_pdf.py"


def _load():
    spec = importlib.util.spec_from_file_location("docms_pdf", MODULE_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_build_and_validate_docms_filenames_including_dual_and_variant_in_name():
    mod = _load()
    # Standard no-variant
    fn = mod.build_docms_filename("Smart_Rack", "UM", "User_Manual", "v1.0", "2026-12-28")
    assert fn == "Smart_Rack_UM_User-Manual_v1.0_20261228.pdf"
    ok, errs, parsed = mod.validate_docms_name(fn, mod.KNOWN_DOCMS_PRODUCTS)
    assert ok and errs == [] and parsed["product"] == "Smart_Rack" and parsed["code"] == "UM"

    # Dual language encodes -ID / -EN without underscores
    fn_id = mod.build_docms_filename("Smart_Rack", "UM", "User Manual", "1.0", "20261228", lang_suffix="ID")
    assert fn_id == "Smart_Rack_UM_User-Manual-ID_v1.0_20261228.pdf"
    assert mod.validate_docms_name(fn_id, mod.KNOWN_DOCMS_PRODUCTS)[0] is True

    # Variant-in-name parses cleanly even WITHOUT known_products (DocMS bulk-import safe)
    fn_bulk = mod.build_docms_filename("Smart_Rack", "RM", "Register-Map", "v1.0", "20261228", variant="Customer", variant_in_name=True)
    assert fn_bulk == "Smart_Rack_RM_Customer-Register-Map_v1.0_20261228.pdf"
    ok_bulk, _, parsed_bulk = mod.validate_docms_name(fn_bulk, known_products=None)
    assert ok_bulk and parsed_bulk["product"] == "Smart_Rack" and parsed_bulk["code"] == "RM"

    # Invalid names rejected
    bad_ok, bad_errs, _ = mod.validate_docms_name("GSPE-SMARTRACK-UM-001.pdf", mod.KNOWN_DOCMS_PRODUCTS)
    assert not bad_ok and len(bad_errs) > 0
    bad_date_ok, _, _ = mod.validate_docms_name("PTU_UM_Manual_v1.0_20261345.pdf", mod.KNOWN_DOCMS_PRODUCTS)
    assert not bad_date_ok


def test_html_supports_landscape_brochure_datasheet_and_safe_local_mermaid():
    mod = _load()
    palette = mod.resolve_palette("light", "#2563eb")
    html_land = mod.build_html(
        title="Register Map", subtitle="SNMP/Modbus", author="GSPE", version="v1.0", doc_date="2026-12-28",
        badge="05 ENGINEERING SOURCE", doc_type_label="Register Map (RM)", audience="Engineering",
        classification="Internal", summary="Map", header_text="Smart Rack — RM", footer_text="GSPE",
        logo_uri="", show_cover=True, show_toc=True, toc_entries=[(2, "SNMP", "sec-1")],
        body='<div class="mermaid">flowchart LR\nA-->B</div>', has_mermaid=True,
        lang="id", palette=palette, orientation="landscape", layout="standard",
        mermaid_js_content="var s = '</script>'; window.mermaid = {};",
    )
    assert "size: A4 landscape" in html_land
    assert "<\\/script>" in html_land
    assert "cdn.jsdelivr.net" not in html_land

    html_br = mod.build_html(
        title="Smart Rack", subtitle="Edge Monitoring", author="GSPE", version="v1.0", doc_date="2026-12-28",
        badge="01 SALES PACK", doc_type_label="Brochure (BR)", audience="Sales",
        classification="Public", summary="Summary", header_text="Smart Rack", footer_text="GSPE",
        logo_uri="", show_cover=True, show_toc=True, toc_entries=[(2, "Features", "sec-1")],
        body="<h2>Features</h2><p>Compact</p>", has_mermaid=False,
        lang="en", palette=palette, orientation="portrait", layout="brochure",
    )
    assert 'class="layout-brochure"' in html_br
    assert 'class="toc-page"' not in html_br

    html_ds = mod.build_html(
        title="Smart Rack Datasheet", subtitle="Specs", author="GSPE", version="v1.0", doc_date="2026-12-28",
        badge="01 SALES PACK", doc_type_label="Datasheet (DS)", audience="Technical",
        classification="Public", summary="Specs", header_text="Smart Rack", footer_text="GSPE",
        logo_uri="", show_cover=True, show_toc=True, toc_entries=[(2, "Specs", "sec-1")],
        body="<h2>Specs</h2><table><tr><td>Power</td><td>12V</td></tr></table>", has_mermaid=False,
        lang="en", palette=palette, orientation="portrait", layout="datasheet",
    )
    assert 'class="layout-datasheet"' in html_ds
    assert 'class="toc-page"' not in html_ds


def test_validate_dir_and_package_zip_exclude_md_and_catch_bad_files(tmp_path):
    mod = _load()
    pack1 = tmp_path / "01_Sales_Pack"
    pack5 = tmp_path / "05_Engineering_Source"
    assets = tmp_path / "assets"
    for d in (pack1, pack5, assets):
        d.mkdir()
    (tmp_path / "SOURCE_READINESS.md").write_text("# Readiness\n", encoding="utf-8")
    (assets / "01.png").write_bytes(b"png")
    (pack1 / "PTU_BR_Brochure_v1.0_20261228.md").write_text("# BR\n", encoding="utf-8")
    (pack1 / "PTU_BR_Brochure_v1.0_20261228.pdf").write_bytes(b"%PDF-1.4 valid")
    (pack5 / "PTU_PCB_Hardware_v1.0_20261228.zip").write_bytes(b"PK\x03\x04")

    ok, valid_files, errors = mod.validate_directory(tmp_path)
    assert ok and errors == [] and len(valid_files) == 2

    out_zip = tmp_path / "ptu-pack.zip"
    _, included, _ = mod.package_zip(tmp_path, out_zip)
    assert sorted(included) == [
        "01_Sales_Pack/PTU_BR_Brochure_v1.0_20261228.pdf",
        "05_Engineering_Source/PTU_PCB_Hardware_v1.0_20261228.zip",
    ]
    with zipfile.ZipFile(out_zip) as zf:
        assert sorted(zf.namelist()) == sorted(included)

    # Now add a 0-byte file and an invalid filename → validate_directory MUST fail
    (pack1 / "bad_file.pdf").write_bytes(b"%PDF")
    (pack5 / "PTU_RM_RegisterMap_v1.0_20261228.pdf").write_bytes(b"")
    ok2, _, errors2 = mod.validate_directory(tmp_path)
    assert not ok2 and len(errors2) == 2
