# Superior Hiking Trail map

An interactive web map of Minnesota's Superior Hiking Trail. It shows the trail, spur trails, campsites, trailheads, resupply towns and package holds, plus live SHTA trail conditions and weather.

Live page: https://adisonsmith.github.io/maps/sht-map/ (embedded on `projects/superior-hiking-trail.html`).

## Files

| File | What it is |
|---|---|
| `index.html` | The whole app: styles (`<style>`), the trailhead-sign menu (HTML) and the map logic (`<script>`). |
| `sht-data.json` | Cleaned trail line, spur trails, 94 campsites with names and mile numbers, and trailhead miles. Must stay next to `index.html`. |
| `tools/build_data.py` | Rebuilds `sht-data.json` from a new SHT GPX export. |
| `tools/arc_camps.json` | Campsite names and tent-pad counts from the 2020 SHT_campsites layer, used to name the GPX campsites. |
| `tools/th_names.json` | Trailhead names and locations from the Mapbox style, used for trailhead miles. |

## Where things are styled

- **Mapbox Studio** (style `adisonsmith/cmupy21u0000o01s138yr13nk`): basemap, the main trail line (`sht-trail`), trailheads, resupply towns, and the icons. Publish in Studio to update the map.
- **`index.html`**: everything the page adds. Search the script for the layer id:
  `camps`, `camps-alert`, `cond-hl` (trail alert sections), `spurs`, `miles-5` / `miles-1` (mile markers), `streams`, `pkg` (package holds, icon in `PKG_ICON`), `nws-fill` / `nws-line`, `radar`, `hrrr`.
  The sign, planks, logo plaque and panel are in the `<style>` block (`.plank`, `#panel`, `.plaque`).

## Live data (fetched each time the page loads)

- SHTA trail conditions: `superiorhiking.org/wp-json/wp/v2/pages?slug=trail-conditions`
- Streams: MN DNR stream type layer (ArcGIS)
- Fallback campsites if `sht-data.json` is missing: 2020 SHT_campsites (ArcGIS)
- Radar and HRRR forecast radar: Iowa Environmental Mesonet
- Weather alerts: api.weather.gov

## Updating the trail data

1. Put the new GPX files in a folder (`SHT Main Trail.gpx`, `SHT Spur Trails.gpx`, `campsite.gpx`).
2. Run `python tools/build_data.py path/to/that/folder`. It writes a fresh `sht-data.json` here and prints any campsites whose names need checking.
3. Commit both files. The mile markers and trail-alert highlights recalculate from the new line automatically.

## Notes

- Mileage is measured along the GPS line from the southern terminus, so it won't match the guidebook exactly.
- The Mapbox token in `index.html` is a public token. Restrict it to `adisonsmith.github.io` in your Mapbox account.
- Package-hold details come from a 2018 SHTA list. Confirm before mailing anything.
- Not affiliated with the Superior Hiking Trail Association.
## Trailheads (`trailheads.json`)

Trailhead names and popup details come from the **SHT trailheads** Sheet, which was filled from the
SHTA trail-section pages (superiorhiking.org/trail-sections). Each row also has the trail mile and
coordinates of its point on the map.

To update:

1. Edit the Sheet, then download it as CSV over `tools/trailheads.csv`.
2. Run `python tools/build_trailheads.py` (writes `../trailheads.json`; rows without coordinates are skipped and listed).
3. Commit both files.

The map draws these with the same symbology as the Studio layer `sht-trailheads-1`, which it hides.
SHTA trailhead names are also used to match trail-condition sections to the trail.
