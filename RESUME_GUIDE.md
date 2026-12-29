# Bengaluru Metro Demand and Station Access

Which stations concentrate departures, where are the busiest directional pairs and which catchments have little overlap with the rest of the system? Map hourly metro journeys, directional demand and station catchment overlap in Bengaluru using spatial SQL and projected coordinates.

## Select evidence for a personal project

- Analyzed 1,273,629 hourly Bengaluru metro station-pair observations using DuckDB and Parquet.
- Matched all 83 origins to GTFS points and measured 128.9 km² of combined 800 m catchments.
- Built an interactive Plotly atlas with directional demand rankings, DBSCAN clusters and hourly heatmaps.

**Skills** — Python, DuckDB Spatial, spatial SQL, Parquet, pandas, pyproj, Shapely, scikit-learn DBSCAN, FastAPI, Plotly.

## Adapt for each role

- **Data Analyst** — Explored hourly travel demand and ranked directional station pairs with SQL.
- **Geospatial Analyst** — Projected station points, checked distance joins and measured overlapping catchments.

## Verification

Across 1–18 August 2025 the feed recorded 12,059,475 journeys. The 19:00 hour accounted for 1,115,761. The union of 800 m station buffers measured 128.9 km². The unofficial GTFS version is dated 5 December 2026, later than the observation period. Station points and straight segments lack surveyed accuracy. Buffers ignore barriers, service availability, entrances and population. No walking times, actual paths, train loads, live traffic or citywide mode share can be inferred.

Reproduce the [benchmark](report.json) before quoting the result. Avoid claims about paid employment or production impact.

[GitHub repository](https://github.com/Karanaldo-07/urban-mobility-intelligence)
