import pandas as pd
import pytest

from nowcast.freight import DEFAULT_SERIES
from nowcast.panel import build_panel

SERIES = DEFAULT_SERIES[0]


def freight_frame() -> pd.DataFrame:
    # monthly values 100, 101, ... each published 20 days after the month starts
    obs = pd.date_range("2019-01-01", "2021-12-01", freq="MS")
    return pd.DataFrame(
        {
            "index_id": SERIES,
            "obs_date": obs,
            "pub_date": obs + pd.Timedelta(days=20),
            "value": [100.0 + i for i in range(len(obs))],
        }
    )


def fundamentals_frame(rows: list[tuple]) -> pd.DataFrame:
    """rows: (carrier, fiscal_period_end, report_date, revenue_usd, volume_teu)"""
    df = pd.DataFrame(
        rows, columns=["carrier", "fiscal_period_end", "report_date", "revenue_usd", "volume_teu"]
    )
    for column in ["fiscal_period_end", "report_date"]:
        df[column] = pd.to_datetime(df[column])
    return df


MAERSK = ("maersk", "2020-06-30", "2020-08-06", 1000.0, 100.0)


def test_row_has_rate_targets_and_lags_known_at_cutoff():
    panel = build_panel(5, 3, fundamentals=fundamentals_frame([MAERSK]), freight=freight_frame())
    row = panel.iloc[0]
    # cutoff is 2020-07-30; June's obs (index 17) is published 2020-06-21, July's on 2020-07-21
    assert row["cutoff_date"] == pd.Timestamp("2020-07-30")
    assert row["rate_per_teu_usd"] == 10.0
    assert (row["revenue_usd"], row["volume_teu"]) == (1000.0, 100.0)
    assert [row[f"freight_lag_{i}"] for i in range(3)] == [118.0, 117.0, 116.0]


def test_cutoff_counts_business_days():
    monday = ("maersk", "2020-06-30", "2020-08-10", 1000.0, 100.0)
    panel = build_panel(1, 1, fundamentals=fundamentals_frame([monday]), freight=freight_frame())
    assert panel.iloc[0]["cutoff_date"] == pd.Timestamp("2020-08-07")


def test_observation_published_after_cutoff_never_reaches_features():
    fundamentals = fundamentals_frame([MAERSK])
    freight = freight_frame()
    before = build_panel(5, 2, fundamentals=fundamentals, freight=freight).iloc[0]
    latest = freight[freight["pub_date"] <= before["cutoff_date"]].iloc[-1]
    late = freight.assign(
        pub_date=freight["pub_date"]
        + (before["cutoff_date"] + pd.Timedelta(days=1) - latest["pub_date"])
    )
    after = build_panel(5, 2, fundamentals=fundamentals, freight=late).iloc[0]
    assert before["freight_lag_0"] == latest["value"]
    assert after["freight_lag_0"] == before["freight_lag_1"]
    assert latest["value"] not in [after["freight_lag_0"], after["freight_lag_1"]]


def test_every_lag_comes_from_an_observation_published_by_the_cutoff():
    freight = freight_frame()
    fundamentals = fundamentals_frame(
        [MAERSK, ("maersk", "2020-09-30", "2020-11-05", 1100.0, 100.0)]
    )
    panel = build_panel(5, 4, fundamentals=fundamentals, freight=freight)
    assert len(panel) == 2
    for _, row in panel.iterrows():
        used = freight[freight["value"].isin([row[f"freight_lag_{i}"] for i in range(4)])]
        assert len(used) == 4
        assert (used["pub_date"] <= row["cutoff_date"]).all()


def test_rows_without_enough_published_history_are_dropped():
    early = ("maersk", "2019-03-31", "2019-04-30", 1000.0, 100.0)
    # the 2019-04-23 cutoff sees four observations: Jan to Apr, published on the 21st of each month
    fundamentals = fundamentals_frame([early, MAERSK])
    assert len(build_panel(5, 4, fundamentals=fundamentals, freight=freight_frame())) == 2
    panel = build_panel(5, 5, fundamentals=fundamentals, freight=freight_frame())
    assert panel["fiscal_period_end"].tolist() == [pd.Timestamp("2020-06-30")]


def test_cosco_rows_before_2018q3_are_dropped():
    freight = freight_frame()
    cosco = [
        ("cosco", "2018-06-30", "2020-08-06", 1000.0, 100.0),
        ("cosco", "2018-09-30", "2020-08-06", 1000.0, 100.0),
        ("maersk", "2018-06-30", "2020-08-06", 1000.0, 100.0),
    ]
    panel = build_panel(5, 2, fundamentals=fundamentals_frame(cosco), freight=freight)
    assert panel["carrier"].tolist() == ["cosco", "maersk"]
    assert panel["fiscal_period_end"].tolist() == [
        pd.Timestamp("2018-09-30"),
        pd.Timestamp("2018-06-30"),
    ]


@pytest.mark.parametrize("revenue, volume", [(1000.0, None), (None, 100.0), (1000.0, 0.0)])
def test_rows_with_missing_revenue_or_volume_are_dropped(revenue, volume):
    bad = ("maersk", "2020-03-31", "2020-05-07", revenue, volume)
    panel = build_panel(
        5, 2, fundamentals=fundamentals_frame([bad, MAERSK]), freight=freight_frame()
    )
    assert panel["fiscal_period_end"].tolist() == [pd.Timestamp("2020-06-30")]
