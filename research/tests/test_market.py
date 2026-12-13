import json
from pathlib import Path

import pandas as pd
import pytest

from nowcast import market
from nowcast.schemas import validate_prices

DAY = 86400
MON = int(pd.Timestamp("2025-03-03", tz="UTC").timestamp())  # 2025-03-03 is a Monday


def write_fx(raw_dir: Path, **series: str) -> None:
    """One FRED csv per configured series; `series` overrides the body by series id."""
    (raw_dir / "fx").mkdir(parents=True, exist_ok=True)
    for sid, _ in market.FX_SERIES.values():
        body = series.get(sid, "2025-03-03,1.0\n")
        (raw_dir / "fx" / f"{sid}.csv").write_text(f"observation_date,{sid}\n{body}")


def write_prices(raw_dir: Path, symbol: str, closes: list[float | None], offset: int = 0) -> None:
    """Yahoo-shaped chart json with one bar per weekday starting 2025-03-03."""
    (raw_dir / "prices").mkdir(parents=True, exist_ok=True)
    stamps = [MON + i * DAY - offset for i in range(len(closes))]
    result = {
        "meta": {"gmtoffset": offset},
        "timestamp": stamps,
        "indicators": {
            "adjclose": [{"adjclose": closes}],
            "quote": [{"volume": [100] * len(closes)}],
        },
    }
    payload = {"chart": {"result": [result]}}
    (raw_dir / "prices" / f"{symbol}.json").write_text(json.dumps(payload))


def test_load_fx_inverts_per_usd_series_and_keeps_usd_per_unit_series(tmp_path):
    write_fx(tmp_path, DEXDNUS="2025-03-03,8.0\n", DEXUSEU="2025-03-03,1.25\n")
    fx = market.load_fx(tmp_path).set_index("currency")
    assert fx.loc["DKK", "usd_per_unit"] == pytest.approx(0.125)
    assert fx.loc["EUR", "usd_per_unit"] == pytest.approx(1.25)
    assert set(fx.index) == set(market.FX_SERIES)
    assert pd.api.types.is_datetime64_any_dtype(fx["date"])


def test_load_fx_drops_missing_markers_without_filling(tmp_path):
    write_fx(tmp_path, DEXKOUS="2025-03-03,1000\n2025-03-04,.\n2025-03-05,2000\n")
    krw = market.load_fx(tmp_path).query("currency == 'KRW'")
    assert list(krw["date"]) == [pd.Timestamp("2025-03-03"), pd.Timestamp("2025-03-05")]
    assert not krw["usd_per_unit"].isna().any()


def test_load_prices_converts_same_day_and_falls_back_to_earlier_fx_only(tmp_path):
    # EUR rate exists on Mar 3 and Mar 5; Mar 4 must use Mar 3, never Mar 5
    write_fx(tmp_path, DEXUSEU="2025-03-03,1.0\n2025-03-05,2.0\n")
    write_prices(tmp_path, "HLAG.DE", [10.0, 10.0, 10.0])
    fx = market.load_fx(tmp_path)
    out = market.load_prices(tmp_path, fx, {"hapag-lloyd": ("HLAG.DE", "EUR")})
    assert list(out["adj_close_usd"]) == [10.0, 10.0, 20.0]


def test_load_prices_drops_days_before_first_fx_rather_than_using_a_later_one(tmp_path):
    write_fx(tmp_path, DEXUSEU="2025-03-04,1.0\n")
    write_prices(tmp_path, "HLAG.DE", [10.0, 10.0])
    listings = {"hapag-lloyd": ("HLAG.DE", "EUR")}
    out = market.load_prices(tmp_path, market.load_fx(tmp_path), listings)
    assert list(out["date"]) == [pd.Timestamp("2025-03-04")]


def test_load_prices_uses_local_trading_date_and_skips_missing_closes(tmp_path):
    write_fx(tmp_path)
    # Korean session opens 00:00 UTC; the local date is the same day, and a null close is dropped
    write_prices(tmp_path, "011200.KS", [100.0, None, 300.0], offset=9 * 3600)
    out = market.load_prices(tmp_path, market.load_fx(tmp_path), {"hmm": ("011200.KS", "KRW")})
    assert list(out["date"]) == [pd.Timestamp("2025-03-03"), pd.Timestamp("2025-03-05")]


def test_load_prices_matches_the_prices_contract_and_leaves_usd_untouched(tmp_path):
    write_fx(tmp_path)
    write_prices(tmp_path, "ZIM", [20.0, 21.0])
    write_prices(tmp_path, "MAERSK-B.CO", [1000.0, 1000.0])
    out = market.load_prices(
        tmp_path,
        market.load_fx(tmp_path),
        {"zim": ("ZIM", "USD"), "maersk": ("MAERSK-B.CO", "DKK")},
    )
    validate_prices(out)
    assert list(out.columns) == ["carrier", "date", "adj_close_usd", "volume"]
    assert list(out[out["carrier"] == "zim"]["adj_close_usd"]) == [20.0, 21.0]
    assert out["volume"].dtype == float


def test_find_jumps_lists_moves_beyond_threshold_per_carrier():
    dates = pd.to_datetime(["2025-03-03", "2025-03-04", "2025-03-05"])
    prices = pd.DataFrame(
        {
            "carrier": ["a", "a", "a", "b", "b", "b"],
            "date": list(dates) * 2,
            # a doubles on day 2; b's first row must not compare against a's last row
            "adj_close_usd": [10.0, 20.0, 20.0, 40.0, 41.0, 20.0],
            "volume": [1.0] * 6,
        }
    )
    jumps = market.find_jumps(prices, 0.25)
    assert list(zip(jumps["carrier"], jumps["date"], strict=True)) == [
        ("a", dates[1]),
        ("b", dates[2]),
    ]
    assert jumps["ret"].tolist() == pytest.approx([1.0, 20 / 41 - 1])
    assert market.find_jumps(prices, 1.5).empty
