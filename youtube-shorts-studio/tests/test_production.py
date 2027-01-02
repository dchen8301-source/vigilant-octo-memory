from datetime import date, timedelta
from shorts_studio.production import START, LESSONS, daily_lessons, stamp

def test_daily_batches_are_distinct():
    ids = []
    for day in range(6):
        batch = daily_lessons(START + timedelta(days=day))
        assert len(batch) == 3
        ids.extend(x[0] for x in batch)
    assert len(set(ids)) == len(ids) == 18

def test_catalogue_stops_instead_of_repeating():
    assert daily_lessons(START + timedelta(days=6)) == []
    assert all(len(x) == 11 for x in LESSONS)

def test_caption_timestamp():
    assert stamp(62.345) == "00:01:02,345"
