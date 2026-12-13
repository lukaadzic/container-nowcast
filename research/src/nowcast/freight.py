"""BLS deep-sea freight producer price indexes, first-release values from ALFRED vintages."""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

from nowcast.schemas import validate_freight

__all__ = ["DEFAULT_SERIES", "fetch_freight", "find_gaps", "load_freight"]

DEFAULT_SERIES = ["PCU483111483111"]
RAW_DIR = Path("research/data/raw/freight")
_URL = "https://api.stlouisfed.org/fred/series/observations"
_TIMEOUT = 30


def _get(url: str) -> bytes:
    for attempt in (1, 2):
        try:
            with urllib.request.urlopen(url, timeout=_TIMEOUT) as resp:
                return resp.read()
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise
    raise AssertionError("unreachable")


def fetch_freight(series_ids: list[str], raw_dir: Path = RAW_DIR) -> list[Path]:
    """Download every vintage of each series into raw_dir/<series_id>.json."""
    key = os.environ.get("FRED_API_KEY")
    if not key:
        raise SystemExit(
            "FRED_API_KEY is not set. Get a free key at "
            "https://fred.stlouisfed.org/docs/api/api_key.html"
        )
    raw_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for series_id in series_ids:
        query = urllib.parse.urlencode(
            {
                "series_id": series_id,
                "api_key": key,
                "file_type": "json",
                "realtime_start": "1776-07-04",
                "realtime_end": "9999-12-31",
            }
        )
        try:
            body = _get(f"{_URL}?{query}")
        except urllib.error.HTTPError as err:
            # the URL carries the key, so report only the status
            raise SystemExit(f"{series_id}: FRED returned HTTP {err.code}") from None
        except (urllib.error.URLError, TimeoutError) as err:
            raise SystemExit(f"{series_id}: request failed ({type(err).__name__})") from None
        path = raw_dir / f"{series_id}.json"
        path.write_bytes(body)
        paths.append(path)
    return paths


def load_freight(raw_dir: Path = RAW_DIR) -> pd.DataFrame:
    """First published value per observation month, dated by the vintage that first carried it.

    ALFRED's earliest vintage is a backfill of history, not a release, so observations first seen
    there are dropped. Missing months stay missing (see find_gaps).
    """
    frames = []
    for path in sorted(raw_dir.glob("*.json")):
        rows = json.loads(path.read_text())["observations"]
        raw = pd.DataFrame(rows, columns=["realtime_start", "date", "value"])
        raw = raw[raw["value"] != "."]
        df = pd.DataFrame(
            {
                "index_id": path.stem,
                "obs_date": pd.to_datetime(raw["date"]),
                "pub_date": pd.to_datetime(raw["realtime_start"]),
                "value": raw["value"].astype(float),
            }
        )
        if df.empty:
            continue
        df = df.sort_values(["obs_date", "pub_date"]).drop_duplicates("obs_date")
        frames.append(df[df["pub_date"] > df["pub_date"].min()])
    if not frames:
        raise SystemExit(f"no freight vintages in {raw_dir}; run `make data`")
    out = pd.concat(frames, ignore_index=True)
    return validate_freight(out.sort_values(["index_id", "obs_date"]).reset_index(drop=True))


def find_gaps(df: pd.DataFrame) -> pd.DataFrame:
    """Months missing between each index's first and last observation."""
    gaps = []
    for index_id, group in df.groupby("index_id"):
        have = pd.DatetimeIndex(group["obs_date"])
        full = pd.date_range(have.min(), have.max(), freq="MS")
        gaps.append(pd.DataFrame({"index_id": index_id, "obs_date": full.difference(have)}))
    if not gaps:
        return pd.DataFrame({"index_id": [], "obs_date": pd.to_datetime([])})
    return pd.concat(gaps, ignore_index=True)


def main() -> None:
    fetch_freight(sys.argv[1:] or DEFAULT_SERIES)
    df = load_freight()
    lag = (df["pub_date"] - df["obs_date"]).dt.days
    print(f"{len(df)} rows, {df['obs_date'].min():%Y-%m} to {df['obs_date'].max():%Y-%m}")
    print(f"median pub lag from obs_date: {lag.median():.0f} days; gaps: {len(find_gaps(df))}")


if __name__ == "__main__":
    main()
