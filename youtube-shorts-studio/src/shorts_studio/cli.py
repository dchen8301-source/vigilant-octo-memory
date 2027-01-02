import json
import shutil
import sys
from pathlib import Path

import typer
from rich import print

from shorts_studio.planner import daily_drafts

app = typer.Typer(help="YouTube Shorts 自动化工具（草稿模式）")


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


if __name__ == "__main__":
    app()
