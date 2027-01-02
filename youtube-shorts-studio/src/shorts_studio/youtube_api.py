"""Official YouTube API helpers. Requires explicit OAuth credentials and user consent."""
from __future__ import annotations

import os
from pathlib import Path


def _youtube_client():
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
    except ImportError as exc:
        raise RuntimeError("请安装可选依赖：pip install -e '.[youtube]'") from exc

    client_id = os.getenv("YOUTUBE_CLIENT_ID")
    client_secret = os.getenv("YOUTUBE_CLIENT_SECRET")
    refresh_token = os.getenv("YOUTUBE_REFRESH_TOKEN")
    if not all((client_id, client_secret, refresh_token)):
        raise RuntimeError("缺少 YouTube OAuth 环境变量；请勿把密钥提交到 Git。")
    credentials = Credentials(
        token=None, refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id, client_secret=client_secret,
        scopes=["https://www.googleapis.com/auth/youtube.readonly",
                "https://www.googleapis.com/auth/youtube.upload",
                "https://www.googleapis.com/auth/yt-analytics.readonly"],
    )
    return build("youtube", "v3", credentials=credentials, cache_discovery=False), credentials


def verify_channel(service) -> dict:
    """Read authenticated channel and match the configured owner-approved ID."""
    expected = os.getenv("YOUTUBE_CHANNEL_ID", "").strip()
    if not expected:
        raise RuntimeError("必须配置预期频道 ID，防止上传到错误频道。")
    result = service.channels().list(part="id,snippet", mine=True, maxResults=10).execute()
    matches = [i for i in result.get("items", []) if i.get("id") == expected]
    if len(matches) != 1:
        raise RuntimeError("OAuth 授权频道与预期频道不符；已停止。")
    return {"id": expected, "title": matches[0]["snippet"]["title"]}


def upload_video(path: str, title: str, description: str, privacy: str = "private") -> dict:
    """Upload one video via official resumable YouTube Data API; never called by scheduler by default."""
    if os.getenv("PUBLISH_ENABLED", "false").lower() != "true":
        raise RuntimeError("发布功能默认关闭。设置 PUBLISH_ENABLED=true 前，请确认频道、授权、视频版权和发布设置。")
    if privacy not in {"private", "unlisted", "public"}:
        raise ValueError("privacy must be private, unlisted or public")
    if privacy != "private" and os.getenv("ALLOW_PUBLIC_UPLOAD", "false").lower() != "true":
        raise RuntimeError("公开或不公开链接上传尚未启用；请先确认发布设置。")
    declared = os.getenv("YOUTUBE_MADE_FOR_KIDS", "").lower()
    if declared not in {"true", "false"}:
        raise RuntimeError("必须明确设置该内容是否为面向儿童制作。")
    video = Path(path)
    if not video.is_file():
        raise FileNotFoundError(video)
    from googleapiclient.http import MediaFileUpload
    service, _ = _youtube_client()
    verify_channel(service)
    request = service.videos().insert(
        part="snippet,status",
        body={"snippet": {"title": title[:100], "description": description[:5000],
                          "categoryId": "27"},
              "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": declared == "true"}},
        media_body=MediaFileUpload(str(video), chunksize=8 * 1024 * 1024, resumable=True),
    )
    response = None
    while response is None:
        _, response = request.next_chunk(num_retries=3)
    return {"video_id": response["id"], "privacy": response.get("status", {}).get("privacyStatus", "unknown")}


def fetch_channel_analytics(start_date: str, end_date: str) -> list[dict]:
    """Fetch authorized channel-level daily metrics via YouTube Analytics API."""
    try:
        from googleapiclient.discovery import build
    except ImportError as exc:
        raise RuntimeError("请安装可选依赖：pip install -e '.[youtube]'") from exc
    service, credentials = _youtube_client()
    verify_channel(service)
    analytics = build("youtubeAnalytics", "v2", credentials=credentials, cache_discovery=False)
    result = analytics.reports().query(
        ids="channel==MINE", startDate=start_date, endDate=end_date,
        metrics="views,likes,comments,shares,estimatedMinutesWatched,averageViewDuration",
        dimensions="day", sort="day",
    ).execute()
    headers = [h["name"] for h in result.get("columnHeaders", [])]
    return [dict(zip(headers, row)) for row in result.get("rows", [])]

def fetch_video_metrics(video_id: str, start_date: str, end_date: str) -> dict | None:
    """Read one video's authorized metrics for a caller-defined comparable age window."""
    import re
    from googleapiclient.discovery import build
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError("Invalid video ID")
    service, credentials = _youtube_client()
    verify_channel(service)
    analytics = build("youtubeAnalytics", "v2", credentials=credentials, cache_discovery=False)
    result = analytics.reports().query(
        ids="channel==MINE", startDate=start_date, endDate=end_date,
        metrics="views,engagedViews,likes,comments,shares,estimatedMinutesWatched,averageViewDuration,averageViewPercentage",
        filters=f"video=={video_id}",
    ).execute()
    rows = result.get("rows", [])
    if not rows:
        return None
    headers = [h["name"] for h in result.get("columnHeaders", [])]
    data = dict(zip(headers, rows[0]))
    return {"video_id":video_id, "start_date":start_date,"end_date":end_date,
            "views":data.get("views"),"engaged_views":data.get("engagedViews"),
            "likes":data.get("likes"),"comments":data.get("comments"),"shares":data.get("shares"),
            "estimated_minutes_watched":data.get("estimatedMinutesWatched"),
            "average_view_duration":data.get("averageViewDuration"),
            "average_view_percentage":data.get("averageViewPercentage")}
