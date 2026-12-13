import numpy as np
import pandas as pd
import pytest

from nowcast import robustness

CARRIERS = ["cosco", "maersk", "zim"]


@pytest.fixture
def captured(monkeypatch):
    """Stub the pipeline stages and record what evaluate and trades receive."""
    panel = pd.DataFrame(
        [(c, pd.Timestamp(f"{y}-12-31")) for c in CARRIERS for y in range(2019, 2025)],
        columns=["carrier", "fiscal_period_end"],
    )
    seen = {}
    monkeypatch.setattr(robustness, "build_panel", lambda *a, **k: panel)
    monkeypatch.setattr(robustness, "fit_predict", lambda p, n: p.copy())

    def fake_evaluate(nowcasts, actuals):
        seen["nowcasts"], seen["actuals"] = nowcasts, actuals

    def fake_trades(nowcasts, panel, prices):
        seen["trade_nowcasts"], seen["prices"] = nowcasts, prices

    monkeypatch.setattr(robustness, "evaluate", fake_evaluate)
    monkeypatch.setattr(robustness, "trades", fake_trades)
    monkeypatch.setattr(robustness, "summarize", lambda book, n_boot: {})
    return seen


def test_shuffle_keeps_values_and_dates():
    freight = pd.DataFrame(
        {
            "obs_date": pd.date_range("2020-01-31", periods=12, freq="ME"),
            "pub_date": pd.date_range("2020-03-15", periods=12, freq="ME"),
            "value": np.arange(12.0),
        }
    )
    out = robustness.shuffle_freight(freight, np.random.default_rng(0))
    assert sorted(out["value"]) == sorted(freight["value"])
    assert not out["value"].equals(freight["value"])
    pd.testing.assert_frame_equal(out[["obs_date", "pub_date"]], freight[["obs_date", "pub_date"]])


def test_drop_years_removes_only_those_years_from_scoring(captured):
    robustness.run_config(5, 6, None, None, None, drop_years=robustness.BOOM_YEARS)
    for key in ("nowcasts", "trade_nowcasts"):
        years = set(captured[key]["fiscal_period_end"].dt.year)
        assert years == {2019, 2023, 2024}
    assert len(captured["actuals"]) == 18  # panel handed to evaluate is untouched


def test_leave_out_removes_carrier_from_panel_and_prices(captured):
    prices = pd.DataFrame({"carrier": CARRIERS, "adj_close_usd": [1.0, 2.0, 3.0]})
    robustness.run_config(5, 6, None, None, prices, leave_out="maersk")
    assert "maersk" not in set(captured["actuals"]["carrier"])
    assert "maersk" not in set(captured["nowcasts"]["carrier"])
    assert set(captured["prices"]["carrier"]) == {"cosco", "zim"}


def test_check_headline_raises_on_mismatch():
    entry = {
        "n_trades": 86,
        "hit_rate": 0.5,
        "mean_net_ret": 0.004,
        "t_stat_net_ret": 0.49,
        "revenue_mape": {"dl": 10.0},
        "rate_mape": {"dl": 8.0},
        "dm_p_dl_vs_naive": 0.1,
        "dm_p_dl_vs_seasonal": 0.2,
    }
    accuracy = {
        "revenue": {
            "models": {"dl": {"pooled": {"mape": 10.0}}},
            "dm": {"naive": {"pooled": {"p_value": 0.1}}, "seasonal": {"pooled": {"p_value": 0.2}}},
        },
        "rate_per_teu": {"models": {"dl": {"pooled": {"mape": 8.0}}}},
    }
    summary = {
        "n_trades": 86,
        "hit_rate": {"value": 0.5},
        "mean_net_ret": {"value": 0.004 * (1 + 1e-7)},
        "t_stat_net_ret": {"value": 0.49},
    }
    robustness.check_headline(entry, accuracy, summary)
    summary["hit_rate"]["value"] = 0.51
    with pytest.raises(AssertionError, match="hit_rate"):
        robustness.check_headline(entry, accuracy, summary)
