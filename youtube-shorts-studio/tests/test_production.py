from datetime import date, timedelta
from shorts_studio.production import START, LESSONS, daily_lessons, stamp, load_catalogue

def test_daily_batches_are_distinct():
    ids = []
    for day in range(6):
        batch = daily_lessons(START + timedelta(days=day), catalogue=LESSONS)
        assert len(batch) == 3
        ids.extend(x[0] for x in batch)
    assert len(set(ids)) == len(ids) == 18

def test_catalogue_stops_instead_of_repeating():
    assert daily_lessons(START + timedelta(days=6), catalogue=LESSONS) == []
    assert all(len(x) == 11 for x in LESSONS)

def test_caption_timestamp():
    assert stamp(62.345) == "00:01:02,345"

def test_combined_catalogue_valid():
    assert len(load_catalogue()) >= 18
