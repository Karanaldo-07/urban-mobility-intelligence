# Bengaluru Metro Demand and Station Access · Interview guide

## 30 seconds

Which stations concentrate departures, where are the busiest directional pairs and which catchments have little overlap with the rest of the system? Map hourly metro journeys, directional demand and station catchment overlap in Bengaluru using spatial SQL and projected coordinates. Across 1–18 August 2025 the feed recorded 12,059,475 journeys. The 19:00 hour accounted for 1,115,761. The union of 800 m station buffers measured 128.9 km².

## Two-minute walkthrough

Read 1,273,629 records at date, hour, origin and destination grain. Check unique keys, nonnegative counts, hour bounds and station coverage. Keep same-station journeys in overall totals and remove them from directional pair ranks. Join all 83 names exactly to station-level GTFS coordinates. Drop five unmatched geographic stops. Use adjacent stops from Green, Purple and Yellow line trips to draw schematic segments.

Transform WGS84 longitude and latitude to UTM 43N (EPSG 32643) using explicit XY order. Union 800 m station buffers with Shapely. DuckDB Spatial counts neighbors within 1,600 m, the touching distance of two equal buffers. Two stations had zero such neighbors. DBSCAN identifies four station clusters at 1,500 m with three samples including the point itself. The heatmap sums demand in projected 2 km bins. Cluster membership describes spacing and is independent of passenger counts.

Across 1–18 August 2025 the feed recorded 12,059,475 journeys. The 19:00 hour accounted for 1,115,761. The union of 800 m station buffers measured 128.9 km². Majestic had the most recorded origins. Benniganahalli to Majestic was the largest distinct directional pair at 44,477 journeys. Review evening access at the largest origins, then collect platform and street counts before changing capacity. A second build reproduced the same report.

The unofficial GTFS version is dated 5 December 2026, later than the observation period. Station points and straight segments lack surveyed accuracy. Buffers ignore barriers, service availability, entrances and population. No walking times, actual paths, train loads, live traffic or citywide mode share can be inferred.

For a live demonstration, use this path. Choose Benniganahalli, select 19:00 and switch between the heatmap and station clusters. Click a station to see its complete hourly profile and five busiest destinations. The hour changes the map demand layer. The destination table and headline totals cover all hours. Export the JSON report.

## Implementation map

- `source.py` pins both releases by commit and digest. `pipeline.py` builds the station crosswalk, hourly series, links and catchments.
- `catchments.sql` performs the projected distance join.
- `app.py` serves the API and `index.html` contains the interactive dashboard.
- `test_*.py` exercises local contracts and `.github/workflows` defines the hosted checks.

## Technical questions

**1. What operational question motivated this design?**

Which stations concentrate departures, where are the busiest directional pairs and which catchments have little overlap with the rest of the system?

**2. Which observations can you use?**

Vivek Matthew · [Namma Metro hourly ridership](https://github.com/Vonter/bmrcl-ridership-hourly) via BMRCL RTI and [unofficial BMRCL GTFS](https://github.com/Vonter/bmrcl-gtfs) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). BMRCL retains rights to individual contents. Derived database and report data offered under ODbL. Source versions and conversion code are included.

**3. How does one record reach the dashboard?**

Hourly OD counts and GTFS → Station matching → UTM projection → Spatial joins and clusters → Hourly profiles → Interactive atlas

**4. Why choose Bengaluru?**

The public dataset gives hourly station-pair observations with matching named geography and explicit reuse terms.

**5. What does one count mean?**

Reported journeys for a station pair in one date and hour cell. A person can appear in many journeys.

**6. Why project coordinates?**

Longitude and latitude use angular units. A metric plane makes the distance threshold meaningful.

**7. How did you avoid axis reversal?**

The transformer uses always_xy and the projection test checks an eastward displacement.

**8. Why 1,600 metres?**

Two circles of 800 m radius touch when their centers are 1,600 m apart. Including equality defines the neighbor rule.

**9. How do you prevent double-counting area?**

Union the polygons before measuring their combined area.

**10. What does DBSCAN noise mean?**

The station did not join a dense neighborhood at the chosen distance. It can still be busy.

**11. What is a spatial join?**

Here a row is paired with stations satisfying a distance predicate. A left join retains isolated stations.

**12. Why exclude same-station trips in one view?**

They count as recorded entries but have no distinct destination for corridor ranking.

**13. Why avoid deriving train occupancy?**

OD endpoints provide no train assignment or transfer path.

**14. How do you preserve a stable top five?**

Order by aggregate journeys then by destination before applying row number within origin.

**15. How is the heatmap computed?**

Each projected bin adds station counts. Selecting an hour changes the weights.

**16. What if a station is renamed?**

The exact-match check stops ingestion. Establish a dated and documented alias before rebuilding.

**17. How should the result be interpreted?**

Majestic had the most recorded origins. Benniganahalli to Majestic was the largest distinct directional pair at 44,477 journeys. Review evening access at the largest origins, then collect platform and street counts before changing capacity. A second build reproduced the same report.

**18. Which limitation matters most?**

The unofficial GTFS version is dated 5 December 2026, later than the observation period. Station points and straight segments lack surveyed accuracy. Buffers ignore barriers, service availability, entrances and population. No walking times, actual paths, train loads, live traffic or citywide mode share can be inferred.

**19. How can another developer verify the result?**

Recompute the sum of each station’s hourly array and compare with total journeys. Compare the regenerated report with the committed snapshot and inspect test failures before accepting a change.

**20. Which follow-up would you prioritize?**

Compare the circular proxy with walking-network isochrones and audit barriers.

## Reproduce the evidence

Use a clean checkout and Python 3.12. From the repository root in PowerShell run the following. Linux users can substitute `python3.12` and `.venv/bin/python`.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python pipeline.py
.\.venv\Scripts\python -m pytest -q
.\.venv\Scripts\python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open [the dashboard](http://127.0.0.1:8000) and [API docs](http://127.0.0.1:8000/docs). Use Ctrl+C to stop. Keep the server local. Rebuild from trusted sources only.
