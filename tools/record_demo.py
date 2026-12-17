"""Capture real CLI stdout and transcode to docs/demo.mp4, docs/demo.gif, and manifest.json."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent

SEGMENTS = [
    (
        "1. Compare static model cards vs runtime trace gate across all 4 workflows",
        ["python3", "-m", "ai_audit_gate.cli", "audit", "--compare"],
    ),
    (
        "2. Enforce strict CI blocking mode (non-zero exit code 1 on silent violations)",
        ["python3", "-m", "ai_audit_gate.cli", "audit", "--strict"],
    ),
    (
        "3. Drill into highest-risk workflow (clinical_summary)",
        [
            "python3", "-m", "ai_audit_gate.cli", "audit",
            "--workflow", "clinical_summary", "--compare",
        ],
    ),
    (
        "4. Verify anchored README receipts against committed docs/metrics.json",
        ["python3", "tools/check_numbers.py"],
    ),
]


def _mono_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _render_frame(lines: list[tuple[str, tuple[int, int, int]]], title: str) -> Image.Image:
    w, h = 1040, 560
    img = Image.new("RGB", (w, h), color=(13, 17, 23))
    draw = ImageDraw.Draw(img)
    # Window chrome
    draw.rectangle([(0, 0), (w, 36)], fill=(22, 27, 34))
    draw.ellipse([(14, 11), (26, 23)], fill=(255, 95, 86))
    draw.ellipse([(34, 11), (46, 23)], fill=(255, 189, 46))
    draw.ellipse([(54, 11), (66, 23)], fill=(39, 201, 63))
    font = _mono_font(15)
    small = _mono_font(13)
    draw.text((86, 10), f"ai-governance-audit-gate  |  {title}", fill=(139, 148, 158), font=small)

    y = 50
    for text, color in lines[-24:]:
        draw.text((20, y), text[:106], fill=color, font=font)
        y += 20
    return img


def main() -> int:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT / "src")

    # Warm Python import before timing segments
    subprocess.run(
        ["python3", "-c", "import ai_audit_gate.cli"],
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        check=True,
    )

    manifest_entries = []
    frames: list[Image.Image] = []
    screen_lines: list[tuple[str, tuple[int, int, int]]] = [
        ("# Real captured stdout replay (paced by measured wall time)", (139, 148, 158)),
    ]

    for label, cmd in SEGMENTS:
        t0 = time.perf_counter()
        proc = subprocess.run(cmd, cwd=str(ROOT), env=env, capture_output=True, text=True)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        cmd_str = "$ " + " ".join(cmd)
        manifest_entries.append(
            {
                "label": label,
                "command": " ".join(cmd),
                "exit_code": proc.returncode,
                "duration_ms": elapsed_ms,
            }
        )

        screen_lines.append(("", (201, 209, 217)))
        screen_lines.append((f"# {label}", (88, 166, 255)))
        screen_lines.append((cmd_str, (126, 231, 135)))
        frames.extend([_render_frame(screen_lines, label)] * 4)

        out_lines = (proc.stdout + proc.stderr).splitlines()
        for ol in out_lines:
            is_alert = ("FAIL" in ol or "30.83%" in ol or "36.67%" in ol)
            col = (255, 123, 114) if is_alert else (201, 209, 217)
            screen_lines.append((ol, col))
        exit_color = (126, 231, 135) if proc.returncode == 0 else (255, 123, 114)
        footer = f"[exit_code={proc.returncode} | wall={elapsed_ms:.1f}ms]"
        screen_lines.append((footer, exit_color))
        # Hold frame proportional to readability and pacing
        hold = max(10, min(18, int(10 + elapsed_ms / 25)))
        frames.extend([_render_frame(screen_lines, label)] * hold)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        for idx, frame in enumerate(frames):
            frame.save(tmp_dir / f"frame_{idx:04d}.png", format="PNG")

        mp4_path = ROOT / "docs" / "demo.mp4"
        gif_path = ROOT / "docs" / "demo.gif"
        palette_path = tmp_dir / "palette.png"

        subprocess.run(
            [
                "ffmpeg", "-y", "-framerate", "6",
                "-i", str(tmp_dir / "frame_%04d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                str(mp4_path),
            ],
            capture_output=True,
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-framerate", "6",
                "-i", str(tmp_dir / "frame_%04d.png"),
                "-vf", "palettegen=stats_mode=diff",
                str(palette_path),
            ],
            capture_output=True,
            check=True,
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-framerate", "6",
                "-i", str(tmp_dir / "frame_%04d.png"),
                "-i", str(palette_path),
                "-lavfi", "paletteuse=dither=bayer:bayer_scale=3",
                str(gif_path),
            ],
            capture_output=True,
            check=True,
        )

    vid_dir = ROOT / "docs" / "video"
    vid_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "replay_type": "real_captured_stdout",
        "mp4": "docs/demo.mp4",
        "gif": "docs/demo.gif",
        "frame_count": len(frames),
        "segments": manifest_entries,
    }
    (vid_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    kb = gif_path.stat().st_size // 1024
    print(f"Generated docs/demo.mp4, docs/demo.gif ({kb} KB), and manifest.json.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
