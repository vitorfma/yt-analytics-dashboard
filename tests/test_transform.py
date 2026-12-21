import sys
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent.parent / "src"))

from transform import add_metrics, parse_duration


def test_parse_duration_minutes_and_seconds():
    assert parse_duration("PT12M34S") == 754


def test_parse_duration_hours():
    assert parse_duration("PT1H2M3S") == 3723


def test_parse_duration_only_seconds():
    assert parse_duration("PT45S") == 45


def test_parse_duration_zero_or_invalid():
    assert parse_duration("P0D") == 0
    assert parse_duration("") == 0
    assert parse_duration(None) == 0


def make_sample_row(**overrides):
    row = {
        "video_id": "abc123",
        "title": "Test video",
        "published_at": "2026-01-05T15:30:00+00:00",
        "duration": "PT10M",
        "view_count": 1000,
        "like_count": 80,
        "comment_count": 20,
        "collected_at": "2026-01-10T12:00:00+00:00",
    }
    row.update(overrides)
    return pd.DataFrame([row])


def test_engagement_rate():
    result = add_metrics(make_sample_row())
    assert result.loc[0, "engagement_rate"] == 0.1


def test_engagement_rate_is_nan_when_zero_views():
    result = add_metrics(make_sample_row(view_count=0))
    assert pd.isna(result.loc[0, "engagement_rate"])


def test_short_video_flag():
    short = add_metrics(make_sample_row(duration="PT45S"))
    long_video = add_metrics(make_sample_row(duration="PT10M"))
    assert bool(short.loc[0, "is_short"]) is True
    assert bool(long_video.loc[0, "is_short"]) is False