from shorts_studio.analytics import recommend_experiment


def test_requires_minimum_sample():
    assert recommend_experiment([{"views": 10}])["status"] == "insufficient_data"


def test_returns_topic_and_experiment():
    rows = [
        {"topic": "A", "views": 100, "engaged_views": 100, "window_days": 7, "likes": 10, "comments": 2, "shares": 3, "average_view_percentage": 40},
        {"topic": "B", "views": 100, "engaged_views": 100, "window_days": 7, "likes": 20, "comments": 3, "shares": 4, "average_view_percentage": 70},
        {"topic": "C", "views": 100, "engaged_views": 100, "window_days": 7, "likes": 5, "comments": 0, "shares": 1, "average_view_percentage": 20},
    ]
    result = recommend_experiment(rows)
    assert result["status"] == "recommendation"
    assert result["best_performing_topic"] == "B"


def test_missing_or_low_volume_metrics_do_not_trigger_changes():
    assert recommend_experiment([{"views": 500, "window_days": 7}] * 3)["status"] == "insufficient_data"
    assert recommend_experiment([{"views": 500, "engaged_views": 99, "window_days": 7,
        "likes": 2, "comments": 0, "shares": 1, "average_view_percentage": 120}] * 3)["status"] == "insufficient_data"
