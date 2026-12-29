# Bengaluru Metro Demand and Station Access

Which stations concentrate departures, where are the busiest directional pairs and which catchments have little overlap with the rest of the system?

Map hourly metro journeys, directional demand and station catchment overlap in Bengaluru using spatial SQL and projected coordinates.

**Measured result** — Across 1–18 August 2025 the feed recorded 12,059,475 journeys. The 19:00 hour accounted for 1,115,761. The union of 800 m station buffers measured 128.9 km².

![Running application](dashboard.png)

## How it works

```mermaid
flowchart LR
  A0["Hourly OD counts and GTFS"] --> A1["Station matching"] --> A2["UTM projection"] --> A3["Spatial joins and clusters"] --> A4["Hourly profiles"] --> A5["Interactive atlas"]
```

Read 1,273,629 records at date, hour, origin and destination grain. Check unique keys, nonnegative counts, hour bounds and station coverage. Keep same-station journeys in overall totals and remove them from directional pair ranks. Join all 83 names exactly to station-level GTFS coordinates. Drop five unmatched geographic stops. Use adjacent stops from Green, Purple and Yellow line trips to draw schematic segments.

Transform WGS84 longitude and latitude to UTM 43N (EPSG 32643) using explicit XY order. Union 800 m station buffers with Shapely. DuckDB Spatial counts neighbors within 1,600 m, the touching distance of two equal buffers. Two stations had zero such neighbors. DBSCAN identifies four station clusters at 1,500 m with three samples including the point itself. The heatmap sums demand in projected 2 km bins. Cluster membership describes spacing and is independent of passenger counts.

**Technologies** — Python, DuckDB Spatial, spatial SQL, Parquet, pandas, pyproj, Shapely, scikit-learn DBSCAN, FastAPI, Plotly.

## Data and permissions

Vivek Matthew · [Namma Metro hourly ridership](https://github.com/Vonter/bmrcl-ridership-hourly) via BMRCL RTI and [unofficial BMRCL GTFS](https://github.com/Vonter/bmrcl-gtfs) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). BMRCL retains rights to individual contents. Derived database and report data offered under ODbL. Source versions and conversion code are included.

The MIT license covers original code. External inputs retain their source terms.

## Reproduce

Use a clean checkout and Python 3.12. From the repository root in PowerShell run the following. Linux users can substitute `python3.12` and `.venv/bin/python`.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python pipeline.py
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open [the dashboard](http://127.0.0.1:8000) and [API docs](http://127.0.0.1:8000/docs). Use Ctrl+C to stop. Keep the server local. Rebuild from trusted sources only.

Choose Benniganahalli, select 19:00 and switch between the heatmap and station clusters. Click a station to see its complete hourly profile and five busiest destinations. The hour changes the map demand layer. The destination table and headline totals cover all hours. Export the JSON report.

### Attribution and offline use

Station geography © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) via Vivek Matthew’s unofficial GTFS. Ridership © BMRCL, obtained through RTI. See the [data dictionary](https://github.com/Vonter/bmrcl-ridership-hourly/blob/main/DATA.md). Both database sources and the derived data are offered under ODbL 1.0. Preserve notices when reusing the map. The first build needs internet access for the pinned data and DuckDB Spatial extension. Once built, the interactive map uses local coordinates without external tile requests. The selected feed covers 18 days, including a changing network. Zero fill is for absent hourly cells and cannot distinguish missing records from observed zero traffic.

## Interpreting the evidence

Majestic had the most recorded origins. Benniganahalli to Majestic was the largest distinct directional pair at 44,477 journeys. Review evening access at the largest origins, then collect platform and street counts before changing capacity. A second build reproduced the same report.

[Machine-readable run](report.json) · Local pytest — 5 passed with warnings treated as errors. Browser checks covered desktop interaction and narrow screen width.

**Limitations** — The unofficial GTFS version is dated 5 December 2026, later than the observation period. Station points and straight segments lack surveyed accuracy. Buffers ignore barriers, service availability, entrances and population. No walking times, actual paths, train loads, live traffic or citywide mode share can be inferred.

**Next experiment** — Compare the circular proxy with walking-network isochrones and audit barriers.

## Repository map

- `source.py` pins both releases by commit and digest. `pipeline.py` builds the station crosswalk, hourly series, links and catchments.
- `catchments.sql` performs the projected distance join.
- `app.py` serves the API and `index.html` contains the interactive dashboard.
- `test_*.py` exercises local contracts and `.github/workflows` defines the hosted checks.

[Learning guide](LEARNING_GUIDE.md) · [Interview practice](INTERVIEW_GUIDE.md) · [Résumé guide](RESUME_GUIDE.md) · [Checks](https://github.com/Karanaldo-07/urban-mobility-intelligence/actions)

[Karan Sampat Bise](https://github.com/Karanaldo-07) · Data Analytics Project · Personal portfolio work. AI tools supported development and documentation.
