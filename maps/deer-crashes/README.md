# Deer crashes in Minnesota

A scrolling map story about when and where deer crashes are reported in Minnesota, 2016 to 2025.

Live page: https://adisonsmith.github.io/maps/deer-crashes/ (draft, not linked from the projects page yet).

## Files

| File | What to change there |
|---|---|
| `story.js` | **Start here.** All the card text, the order of the cards, and what the map shows for each one. |
| `index.html` | "About the data" and the sources at the bottom. |
| `style.css` | Card, text and page styles. |
| `map.js` | Mapbox token, Studio style, and the color and size of the dots. |
| `charts.js` | The charts and their labels. |
| `scroll.js` | Makes the map and charts follow the cards. Rarely needs editing. |
| `crashes.js` | The 10,567 crashes with a location: month and coordinates, as GeoJSON. |
| `chart-data.js` | Counts behind the charts, from all 10,785 crashes. |
| `county-data.js` | Crashes and population for all 87 counties. To show more rows, change `TOP_COUNTIES` in `charts.js`. |
| `missing.js` | Makes the blue dots that illustrate unreported crashes. They are random, not real locations. |
| `counties.js` | Outlines of the seven counties. |

The basemap is the Mapbox Studio style "Deer at dusk" (`adisonsmith/cic2xecsfkocrte69nkgf24o3`). Publish in Studio to update it.

## Editing `story.js`

- Change only the words between the quote marks, and keep the commas.
- A straight apostrophe ends the text early. Write `don\'t`, or put the text in double quotes: `"don't"`.

## Before linking it from the projects page

- Delete the `noindex` line in `index.html`.
- Restrict the Mapbox token to `adisonsmith.github.io` in your Mapbox account.

## Data

Crashes: MNCrash portal, Minnesota Department of Public Safety, crash type "Deer", 1/1/2016 to 12/31/2025. Preliminary. 218 records have no usable location.
