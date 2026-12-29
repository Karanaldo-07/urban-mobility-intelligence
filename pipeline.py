"""Map measured demand to a later spatial reference. No inferred travel paths."""

import json
import logging
import zipfile
from pathlib import Path

import duckdb
import pandas as pd
from pyproj import Transformer
from shapely import Point, union_all
from sklearn.cluster import DBSCAN

from source import acquire

ROOT = Path(__file__).parent


def geography():
    with zipfile.ZipFile(acquire("bmrcl.zip")) as z:
        s = pd.read_csv(z.open("stops.txt"))
        trips = pd.read_csv(z.open("trips.txt"))[["trip_id", "route_id"]]
        times = pd.read_csv(
            z.open("stop_times.txt"), usecols=["trip_id", "stop_id", "stop_sequence"]
        )
        parent = s[s.location_type == 1][
            ["stop_id", "stop_name", "stop_lon", "stop_lat"]
        ].copy()
        parent.columns = ["code", "name", "lon", "lat"]
        if (
            parent.name.duplicated().any()
            or not parent.lon.between(77, 78).all()
            or not parent.lat.between(12, 14).all()
        ):
            raise ValueError("invalid parent station")
        times = times.merge(trips, on="trip_id").merge(
            s[["stop_id", "parent_station"]], on="stop_id"
        )
        times = times.sort_values(["trip_id", "stop_sequence"])
        times["next_code"] = times.groupby("trip_id").parent_station.shift(-1)
        pairs = (
            times[["route_id", "parent_station", "next_code"]]
            .dropna()
            .drop_duplicates()
        )
    return parent, pairs


def project(stations):
    t = Transformer.from_crs(4326, 32643, always_xy=True)
    stations = stations.copy()
    stations["x"], stations["y"] = t.transform(
        stations.lon.to_numpy(), stations.lat.to_numpy()
    )
    return stations


def demand(c):
    counts = c.execute(
        """select count(*),sum(n),count(distinct (service,h,src,dst)),count(*) filter(where n<=0 or h not between 0 and 23 or src is null or dst is null or h is null or n is null or service is null),min(service),max(service),count(distinct service) from flows"""
    ).fetchone()
    if counts[0] != counts[2] or counts[3]:
        raise ValueError("duplicate or invalid observation")
    hours = c.execute(
        "select src,h,sum(n)::bigint as rides from flows group by 1,2 order by 1,2"
    ).df()
    routes = c.execute("""select src,dst,sum(n)::bigint as rides from flows where src<>dst group by 1,2
 qualify row_number() over(partition by src order by sum(n) desc,dst)<=5 order by rides desc,src,dst""").fetchall()
    return counts, hours, routes


def build():
    c = duckdb.connect(config={"threads": 2, "memory_limit": "480MB"})
    try:
        c.execute("load spatial")
    except duckdb.Error:
        c.execute("install spatial;load spatial")
    c.read_parquet(str(acquire("stationpair-hourly.parquet"))).create_view("raw")
    c.execute(
        """create view flows as select Date::date as service,Hour as h,"Origin Station" as src,"Destination Station" as dst,Ridership as n from raw"""
    )
    counts, hours, routes = demand(c)
    parent, pairs = geography()
    names = set(hours.src)
    if names != set(
        x[0] for x in c.execute("select distinct dst from flows").fetchall()
    ) or not names <= set(parent.name):
        raise ValueError("station crosswalk changed")
    stations = project(parent[parent.name.isin(names)].sort_values("name"))
    c.register("stations", stations)
    nearby = c.execute((ROOT / "catchments.sql").read_text()).df()
    stations = stations.merge(nearby, on="name", validate="one_to_one")
    stations["cluster"] = DBSCAN(eps=1500, min_samples=3).fit_predict(
        stations[["x", "y"]]
    )
    # Simplified topology based on adjacent platforms. Reverse links collapse to one edge.
    lookup = stations.set_index("code").name.to_dict()
    edges = set()
    for line, a, b in pairs.itertuples(index=False):
        if (
            a in lookup
            and b in lookup
            and a != b
            and line in ("GREEN", "PURPLE", "YELLOW")
        ):
            edges.add((line, *sorted([lookup[a], lookup[b]])))
    if set(x for _, a, b in edges for x in [a, b]) != names:
        raise ValueError("incomplete geometry")
    area = (
        union_all(
            [
                Point(x, y).buffer(800, quad_segs=32)
                for x, y in stations[["x", "y"]].values
            ]
        ).area
        / 1e6
    )
    mapped = []
    h = (
        hours.pivot(index="src", columns="h", values="rides")
        .reindex(columns=range(24))
        .fillna(0)
        .astype(int)
    )
    for row in stations.to_dict("records"):
        row["nearest_m"] = None if pd.isna(row["nearest_m"]) else row["nearest_m"]
        row["hours"] = h.loc[row["name"]].tolist()
        row["total"] = sum(row["hours"])
        row["top"] = [[b, n] for a, b, n in routes if a == row["name"]]
        mapped.append(row)
    assert sum(r["total"] for r in mapped) == counts[1]
    report = dict(
        rows=counts[0],
        trips=counts[1],
        start=str(counts[4]),
        end=str(counts[5]),
        days=counts[6],
        omitted=len(parent) - len(names),
        area=round(area, 2),
        clusters=len(set(stations.cluster) - {-1}),
        isolated=int((stations.neighbors == 0).sum()),
        peak=int(h.sum().idxmax()),
        peak_volume=int(h.sum().max()),
        leader=h.sum(axis=1).idxmax(),
        largest=routes[0],
        stations=mapped,
        edges=sorted(edges),
    )
    logging.info(
        "%s", {k: v for k, v in report.items() if k not in ["stations", "edges"]}
    )
    (ROOT / "report.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    build()
