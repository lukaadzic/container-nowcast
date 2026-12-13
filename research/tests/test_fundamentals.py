from pathlib import Path

import pandas as pd
import pytest

from nowcast.fundamentals import load_fundamentals

HEADER = (
    "carrier,fiscal_period_end,report_date,revenue_basis,revenue_local,ebit_local,"
    "volume,volume_unit,reported_currency,source_url,note"
)
URL = "https://example.com/q"
OK = f"ACME,2025-03-31,2025-05-15,group,1000,100,10,TEU,USD,{URL},"
Q2 = OK.replace("03-31", "06-30").replace("05-15", "08-15")

# Q1 2025 EUR mean is (1.00 + 1.10 + 1.20) / 3 = 1.10. The rows on 2024-12-31 and
# 2025-04-01 sit just outside the quarter and must be ignored.
FX = pd.DataFrame(
    {
        "currency": ["EUR"] * 6,
        "date": pd.to_datetime(
            ["2024-12-31", "2025-01-02", "2025-02-14", "2025-03-31", "2025-04-01", "2025-06-30"]
        ),
        "usd_per_unit": [9.0, 1.00, 1.10, 1.20, 9.0, 9.0],
    }
)


def write(tmp_path: Path, *rows: str, name: str = "ACME") -> None:
    (tmp_path / f"{name}.csv").write_text("\n".join([HEADER, *rows]) + "\n")


def load(tmp_path: Path, *rows: str) -> pd.DataFrame:
    write(tmp_path, *rows)
    return load_fundamentals(FX, tmp_path)


def test_usd_passthrough(tmp_path):
    row = load(tmp_path, OK).iloc[0]
    assert row["fx_rate"] == 1.0
    assert row["revenue_usd"] == 1000e6
    assert row["ebit_usd"] == 100e6
    assert row["volume_teu"] == 10
    assert row["report_date"] == pd.Timestamp("2025-05-15")


def test_eur_uses_quarter_average(tmp_path):
    row = load(tmp_path, OK.replace("USD", "EUR")).iloc[0]
    assert row["fx_rate"] == pytest.approx(1.10)
    assert row["revenue_usd"] == pytest.approx(1000e6 * 1.10)
    assert row["ebit_usd"] == pytest.approx(100e6 * 1.10)


def test_quarter_ending_on_the_30th_excludes_previous_quarter_end(tmp_path):
    row = load(tmp_path, Q2.replace("USD", "EUR")).iloc[0]
    assert row["fx_rate"] == pytest.approx(9.0)


def test_ffe_doubles_to_teu(tmp_path):
    assert load(tmp_path, OK.replace("TEU", "FFE")).loc[0, "volume_teu"] == 20


def test_missing_stays_nan(tmp_path):
    row = load(tmp_path, f"ACME,2025-03-31,2025-05-15,group,1000,,,,USD,{URL},").iloc[0]
    assert pd.isna(row["ebit_usd"])
    assert pd.isna(row["volume_teu"])
    assert row["revenue_usd"] == 1000e6


def test_sorted_across_files(tmp_path):
    write(tmp_path, Q2, OK)
    write(tmp_path, OK.replace("ACME", "BETA"), name="BETA")
    out = load_fundamentals(FX, tmp_path)
    assert list(zip(out["carrier"], out["fiscal_period_end"].dt.month, strict=True)) == [
        ("ACME", 3),
        ("ACME", 6),
        ("BETA", 3),
    ]


@pytest.mark.parametrize(
    ("row", "message"),
    [
        (OK.replace("2025-05-15", "2025-03-31"), "ACME.csv row 2: report_date"),
        (OK.replace("2025-05-15", "2025-01-15"), "ACME.csv row 2: report_date"),
        (OK.replace(",1000,", ",0,"), "ACME.csv row 2: revenue must be positive"),
        (OK.replace(",1000,", ",-5,"), "ACME.csv row 2: revenue must be positive"),
        (OK.replace(URL, ""), "ACME.csv row 2: source_url is empty"),
        (OK.replace("TEU", "BOX"), "ACME.csv row 2: volume_unit"),
        (OK.replace("group", "total"), "ACME.csv row 2: revenue_basis"),
        (OK.replace("ACME", "OTHER"), "ACME.csv row 2: carrier must equal"),
        (OK.replace("2025-03-31", "March"), "ACME.csv: "),
        (OK.replace(",1000,", ",lots,"), "ACME.csv: "),
    ],
)
def test_row_errors(tmp_path, row, message):
    with pytest.raises(ValueError, match=message):
        load(tmp_path, row)


def test_duplicate_period_reports_second_row(tmp_path):
    with pytest.raises(ValueError, match=r"ACME.csv row 3: duplicate"):
        load(tmp_path, OK, OK)


def test_error_row_counts_from_header(tmp_path):
    with pytest.raises(ValueError, match=r"ACME.csv row 3: revenue must be positive"):
        load(tmp_path, OK, Q2.replace(",1000,", ",0,"))


@pytest.mark.parametrize(
    "header",
    [
        HEADER.replace(",note", ""),
        HEADER.replace("ebit_local,volume", "volume,ebit_local"),
    ],
)
def test_wrong_columns(tmp_path, header):
    (tmp_path / "ACME.csv").write_text(f"{header}\n{OK}\n")
    with pytest.raises(ValueError, match=r"ACME.csv: columns must be"):
        load_fundamentals(FX, tmp_path)


@pytest.mark.parametrize(
    ("row", "message"),
    [
        (
            OK.replace("USD", "EUR").replace("03-31", "09-30").replace("05-15", "11-15"),
            "2025-09-30",
        ),
        (OK.replace("USD", "KRW"), "no KRW fx rates"),
    ],
)
def test_missing_fx_raises(tmp_path, row, message):
    with pytest.raises(ValueError, match=message):
        load(tmp_path, row)


def test_empty_directory_raises(tmp_path):
    with pytest.raises(ValueError, match="no fundamentals CSVs"):
        load_fundamentals(FX, tmp_path)
