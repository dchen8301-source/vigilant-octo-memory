"""FFmpeg utilities for validating and rendering a simple original motion-background draft."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path


def render_color_draft(output: str, seconds: int = 30, text: str = "Original Shorts draft") -> str:
    """Render a simple vertical placeholder video; replace with licensed visuals/TTS for production."""
    if not 5 <= seconds <= 60:
        raise ValueError("seconds must be between 5 and 60")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("未找到 FFmpeg。请在云端 runner 安装 FFmpeg。")
    target = Path(output)
    target.parent.mkdir(parents=True, exist_ok=True)
    safe_text = text.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    cmd = [ffmpeg, "-y", "-f", "lavfi", "-i",
           "color=c=0x172554:s=1080x1920:r=30",
           "-vf", f"drawtext=text='{safe_text}':fontcolor=white:fontsize=58:x=(w-text_w)/2:y=(h-text_h)/2",
           "-t", str(seconds), "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(target)]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return str(target)
