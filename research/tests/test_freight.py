import json

import pandas as pd
import pytest

from nowcast.freight import find_gaps, load_freight
from nowcast.schemas import validate_freight


def _write(raw_dir, series_id, rows):
    obs = [
        {"realtime_start": rs, "realtime_end": "9999-12-31", "date": d, "value": v}
        for rs, d, v in rows
    ]
    (raw_dir / f"{series_id}.json").write_text(json.dumps({"observations": obs}))


@pytest.fixture
def raw_dir(tmp_path):
    # 2015-01-20 is the backfill vintage. Jan is revised on 2015-05-14; Mar is missing.
    _write(
        tmp_path,
        "AAA",
        [
            ("2015-01-20", "2014-12-01", "100.0"),
            ("2015-02-13", "2015-01-01", "101.0"),
            ("2015-05-14", "2015-01-01", "99.0"),
            ("2015-03-17", "2015-02-01", "102.0"),
            ("2015-04-15", "2015-03-01", "."),
            ("2015-05-14", "2015-04-01", "104.0"),
        ],
    )
    return tmp_path


def test_first_release_wins_over_revision(raw_dir):
    df = load_freight(raw_dir)
    jan = df[df["obs_date"] == "2015-01-01"].iloc[0]
    assert jan["value"] == 101.0
    assert jan["pub_date"] == pd.Timestamp("2015-02-13")


def test_backfill_vintage_dropped(raw_dir):
    assert pd.Timestamp("2014-12-01") not in set(load_freight(raw_dir)["obs_date"])


def test_pub_date_not_before_obs_date(raw_dir):
    df = load_freight(raw_dir)
    assert (df["pub_date"] >= df["obs_date"]).all()


def test_monthly_spacing_and_gap_listed_not_filled(raw_dir):
    df = load_freight(raw_dir)
    assert list(df["obs_date"]) == list(pd.to_datetime(["2015-01-01", "2015-02-01", "2015-04-01"]))
    assert all(d.day == 1 for d in df["obs_date"])
    assert list(find_gaps(df)["obs_date"]) == [pd.Timestamp("2015-03-01")]


def test_output_passes_schema(raw_dir):
    validate_freight(load_freight(raw_dir))
