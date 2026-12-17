# Twin Cities cross-country ski trails map

A Mapbox web map of cross-country ski trails in the 7-county Twin Cities metro, colored by grooming (classic, skate, both).

Live page: https://adisonsmith.github.io/maps/ski-trails/

## Files

| File | What it is |
|---|---|
| `index.html` | The whole map: styles, legend/filter panel and map logic. |
| `ski-trails.geojson` | Built trail data. Generated, don't edit by hand; must stay next to `index.html`. |
| `tools/metro_ski_trails.py` | Downloads, harmonizes and park-joins the data (standard library only). |

## Data sources

| Source | Layer | Ski filter |
|---|---|---|
| Three Rivers Park District | `TrailCenterlines_Public_Viewing/FeatureServer/0` | `Winter_Type LIKE '%Cross-country%'` |
| Dakota County Parks | `DCGIS_OL_ParksRecreation/MapServer/7` (County Parks Trails, Winter) | `WINTER_USE IN ('Cross-Country Ski','Skate Skiing')` |
| OpenStreetMap (Overpass) | ways in a metro bounding box, clipped to the 7 counties | `piste:type=nordic` |
| US Census TIGERweb | `State_County/MapServer/1` | the 7 county outlines used for that clip |
| Met Council | `MetroCollaborativeParks/FeatureServer/0` | park polygons, used to name the park each segment is in |

OSM is the only source for Minneapolis/Loppet, Ramsey County, Saint Paul, Anoka, Washington, Carver and Scott County parks, the state parks and city/golf-course trails. OSM lines inside Three Rivers and Dakota County parks duplicate the agency data, so they are flagged `overlaps_agency_data` and hidden by default.

## Updating the data

`.github/workflows/ski-trails-data.yml` rebuilds `ski-trails.geojson` every Monday, whenever the script changes, and on demand (Actions tab → *Build ski trail data* → *Run workflow*). It only commits if the data changed, and fails without writing anything if fewer than 1,400 segments come back (normally about 1,650; a lower count means a source was down), so the last good data stays up.

To build it locally instead:

```
cd maps/ski-trails
python tools/metro_ski_trails.py -o ski-trails.geojson
```

## Fields

`source`, `agency`, `park` (agency's own park name), `park_name` / `park_agency` / `park_county` (from Met Council polygons), `trail_name`, `technique` (`classic`, `skate`, `classic+skate`), `lit`, `snowmaking`, `shared_use`, `overlaps_agency_data`, `length_m` (geodesic), `raw_use` (the source's original use text), and for OSM `osm_id` and `difficulty`.
