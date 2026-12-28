import shutil
import subprocess
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = [
    ROOT / "skills" / "iot-product-video-demo" / "scripts" / "assemble_demo.sh",
    ROOT / "skills" / "software-video-demo" / "scripts" / "assemble_demo.sh",
]


def _probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip()
    return float(out)


@pytest.mark.skipif(not shutil.which("ffmpeg") or not shutil.which("ffprobe"), reason="ffmpeg/ffprobe required")
@pytest.mark.parametrize("script_path", SCRIPTS, ids=lambda p: p.parent.parent.name)
def test_assemble_demo_preserves_full_video_duration_when_vo_is_shorter(script_path, tmp_path):
    clip = tmp_path / "scene1.mp4"
    vo = tmp_path / "vo.wav"
    bgm = tmp_path / "bgm.wav"
    out = tmp_path / "final.mp4"

    # 3.0s synthetic video, 1.0s VO, 1.0s BGM
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "color=c=navy:s=320x180:d=3", "-r", "30", str(clip)], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=1", str(vo)], check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=220:duration=1", str(bgm)], check=True, capture_output=True)

    concat = tmp_path / "concat.txt"
    concat.write_text(f"file '{clip}'\n", encoding="utf-8")

    subprocess.run(
        ["bash", str(script_path), "--list", str(concat), "--out", str(out), "--vo", str(vo), "--bgm", str(bgm)],
        check=True, capture_output=True,
    )
    assert out.exists()
    dur = _probe_duration(out)
    assert dur >= 2.8, f"Expected full ~3.0s video duration, got {dur}s (truncated by short VO)"


def test_motion_scenes_reference_defines_inject_cursor():
    text = (ROOT / "skills" / "software-video-demo" / "references" / "motion-scenes.md").read_text(encoding="utf-8")
    assert "export async function injectCursor(" in text
    assert "#demo-cursor" in text


def test_both_assemble_demo_scripts_are_functionally_identical():
    def _strip_comments(p: Path) -> str:
        return "\n".join(l for l in p.read_text(encoding="utf-8").splitlines() if not l.lstrip().startswith("#"))
    assert _strip_comments(SCRIPTS[0]) == _strip_comments(SCRIPTS[1])
