import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

import main as crawl
import sendtoazure
from src import power_api


def client(**kwargs):
    return power_api.PowerAPI(pd.Timestamp("2023-01-01"), pd.Timestamp("2023-01-02"), 106.8, 10.9, **kwargs)


def test_custom_parameters_are_used():
    assert client(parameter=["T2M", "PS"]).params["parameters"] == "T2M,PS"
    assert client().params["parameters"].startswith("T2M,QV2M")


def test_rejects_reversed_dates():
    with pytest.raises(ValueError):
        power_api.PowerAPI(pd.Timestamp("2023-02-01"), pd.Timestamp("2023-01-01"), 0, 0)


def test_missing_values_become_nan(monkeypatch):
    payload = {"properties": {"parameter": {"T2M": {"20230101": 26.5, "20230102": -999}}}}
    response = SimpleNamespace(raise_for_status=lambda: None, json=lambda: payload)
    monkeypatch.setattr(power_api.requests, "get", lambda *a, **k: response)
    df = client().get_weather()
    assert df.index[0] == pd.Timestamp("2023-01-01")
    assert df["T2M"].iloc[0] == 26.5 and np.isnan(df["T2M"].iloc[1])


def test_config_reports_missing_keys(tmp_path):
    path = tmp_path / "config.yaml"
    path.write_text("lat: 1\nlon: 2\n")
    with pytest.raises(ValueError, match="start_date, end_date"):
        crawl.load_config(path)


class FakeBatch(list):
    def add(self, event):
        if len(self) == 2:
            raise ValueError("full")
        self.append(event)


def test_every_row_is_one_parseable_event(tmp_path):
    csv = tmp_path / "w.csv"
    pd.DataFrame({"date": ["a", "b", "c", "d", "e"], "T2M": [1.0, 2.0, None, 4.0, 5.0]}).to_csv(csv, index=False)
    batches = []
    producer = SimpleNamespace(create_batch=FakeBatch, send_batch=batches.append)
    assert sendtoazure.send_events(producer, sendtoazure.read_events(csv), lambda body: body) == 5
    assert [len(b) for b in batches] == [2, 2, 1]
    rows = [json.loads(event) for batch in batches for event in batch]
    assert [r["date"] for r in rows] == list("abcde") and rows[2]["T2M"] is None
