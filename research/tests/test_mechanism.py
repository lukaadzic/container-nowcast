import numpy as np
import pandas as pd
import pytest

from nowcast import mechanism
from test_model import make_panel


def changes(x: np.ndarray, y: np.ndarray) -> pd.DataFrame:
    q = 2010 * 12 + 3 + 3 * np.arange(len(x))
    return pd.DataFrame({"carrier": "maersk", "q": q, "d_freight": x, "d_rate": y})


@pytest.mark.parametrize("lag", [2, -2])
def test_lead_lag_peaks_at_the_shift(lag):
    """Carrier repeats freight `lag` quarters later, so freight leads when lag > 0."""
    x = np.random.default_rng(0).normal(size=60)
    y = np.roll(x, lag)
    out = mechanism.lead_lag(changes(x[5:-5], y[5:-5]))["pooled"]
    assert max(out, key=lambda k: out[k]["corr"]) == str(lag)
    assert out[str(lag)]["corr"] == pytest.approx(1.0)


def test_pass_through_recovers_lambda_and_half_life():
    rng = np.random.default_rng(1)
    n, lam = 600, 0.7
    freight = rng.normal(size=n)
    rate = np.zeros(n)
    for t in range(1, n):
        rate[t] = lam * rate[t - 1] + 0.3 * freight[t] + rng.normal(0, 0.1)
    df = pd.DataFrame(
        {
            "carrier": "zim",
            "log_freight": freight,
            "log_rate": rate,
            "prev_log_rate": np.r_[np.nan, rate[:-1]],
        }
    )
    out = mechanism.pass_through(df)["zim"]
    assert out["lambda"] == pytest.approx(lam, abs=0.05)
    assert out["b"] == pytest.approx(0.3, abs=0.05)
    assert out["half_life_quarters"] == pytest.approx(np.log(0.5) / np.log(lam), rel=0.15)
    assert out["n"] == n - 1


def test_dl_chg_ignores_quarters_reported_after_the_cutoff():
    panel = make_panel()
    t = 20
    late = panel.copy()
    late.loc[t - 1, "report_date"] = late.loc[t, "cutoff_date"] + pd.Timedelta(days=1)
    late.loc[t - 1, ["rate_per_teu_usd", "revenue_usd"]] = 1e9
    quarter = late.loc[t, "fiscal_period_end"]

    kept = mechanism.dl_chg(late, 8).set_index("fiscal_period_end").loc[quarter]
    without = mechanism.dl_chg(late.drop(index=t - 1), 8)
    dropped = without.set_index("fiscal_period_end").loc[quarter]
    assert kept["rate_per_teu_pred_usd"] == pytest.approx(dropped["rate_per_teu_pred_usd"])
    assert kept["rate_per_teu_pred_usd"] < 1e4  # anchored on the t-2 rate, not the 1e9 row


def test_dl_chg_later_rows_do_not_change_earlier_predictions():
    panel = make_panel()
    full = mechanism.dl_chg(panel, 8)
    head = mechanism.dl_chg(panel.iloc[:30], 8)
    expected = full[full["fiscal_period_end"] <= panel.loc[29, "fiscal_period_end"]]
    pd.testing.assert_frame_equal(head.reset_index(drop=True), expected.reset_index(drop=True))
