import importlib.util
from pathlib import Path
import pytest

MODULE_PATH = Path(__file__).resolve().parent.parent / "skills" / "iot-docms-pack" / "scripts" / "render_3d_preview.py"


def _load():
    spec = importlib.util.spec_from_file_location("render_3d_preview", MODULE_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_build_viewer_html_supports_offline_three_js_and_stl(tmp_path):
    mod = _load()
    stl = tmp_path / "rack.stl"
    stl.write_text("solid rack\nendsolid rack\n", encoding="utf-8")
    html_str = mod.build_viewer_html(stl, three_js_content="window.THREE = {};")
    assert "window.THREE = {};" in html_str
    assert "cdn.jsdelivr.net" not in html_str
    assert "STL" in html_str or "data:application/octet-stream;base64," in html_str


def test_rejects_raw_cad_formats_with_clear_error(tmp_path):
    mod = _load()
    step = tmp_path / "cabinet.step"
    step.write_text("ISO-10303-21;", encoding="utf-8")
    with pytest.raises(ValueError, match="PNG|GLB"):
        mod.build_viewer_html(step)
