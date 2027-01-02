"""Conservative recommendations from comparable early-life video metrics."""
from __future__ import annotations
import math


def recommend_experiment(rows: list[dict]) -> dict:
    scored = []
    for row in rows:
        try:
            # Never turn missing metrics into zeros or use raw Shorts starts as
            # the denominator for engagement.
            engaged, views, likes, comments, shares, watch = (
                float(row[k]) for k in ("engaged_views", "views", "likes", "comments",
                                         "shares", "average_view_percentage"))
            if not all(math.isfinite(x) and x >= 0 for x in (engaged, views, likes, comments, shares, watch)):
                continue
            if engaged < 100 or views < engaged or row.get("window_days") != 7:
                continue
        except (KeyError, TypeError, ValueError):
            continue
        rate = (likes + comments + shares) / engaged
        score = min(watch, 100) * 0.7 + min(100, rate * 100) * 0.3
        scored.append({**row, "engagement_rate": rate, "score": score})
    if len(scored) < 3:
        return {"status": "insufficient_data", "sample_size": len(scored),
                "message": "至少3条同为7个完整报告日且各有100次有效观看的视频；数据不够则维持现有策略。"}
    best = max(scored, key=lambda x: x["score"])
    return {
        "status": "recommendation",
        "sample_size": len(scored),
        "best_performing_topic": best.get("topic", "unknown"),
        "next_experiment": "围绕表现较好的题材制作一条全新原创视频，只改变开头钩子的表达，其他变量保持接近。",
        "warning": "观察性小样本，仅为实验建议，不能证明题材或钩子导致表现提升。不要自动删除低播放视频。",
    }
