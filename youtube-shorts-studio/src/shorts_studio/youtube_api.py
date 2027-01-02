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
        scopes=["https://www.googleapis.com/auth/youtube.upload",
                "https://www.googleapis.com/auth/yt-analytics.readonly"],
    )
    return build("youtube", "v3", credentials=credentials, cache_discovery=False), credentials


def upload_video(path: str, title: str, description: str, privacy: str = "private") -> dict:
    """Upload one video via official resumable YouTube Data API; never called by scheduler by default."""
    if os.getenv("PUBLISH_ENABLED", "false").lower() != "true":
        raise RuntimeError("发布功能默认关闭。设置 PUBLISH_ENABLED=true 前，请确认频道、授权、视频版权和发布设置。")
    if privacy not in {"private", "unlisted", "public"}:
        raise ValueError("privacy must be private, unlisted or public")
    video = Path(path)
    if not video.is_file():
        raise FileNotFoundError(video)
    from googleapiclient.http import MediaFileUpload
    service, _ = _youtube_client()
    request = service.videos().insert(
        part="snippet,status",
        body={"snippet": {"title": title[:100], "description": description[:5000],
                          "categoryId": "27"},
              "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}},
        media_body=MediaFileUpload(str(video), chunksize=-1, resumable=True),
    )
    response = None
    while response is None:
        _, response = request.next_chunk()
    return {"video_id": response["id"], "privacy": privacy}


def fetch_channel_analytics(start_date: str, end_date: str) -> list[dict]:
    """Fetch authorized channel-level daily metrics via YouTube Analytics API."""
    try:
        from googleapiclient.discovery import build
    except ImportError as exc:
        raise RuntimeError("请安装可选依赖：pip install -e '.[youtube]'") from exc
    _, credentials = _youtube_client()
    analytics = build("youtubeAnalytics", "v2", credentials=credentials, cache_discovery=False)
    result = analytics.reports().query(
        ids="channel==MINE", startDate=start_date, endDate=end_date,
        metrics="views,likes,comments,shares,estimatedMinutesWatched,averageViewDuration",
        dimensions="day", sort="day",
    ).execute()
    headers = [h["name"] for h in result.get("columnHeaders", [])]
    return [dict(zip(headers, row)) for row in result.get("rows", [])]
