import importlib.util
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent
GSPE_SCRIPTS = [
    ROOT / "skills" / "iot-product-manual" / "scripts" / "gspe_um_pdf.py",
    ROOT / "skills" / "iot-product-device" / "scripts" / "gspe_id_pdf.py",
    ROOT / "skills" / "iot-product-protocol" / "scripts" / "gspe_pc_pdf.py",
]


def _load(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("script_path", GSPE_SCRIPTS, ids=lambda p: p.stem)
def test_indented_fenced_code_block_renders_as_pre_code(script_path, tmp_path):
    mod = _load(script_path)
    md = "1. Step one:\n   ```bash\n   snmpwalk -v2c -c public 192.168.1.10\n   ```\n"
    html_body = mod.md_to_html_body(md, tmp_path)
    assert "<pre><code>snmpwalk -v2c -c public 192.168.1.10</code></pre>" in html_body
    assert "```" not in html_body


@pytest.mark.parametrize("script_path", GSPE_SCRIPTS, ids=lambda p: p.stem)
def test_escaped_pipe_in_table_preserves_columns(script_path, tmp_path):
    mod = _load(script_path)
    md = "| OID | Value | Access |\n|---|---|---|\n| `.1.1` | `OK \\| WARN` | RO |\n"
    html_body = mod.md_to_html_body(md, tmp_path)
    assert html_body.count("<td>") == 3
    assert "OK | WARN" in html_body
