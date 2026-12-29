import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "iot-docms-pack"
SCANNER_PATH = SKILL_DIR / "scripts" / "scan_product_sources.py"

PACK_FILES = {
    "01_Sales_Pack": SKILL_DIR / "references" / "pack-01-sales.md",
    "02_User_Pack": SKILL_DIR / "references" / "pack-02-user.md",
    "03_Delivery_Pack": SKILL_DIR / "references" / "pack-03-delivery.md",
    "04_Support_Pack": SKILL_DIR / "references" / "pack-04-support.md",
    "05_Engineering_Source": SKILL_DIR / "references" / "pack-05-engineering.md",
}


def _load_scanner():
    spec = importlib.util.spec_from_file_location("scan_product_sources", SCANNER_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_all_34_codes_documented_in_their_exact_pack_reference():
    scanner = _load_scanner()
    for pack, path in PACK_FILES.items():
        assert path.exists(), f"Missing reference file: {path}"
        text = path.read_text(encoding="utf-8")
        assert "~/.gemini/config/plugins/am-skills" not in text
        expected_codes = [c["code"] for c in scanner.DOCMS_TAXONOMY if c["pack"] == pack]
        for code in expected_codes:
            assert re.search(rf"\b{code}\b", text), f"Code {code} missing from {path.name}"
        assert "[TBD" in text, f"{path.name} must document [TBD] no-fabrication guidance"


def test_skill_md_contract_and_conciseness():
    skill_md = SKILL_DIR / "SKILL.md"
    readme_md = SKILL_DIR / "README.md"
    assert skill_md.exists() and readme_md.exists()
    text = skill_md.read_text(encoding="utf-8")
    lines = text.splitlines()
    words = len(text.split())
    assert len(lines) <= 130, f"SKILL.md too long ({len(lines)} lines)"
    assert words < 500, f"SKILL.md exceeds writing-skills <500 word budget ({words} words)"
    assert "name: iot-docms-pack" in text
    assert "<skill-dir>/scripts/scan_product_sources.py" in text
    assert "<skill-dir>/scripts/docms_pdf.py" in text
    assert "<skill-dir>/scripts/render_3d_preview.py" in text
    assert "SOURCE_READINESS.md" in text
    assert "Red Flags - STOP" in text
    assert "~/.gemini/config/plugins/am-skills" not in text
    for ref in ("pack-01-sales.md", "pack-02-user.md", "pack-03-delivery.md", "pack-04-support.md", "pack-05-engineering.md"):
        assert ref in text
