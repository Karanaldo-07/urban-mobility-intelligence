import duckdb
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app import app
from pipeline import demand, project


def test_projection():
    frame = project(pd.DataFrame(dict(lon=[77.6, 77.61], lat=[13.0, 13.0])))
    assert 1070 < frame.x.diff().iloc[1] < 1100
    assert frame.y.between(1400000, 1500000).all()


def test_corrupt():
    c = duckdb.connect()
    c.execute("create table flows as select 1 service,1 h,'a' src,'b' dst,2 n")
    assert demand(c)[2] == [("a", "b", 2)]
    c.execute("insert into flows select * from flows")
    with pytest.raises(ValueError):
        demand(c)


def report():
    return TestClient(app).get("/report").json()


def test_volume():
    d = report()
    assert sum(sum(x["hours"]) for x in d["stations"]) == d["trips"] == 12059475
    assert all(len(x["hours"]) == 24 for x in d["stations"])


def test_spatial_join():
    d = report()
    for x in d["stations"]:
        assert x["neighbors"] == sum(
            0 < (x["x"] - y["x"]) ** 2 + (x["y"] - y["y"]) ** 2 <= 1600**2
            for y in d["stations"]
        )
    assert d["area"] < len(d["stations"]) * 3.142 * 0.8**2


def test_network():
    d = report()
    assert {n for e in d["edges"] for n in e[1:]} == {s["name"] for s in d["stations"]}
    assert all(dest != s["name"] for s in d["stations"] for dest, n in s["top"])
