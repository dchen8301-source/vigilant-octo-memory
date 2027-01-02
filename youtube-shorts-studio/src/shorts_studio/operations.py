"""Safe batch operations. Dry-run by default; journal must be on private persistent storage."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from zoneinfo import ZoneInfo

from .analytics import recommend_experiment
from .youtube_api import upload_video, fetch_video_metrics, _youtube_client, verify_channel

ID = re.compile(r"[a-z0-9-]{1,80}")
VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")


def read_batch(root: Path):
    """Preflight all files before sending any upload."""
    root = root.resolve()
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    dt.date.fromisoformat(manifest["date"])
    if manifest.get("draft_only") is not True:
        raise ValueError("仅接受本项目生成的草稿清单")
    items = manifest.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 3:
        raise ValueError("每批仅允许1至3条视频")
    ids = set()
    result = []
    for item in items:
        slug = item.get("id", "")
        if not ID.fullmatch(slug) or slug in ids:
            raise ValueError("视频ID重复或无效")
        ids.add(slug)
        path = (root / slug / "short.mp4").resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError("视频文件缺失或路径不安全")
        if item.get("ready_for_review") is not True or item.get("assets", {}).get("music") != "none":
            raise ValueError("素材来源或审核状态不符合当前原创流程")
        title, description = item.get("title"), item.get("description")
        if not isinstance(title, str) or not title.strip() or not isinstance(description, str):
            raise ValueError("视频标题或描述缺失")
        if len(title) > 100 or item.get("made_for_kids") is not False:
            raise ValueError("标题或受众设置不符合当前成人/普通英语栏目")
        digest = hashlib.sha256()
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                digest.update(chunk)
        result.append({"id": slug, "path": path, "title": title, "description": description,
                       "sha256": digest.hexdigest(), "topic": title.split(" | ", 1)[0]})
    return manifest["date"], result


def _write_private(path: Path, data):
    """Atomic state write; never print channel state or tokens to CI."""
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    fd, raw = tempfile.mkstemp(prefix=".shorts-state-", dir=path.parent)
    temp = Path(raw)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
        directory = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if temp.exists():
            temp.unlink()


def _state_path(path: Path) -> Path:
    path = path.resolve()
    # Never store personal channel/video IDs or metrics in the source workspace.
    repo = Path(__file__).resolve().parents[2]
    if path.is_relative_to(repo) or any((parent / ".git").exists() for parent in (path.parent, *path.parents)):
        raise ValueError("状态必须存放在 Git 仓库之外的私有持久存储")
    return path


def publish_batch(root, state_path=None, *, execute=False, approve=False, privacy="private",
                  initialize=False, upload=upload_video, check_channel=None, check_media=None):
    day, items = read_batch(Path(root))
    if not execute:
        return {"mode": "dry-run", "date": day, "videos": len(items),
                "message": "仅检查本地草稿，不调用YouTube API"}
    if not approve or privacy not in {"private", "unlisted", "public"}:
        raise RuntimeError("必须确认本批内容与隐私设置")
    if os.environ.get("PUBLISH_ENABLED", "").lower() != "true":
        raise RuntimeError("发布总开关关闭")
    if privacy != "private" and os.environ.get("ALLOW_PUBLIC_UPLOAD", "").lower() != "true":
        raise RuntimeError("公开发布开关关闭")
    if os.environ.get("YOUTUBE_MADE_FOR_KIDS", "").lower() != "false":
        raise RuntimeError("必须明确确认普通成人英语栏目的非儿童内容设置")
    if state_path is None:
        raise RuntimeError("需要私有持久状态，不能使用临时 GitHub runner 文件")
    path = _state_path(Path(state_path))
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Linux cloud runtime. Lock prevents two writers on one persistent host.
    import fcntl
    with os.fdopen(os.open(str(path) + ".lock", os.O_CREAT | os.O_RDWR, 0o600), "w") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        if check_channel is None:
            service, _ = _youtube_client()
            channel = verify_channel(service)["id"]
        else:
            channel = check_channel()
        if path.exists():
            state = json.loads(path.read_text(encoding="utf-8"))
        elif initialize:
            state = {"channel_id": channel, "items": {}}
            _write_private(path, state)
        else:
            raise RuntimeError("状态文件不存在；首次必须显式初始化，避免重复上传")
        if state.get("channel_id") != channel:
            raise RuntimeError("状态与授权频道不匹配")
        records = state["items"]
        if any(row.get("status") != "uploaded" for row in records.values()):
            raise RuntimeError("有未确认的历史上传；先在 YouTube Studio 核对，不自动重传")
        if check_media is None:
            from .production import validate_video
            check_media = validate_video
        for item in items:
            previous = records.get(item["id"])
            if previous:
                if previous.get("sha256") != item["sha256"]:
                    raise RuntimeError("同一课程的视频内容发生变化，拒绝再次上传")
                continue
            check_media(item["path"])
        uploaded = skipped = 0
        for item in items:
            slug = item["id"]
            if slug in records:
                skipped += 1
                continue
            marker = "Shorts Studio ID: " + slug
            record = {
                "status": "pending", "sha256": item["sha256"],
                "topic": item["topic"], "privacy": privacy, "date": day,
            }
            records[slug] = record
            _write_private(path, state)
            # If the call fails or process crashes, leave pending. Never guess whether
            # YouTube accepted the upload, and never start a second insert.
            try:
                result = upload(str(item["path"]), item["title"], item["description"] + "\n\n" + marker, privacy)
                video_id = result["video_id"]
                if not VIDEO_ID.fullmatch(video_id):
                    raise ValueError("上传响应缺少有效视频ID")
                record.update(status="uploaded", video_id=video_id,
                              privacy=result.get("privacy", "unknown"),
                              uploaded_at=dt.datetime.now(dt.timezone.utc).isoformat())
                _write_private(path, state)
            except Exception:
                raise RuntimeError("上传结果未确认，已停止；请核对频道，不要直接重传") from None
            uploaded += 1
            if record["privacy"] != privacy:
                raise RuntimeError("YouTube 返回的隐私设置与要求不符；已记录上传并停止后续发布")
        return {"mode": "upload", "uploaded": uploaded, "skipped": skipped, "privacy_requested": privacy}


def collect_feedback(state_path, *, today=None, fetch=fetch_video_metrics, window_days=7):
    """Compare public uploads over their first seven complete Pacific reporting days."""
    path = _state_path(Path(state_path))
    state = json.loads(path.read_text(encoding="utf-8"))
    expected = os.getenv("YOUTUBE_CHANNEL_ID", "").strip()
    if not expected or state.get("channel_id") != expected:
        raise RuntimeError("缺少预期频道或状态与频道不一致")
    today = today or dt.datetime.now(ZoneInfo("America/Los_Angeles")).date()
    rows = []
    for row in state["items"].values():
        if row.get("status") != "uploaded" or row.get("privacy") != "public":
            continue
        # Public insertion timestamp is an approximation; skip private or scheduled posts.
        start = dt.datetime.fromisoformat(row["uploaded_at"]).astimezone(ZoneInfo("America/Los_Angeles")).date() + dt.timedelta(days=1)
        end = start + dt.timedelta(days=window_days-1)
        if end > today - dt.timedelta(days=3):
            continue
        result = fetch(row["video_id"], start.isoformat(), end.isoformat())
        if result:
            rows.append({**result, "topic": row["topic"], "window_days": window_days})
    return {"rows": rows, "recommendation": recommend_experiment(rows)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    verify = sub.add_parser("check-channel", help="Read-only channel authorization check")
    batch = sub.add_parser("batch", help="Validate or publish one local production batch")
    batch.add_argument("--root", type=Path, default=Path("output/production"))
    batch.add_argument("--state", type=Path)
    batch.add_argument("--execute", action="store_true")
    batch.add_argument("--approve-batch", action="store_true")
    batch.add_argument("--initialize", action="store_true")
    batch.add_argument("--privacy", choices=["private","unlisted","public"], default="private")
    feedback = sub.add_parser("feedback", help="Write private analytics report")
    feedback.add_argument("--state", type=Path, required=True)
    feedback.add_argument("--report", type=Path, required=True)
    args = p.parse_args()
    if args.command == "check-channel":
        service, _ = _youtube_client()
        verify_channel(service)
        print("频道授权验证成功（未上传）")
    elif args.command == "batch":
        report = publish_batch(args.root, args.state, execute=args.execute, approve=args.approve_batch,
                               privacy=args.privacy, initialize=args.initialize)
        print(json.dumps(report, ensure_ascii=False))
    else:
        report = collect_feedback(args.state)
        report_path = _state_path(args.report)
        if report_path == _state_path(args.state):
            raise RuntimeError("分析报告不能覆盖上传状态")
        _write_private(report_path, report)
        print("指标报告已写入私有存储；未输出频道数据")


if __name__ == "__main__":
    main()
