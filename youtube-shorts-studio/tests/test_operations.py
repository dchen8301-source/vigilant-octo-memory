import datetime as dt
import json
from pathlib import Path
import pytest

from shorts_studio.operations import publish_batch, collect_feedback


@pytest.fixture
def batch(tmp_path, monkeypatch):
    root = tmp_path / "drafts"
    items = []
    for slug in ("first", "second", "third"):
        folder = root / slug
        folder.mkdir(parents=True)
        (folder / "short.mp4").write_bytes(slug.encode())
        items.append({"id": slug, "title": slug + " | Everyday English", "description": "Original",
                      "ready_for_review": True, "made_for_kids": False, "assets": {"music": "none"}})
    (root / "manifest.json").write_text(json.dumps({"date": "2027-01-02", "draft_only": True, "items": items}))
    monkeypatch.setenv("PUBLISH_ENABLED", "true")
    monkeypatch.setenv("YOUTUBE_MADE_FOR_KIDS", "false")
    monkeypatch.setenv("YOUTUBE_CHANNEL_ID", "UC-test")
    return root, tmp_path / "private" / "journal.json"


def args():
    return {"execute": True, "approve": True, "initialize": True,
            "check_channel": lambda: "UC-test", "check_media": lambda p: None}


def test_dry_run_no_api(batch):
    root, state = batch
    def fail(*a):
        pytest.fail("dry run contacted API")
    report = publish_batch(root, state, upload=fail, check_channel=fail)
    assert report["videos"] == 3
    assert not state.exists()


def test_upload_gate(batch, monkeypatch):
    root, state = batch
    monkeypatch.setenv("PUBLISH_ENABLED", "false")
    with pytest.raises(RuntimeError, match="总开关"):
        publish_batch(root, state, **args())
    assert not state.exists()


def test_repeat_does_not_upload_twice(batch):
    root, state = batch
    calls = []
    def upload(*a):
        calls.append(a)
        return {"video_id": "ABCDEFGHIJK", "privacy": "private"}
    first = publish_batch(root, state, upload=upload, **args())
    second = publish_batch(root, state, upload=upload, **args())
    assert first["uploaded"] == 3 and second["skipped"] == 3
    assert len(calls) == 3
    assert "Shorts Studio ID: first" in calls[0][2]


def test_ambiguous_failure_stops_new_uploads(batch):
    root, state = batch
    calls = []
    def upload(*a):
        calls.append(a)
        raise TimeoutError()
    with pytest.raises(RuntimeError, match="未确认"):
        publish_batch(root, state, upload=upload, **args())
    with pytest.raises(RuntimeError, match="未确认"):
        publish_batch(root, state, upload=upload, **args())
    assert len(calls) == 1
    assert json.loads(state.read_text())["items"]["first"]["status"] == "pending"


def test_wrong_privacy_stops_remaining_batch(batch):
    root, state = batch
    calls = []
    def upload(*a):
        calls.append(a)
        return {"video_id": "ABCDEFGHIJK", "privacy": "public"}
    with pytest.raises(RuntimeError, match="隐私设置"):
        publish_batch(root, state, upload=upload, **args())
    assert len(calls) == 1
    assert json.loads(state.read_text())["items"]["first"]["privacy"] == "public"


def test_all_files_checked_before_upload(batch):
    root, state = batch
    (root / "third" / "short.mp4").unlink()
    with pytest.raises(ValueError, match="缺失"):
        publish_batch(root, state, **args())
    assert not state.exists()


def test_feedback_only_complete_public_windows(batch):
    _, state = batch
    state.parent.mkdir()
    records = {}
    for slug, privacy, time in (("a", "public", "2027-01-01T20:00:00+00:00"),
                                ("b", "private", "2027-01-01T20:00:00+00:00"),
                                ("c", "public", "2027-01-12T20:00:00+00:00")):
        records[slug] = {"status": "uploaded", "uploaded_at": time, "privacy": privacy,
                         "topic": slug, "video_id": "ABCDEFGHIJK"}
    state.write_text(json.dumps({"channel_id": "UC-test", "items": records}))
    calls = []
    def fetch(*a):
        calls.append(a)
        return {"views": 200, "engaged_views": 100, "likes": 10, "comments": 0,
                "shares": 1, "average_view_percentage": 75}
    result = collect_feedback(state, today=dt.date(2027,1,15), fetch=fetch)
    assert calls == [("ABCDEFGHIJK", "2027-01-02", "2027-01-08")]
    assert result["recommendation"]["status"] == "insufficient_data"
