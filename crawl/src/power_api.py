"""Small client for the NASA POWER daily point API (https://power.larc.nasa.gov/)."""
from __future__ import annotations

from datetime import date, datetime
from typing import Sequence, Union

import pandas as pd
import requests

DEFAULT_PARAMETERS = ("T2M", "QV2M", "RH2M", "PRECTOTCORR", "PS", "WS2M")
FILL_VALUE = -999  # NASA POWER marks missing observations with this number

DateLike = Union[date, datetime, pd.Timestamp]


class PowerAPI:
    url = "https://power.larc.nasa.gov/api/temporal/daily/point"

    def __init__(self, start: DateLike, end: DateLike, long: float, lat: float,
                 parameter: Sequence[str] | None = None, timeout: float = 60):
        if start > end:
            raise ValueError("start must not be after end")
        self.start = start
        self.end = end
        self.long = long
        self.lat = lat
        self.parameter = list(parameter or DEFAULT_PARAMETERS)
        self.timeout = timeout

    @property
    def params(self) -> dict[str, str]:
        return {
            "parameters": ",".join(self.parameter),
            "community": "RE",
            "longitude": str(self.long),
            "latitude": str(self.lat),
            "start": self.start.strftime("%Y%m%d"),
            "end": self.end.strftime("%Y%m%d"),
            "format": "JSON",
        }

    def get_weather(self) -> pd.DataFrame:
        """Return one row per day, with missing observations as NaN."""
        response = requests.get(self.url, params=self.params, timeout=self.timeout)
        response.raise_for_status()
        df = pd.DataFrame.from_dict(response.json()["properties"]["parameter"])
        df.index = pd.to_datetime(df.index, format="%Y%m%d")
        df.index.name = "DATE"  # the notebooks read this column name
        return df.mask(df == FILL_VALUE)
