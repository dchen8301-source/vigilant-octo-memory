from datetime import date

PILLARS = [
    ("实用技巧", "一个能马上用上的小技巧", "问题—演示—结果"),
    ("知识科普", "解释一个容易被误解的知识点", "反常识开场—解释—例子"),
    ("生活效率", "一个简单的效率提升方法", "痛点—方法—总结"),
]


def daily_drafts(day: date | None = None, count: int = 3) -> list[dict]:
    if not 1 <= count <= 10:
        raise ValueError("count must be between 1 and 10")
    day = day or date.today()
    return [{
        "date": day.isoformat(),
        "slot": i + 1,
        "pillar": PILLARS[i % len(PILLARS)][0],
        "topic": PILLARS[i % len(PILLARS)][1],
        "structure": PILLARS[i % len(PILLARS)][2],
        "target_seconds": 30,
        "aspect_ratio": "9:16",
        "status": "draft_only",
        "publish_enabled": False,
        "rights_review_required": True,
    } for i in range(count)]
