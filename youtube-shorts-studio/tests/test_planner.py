from datetime import date
import pytest
from shorts_studio.planner import daily_drafts


def test_three_drafts_are_distinct_and_not_published():
    items = daily_drafts(date(2027, 1, 2), 3)
    assert len(items) == 3
    assert len({x["pillar"] for x in items}) == 3
    assert all(x["status"] == "draft_only" and not x["publish_enabled"] for x in items)


def test_count_bounds():
    with pytest.raises(ValueError):
        daily_drafts(count=0)
