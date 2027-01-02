import pytest
from shorts_studio.render import render_color_draft


def test_rejects_invalid_duration(tmp_path):
    with pytest.raises(ValueError):
        render_color_draft(str(tmp_path / "x.mp4"), seconds=100)
