import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_SKILLS = [
    "web-quiz-assistant",
    "dev-docs",
    "iot-product-manual",
    "iot-product-protocol",
    "iot-product-device",
    "iot-product-video-demo",
    "software-video-demo",
    "iot-docms-pack",
]


def test_no_hardcoded_antigravity_plugin_paths_in_skills():
    offenders = []
    for path in (ROOT / "skills").rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        if "~/.gemini/config/plugins/am-skills" in text:
            offenders.append(str(path.relative_to(ROOT)))
    assert offenders == [], f"Hardcoded Antigravity paths found: {offenders}"


def test_plugin_manifests_exist_and_match():
    manifests = [
        ROOT / "plugin.json",
        ROOT / ".antigravity-plugin" / "plugin.json",
        ROOT / ".claude-plugin" / "plugin.json",
    ]
    parsed = [json.loads(m.read_text(encoding="utf-8")) for m in manifests]
    assert parsed[0] == parsed[1] == parsed[2]
    assert parsed[0]["version"] == "1.4.0"
    assert "video" in parsed[0]["description"].lower()
    assert "docms" in parsed[0]["description"].lower()


def test_install_sh_copy_excludes_git_and_caches(tmp_path):
    env = {**os.environ, "HOME": str(tmp_path)}
    subprocess.run(["bash", str(ROOT / "install.sh"), "--copy", "--target", "antigravity"], env=env, check=True, capture_output=True)
    dest = tmp_path / ".gemini" / "config" / "plugins" / "am-skills"
    assert (dest / "plugin.json").exists()
    assert (dest / "skills" / "dev-docs" / "SKILL.md").exists()
    for forbidden in (".git", ".pytest_cache", ".superpowers", "tests", "TASK.md"):
        assert not (dest / forbidden).exists(), f"Leaked {forbidden} into copied plugin"


def test_install_sh_multi_agent_targets(tmp_path):
    env = {**os.environ, "HOME": str(tmp_path)}
    subprocess.run(["bash", str(ROOT / "install.sh"), "--copy", "--target", "all"], env=env, check=True, capture_output=True)
    for skill in EXPECTED_SKILLS:
        assert (tmp_path / ".agents" / "skills" / skill / "SKILL.md").exists()
        assert (tmp_path / ".claude" / "skills" / skill / "SKILL.md").exists()
        assert (tmp_path / ".cursor" / "skills" / skill / "SKILL.md").exists()
        assert (tmp_path / ".gemini" / "skills" / skill / "SKILL.md").exists()
        assert (tmp_path / ".config" / "opencode" / "skills" / skill / "SKILL.md").exists()
        assert (tmp_path / ".gemini" / "config" / "plugins" / "am-skills" / "skills" / skill / "SKILL.md").exists()
        assert not (tmp_path / ".agents" / "skills" / skill / "__pycache__").exists()


def test_install_sh_check_reports_video_prereqs(tmp_path):
    env = {**os.environ, "HOME": str(tmp_path)}
    res = subprocess.run(["bash", str(ROOT / "install.sh"), "--check"], env=env, text=True, capture_output=True)
    assert "ffmpeg" in res.stdout
    assert "edge-tts" in res.stdout


def test_iot_docms_pack_scripts_have_zero_cross_skill_imports():
    for py_file in (ROOT / "skills" / "iot-docms-pack" / "scripts").glob("*.py"):
        text = py_file.read_text(encoding="utf-8")
        assert "dev-docs" not in text.split('"""', 2)[-1] or "md_to_pdf" not in text
        assert "iot-product-device" not in text
        assert "iot-product-protocol" not in text
        assert "iot-product-manual" not in text
