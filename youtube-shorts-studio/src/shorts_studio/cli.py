import json
import shutil
import sys
from pathlib import Path

import typer
from rich import print

from shorts_studio.planner import daily_drafts

app = typer.Typer(help="YouTube Shorts 自动化工具（默认草稿模式）")


@app.command()
def doctor():
    print({"python": sys.version.split()[0], "ffmpeg": shutil.which("ffmpeg") or "未安装",
           "publish_enabled": False, "mode": "draft-only"})


@app.command()
def plan(count: int = 3, output: Path = Path("output/daily-plan.json")):
    output.parent.mkdir(parents=True, exist_ok=True)
    drafts = daily_drafts(count=count)
    output.write_text(json.dumps(drafts, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[green]已生成 {len(drafts)} 条 Shorts 草稿：{output}[/green]")


@app.command()
def render(output: Path = Path("output/sample-short.mp4"), seconds: int = 15,
           text: str = "AI Shorts Studio"):
    """Render a simple test video; this is a placeholder, not a finished AI short."""
    from shorts_studio.render import render_color_draft
    print(f"[green]已生成测试视频：{render_color_draft(str(output), seconds, text)}[/green]")


@app.command()
def analytics(input_file: Path):
    """Analyze comparable video metrics and suggest one experiment."""
    from shorts_studio.analytics import recommend_experiment
    rows = json.loads(input_file.read_text(encoding="utf-8"))
    print(json.dumps(recommend_experiment(rows), ensure_ascii=False, indent=2))


@app.command()
def upload(path: Path, title: str, description: str = "", privacy: str = "private"):
    """Upload only when PUBLISH_ENABLED=true and OAuth secrets are configured."""
    from shorts_studio.youtube_api import upload_video
    print(upload_video(str(path), title, description, privacy))


if __name__ == "__main__":
    app()
