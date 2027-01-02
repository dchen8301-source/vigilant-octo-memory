"""Metric analysis with conservative recommendations; never optimizes on views alone."""
from __future__ import annotations


def recommend_experiment(rows: list[dict]) -> dict:
    if len(rows) < 3:
        return {"status": "insufficient_data", "message": "至少需要3条视频的可比数据，暂不调整策略。"}
    scored = []
    for row in rows:
        views = max(int(row.get("views", 0)), 0)
        likes = max(int(row.get("likes", 0)), 0)
        comments = max(int(row.get("comments", 0)), 0)
        shares = max(int(row.get("shares", 0)), 0)
        watch = max(float(row.get("average_view_percentage", 0)), 0)
        scored.append({**row, "engagement_rate": (likes + comments + shares) / views if views else 0,
                       "score": watch * 0.6 + ((likes + comments + shares) / views * 100 if views else 0) * 0.4})
    best = max(scored, key=lambda x: x["score"])
    return {
        "status": "recommendation",
        "sample_size": len(scored),
        "best_performing_topic": best.get("topic", "unknown"),
        "next_experiment": "围绕表现较好的主题制作一个新版本，只改变开头钩子，其他变量保持接近。",
        "warning": "仅为实验建议；请确保视频观看时长数据口径和发布时间窗口可比。",
    }
