import numpy as np
import pandas as pd
import pytest

from nowcast import backtest
from nowcast.schemas import validate_backtest

FPE = pd.Timestamp("2025-03-31")


def make_inputs(rows):
    """rows: (carrier, seasonal, dl, cutoff, report) -> nowcasts and panel frames."""
    nowcasts, panel = [], []
    for carrier, seasonal, dl, cutoff, report in rows:
        for model, pred in (("seasonal", seasonal), ("dl", dl)):
            nowcasts.append((carrier, FPE, pd.Timestamp(cutoff), model, pred, 1.0))
        panel.append((carrier, FPE, pd.Timestamp(report), pd.Timestamp(cutoff)))
    nowcasts = pd.DataFrame(
        nowcasts,
        columns=[
            "carrier",
            "fiscal_period_end",
            "cutoff_date",
            "model",
            "revenue_pred_usd",
            "rate_per_teu_pred_usd",
        ],
    )
    panel = pd.DataFrame(
        panel, columns=["carrier", "fiscal_period_end", "report_date", "cutoff_date"]
    )
    return nowcasts, panel


def make_prices(**series):
    """series: carrier -> {date: close}."""
    rows = [(c, pd.Timestamp(d), px, 1.0) for c, s in series.items() for d, px in s.items()]
    return pd.DataFrame(rows, columns=["carrier", "date", "adj_close_usd", "volume"])


# 2025-03-03 is a Monday; cutoff Wed 03-05 (trading day), report Mon 03-10
DAYS = ["2025-03-04", "2025-03-05", "2025-03-06", "2025-03-07", "2025-03-10", "2025-03-11"]


def two_carriers(**kw):
    nowcasts, panel = make_inputs(
        [
            ("a", 100.0, 110.0, "2025-03-05", "2025-03-10"),
            ("b", 100.0, 90.0, "2025-03-05", "2025-03-10"),
        ]
    )
    prices = make_prices(
        a=dict(zip(DAYS, [10, 10, 10, 10, 10, 11], strict=True)),
        b=dict(zip(DAYS, [20, 20, 20, 20, 20, 19], strict=True)),
    )
    return backtest.trades(nowcasts, panel, prices, **kw)


def test_toy_return_math():
    out = two_carriers().set_index("carrier")
    # a: entry 03-06 close 10, exit 03-11 close 11 -> +10%; b: 20 -> 19 -> -5%
    assert out.loc["a", "signal"] == pytest.approx(0.10)
    assert out.loc["b", "signal"] == pytest.approx(-0.10)
    assert out.loc["a", "position"] == 1
    assert out.loc["b", "position"] == -1
    assert out.loc["a", "gross_ret"] == pytest.approx(1 * (0.10 - (-0.05)))
    assert out.loc["b", "gross_ret"] == pytest.approx(-1 * (-0.05 - 0.10))
    assert out.loc["a", "entry_date"] == pd.Timestamp("2025-03-06")
    assert out.loc["a", "exit_date"] == pd.Timestamp("2025-03-11")
    validate_backtest(out.reset_index())


def test_costs_subtract_two_sides():
    free = two_carriers(cost_bps_per_side=0)
    paid = two_carriers(cost_bps_per_side=25)
    assert (free["net_ret"] == free["gross_ret"]).all()
    assert np.allclose(paid["gross_ret"] - paid["net_ret"], 0.005)


@pytest.mark.parametrize("cutoff", ["2025-03-05", "2025-03-08"])  # trading day, Saturday
def test_trade_dates_strictly_after_cutoff_and_report(cutoff):
    nowcasts, panel = make_inputs(
        [
            ("a", 100.0, 110.0, cutoff, "2025-03-10"),
            ("b", 100.0, 90.0, cutoff, "2025-03-10"),
        ]
    )
    prices = make_prices(
        a=dict(zip(DAYS, [10] * 6, strict=True)), b=dict(zip(DAYS, [20] * 6, strict=True))
    )
    out = backtest.trades(nowcasts, panel, prices)
    assert len(out) == 2
    assert (out["entry_date"] > pd.Timestamp(cutoff)).all()
    assert (out["exit_date"] > pd.Timestamp("2025-03-10")).all()
    assert (
        out["entry_date"] == pd.Timestamp("2025-03-06" if cutoff == "2025-03-05" else "2025-03-10")
    ).all()


def test_benchmark_uses_last_close_on_or_before_for_holiday_peer():
    nowcasts, panel = make_inputs(
        [
            ("a", 100.0, 110.0, "2025-03-05", "2025-03-10"),
            ("b", 100.0, 100.0, "2025-03-05", "2025-03-10"),
        ]
    )
    # b is closed on the entry day 03-06 and trades 03-05 at 20; exit 03-11 at 22
    prices = make_prices(
        a=dict(zip(DAYS, [10, 10, 10, 10, 10, 10], strict=True)),
        b={
            "2025-03-04": 18,
            "2025-03-05": 20,
            "2025-03-07": 21,
            "2025-03-10": 21,
            "2025-03-11": 22,
        },
    )
    out = backtest.trades(nowcasts, panel, prices)
    # b has zero signal so only a trades; benchmark = b from 03-05 close (20) to 03-11 (22) = +10%
    assert len(out) == 1
    assert out["gross_ret"].iloc[0] == pytest.approx(0.0 - 0.10)


def test_zero_signal_makes_no_trade():
    nowcasts, panel = make_inputs(
        [
            ("a", 100.0, 100.0, "2025-03-05", "2025-03-10"),
            ("b", 100.0, 90.0, "2025-03-05", "2025-03-10"),
        ]
    )
    prices = make_prices(
        a=dict(zip(DAYS, [10] * 6, strict=True)), b=dict(zip(DAYS, [20] * 6, strict=True))
    )
    assert list(backtest.trades(nowcasts, panel, prices)["carrier"]) == ["b"]


@pytest.mark.parametrize(
    ("cutoff", "kept"),
    [("2026-02-12", True), ("2026-02-13", False)],  # entry Fri 02-13 vs Mon 02-16
)
def test_zim_excluded_from_deal_date(cutoff, kept):
    nowcasts, panel = make_inputs([("zim", 100.0, 110.0, cutoff, "2026-02-19")])
    days = pd.bdate_range("2026-02-09", "2026-02-24").strftime("%Y-%m-%d")
    prices = make_prices(zim=dict.fromkeys(days, 10.0), a=dict.fromkeys(days, 20.0))
    assert (not backtest.trades(nowcasts, panel, prices).empty) is kept


def test_zim_not_a_peer_after_deal_date():
    nowcasts, panel = make_inputs([("a", 100.0, 110.0, "2026-02-13", "2026-02-19")])  # entry 02-16
    days = pd.bdate_range("2026-02-09", "2026-02-24").strftime("%Y-%m-%d")
    exit_day = "2026-02-20"
    prices = make_prices(
        a=dict.fromkeys(days, 10.0),
        b={d: 22.0 if d >= exit_day else 20.0 for d in days},
        zim=dict.fromkeys(days, 10.0),
    )
    # b +10%; zim 0% would pull the basket to +5%
    assert backtest.trades(nowcasts, panel, prices)["gross_ret"].iloc[0] == pytest.approx(-0.10)


def test_bootstrap_deterministic_for_fixed_seed():
    rng = np.random.default_rng(1)
    quarters = pd.to_datetime(["2024-03-31", "2024-06-30", "2024-09-30", "2024-12-31"] * 3)
    book = pd.DataFrame(
        {
            "carrier": ["a"] * 4 + ["b"] * 4 + ["c"] * 4,
            "fiscal_period_end": quarters,
            "signal": rng.normal(size=12),
            "position": 1,
            "gross_ret": rng.normal(0.01, 0.05, 12),
        }
    )
    book["net_ret"] = book["gross_ret"] - 0.005
    first = backtest.summarize(book, n_boot=200, seed=3)
    again = backtest.summarize(book, n_boot=200, seed=3)
    assert first == again
    assert first["n_trades"] == 12
    assert first["n_quarters"] == 4
    assert first["boot_ci95_net_ret"]["low"] < first["mean_net_ret"]["value"]
    assert first["boot_ci95_net_ret"]["high"] > first["mean_net_ret"]["value"]
