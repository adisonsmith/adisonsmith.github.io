// ---- Your Mapbox account ----
const TOKEN = 'pk.eyJ1IjoiYWRpc29uc21pdGgiLCJhIjoiY211cHh3Z2h4MDQyYTJ6b2U5YTIzZ3BiaiJ9.nyARyi4dusMyCP1uGqVAtQ'; // public token
const STYLE = 'mapbox://styles/adisonsmith/cic2xecsfkocrte69nkgf24o3'; // Deer at dusk
// --------------------------------

function showMessage(text) {
  const box = document.getElementById('message');
  box.textContent = text;
  box.hidden = false;
}

if (!TOKEN.startsWith('pk.')) {
  showMessage('Add your public Mapbox token (it starts with pk.) at the top of map.js.');
} else if (typeof CRASHES === 'undefined') {
  showMessage('The crash data is missing. Keep crashes.js in the same folder as index.html.');
} else {
  mapboxgl.accessToken = TOKEN;

  // Mapbox draws in a background worker that browsers block on pages opened by
  // double-click. This older worker type works there and on a web server.
  mapboxgl.workerClass = class extends Worker {
    constructor() {
      super(mapboxgl.workerUrl, { type: 'classic' });
    }
  };

  const map = new mapboxgl.Map({
    container: 'map',
    style: STYLE,
    projection: 'mercator',
    bounds: VIEWS.state,
    fitBoundsOptions: { padding: mapPadding() },
    scrollZoom: false, // the wheel scrolls the page, not the map
    cooperativeGestures: true // on phones, one finger scrolls and two move the map
  });

  map.addControl(new mapboxgl.NavigationControl({ showCompass: false }));

  map.on('load', () => {
    map.addSource('crashes', { type: 'geojson', data: CRASHES });

    // The basemap is Mapbox Standard at night, so:
    //   slot 'middle' puts a layer above the roads and below the place names
    //   emissive-strength 1 keeps its color bright instead of dimmed by the night light
    map.addLayer({
      id: 'crash-points',
      type: 'circle',
      slot: 'middle',
      source: 'crashes',
      paint: {
        'circle-color': '#ffd27a',
        'circle-opacity': 0.5,
        'circle-emissive-strength': 1,
        // Dots grow as you zoom in: [zoom, radius, zoom, radius, ...]
        'circle-radius': ['interpolate', ['linear'], ['zoom'], 5, 1.4, 8, 2.8, 12, 6]
      }
    });

    map.addSource('busy-counties', { type: 'geojson', data: BUSY_COUNTIES });
    map.addLayer({
      id: 'busy-counties',
      type: 'line',
      slot: 'middle',
      source: 'busy-counties',
      layout: { visibility: 'none' },
      paint: { 'line-color': '#ffffff', 'line-width': 1.5, 'line-opacity': 0.8, 'line-emissive-strength': 1 }
    });

    startStory(map);

    // Once the map has settled, add the illustrated dots, hidden and under the real ones.
    map.once('idle', () => {
      map.addSource('missing', { type: 'geojson', data: makeMissing() });
      map.addLayer({
        id: 'missing-points',
        type: 'circle',
        slot: 'middle',
        source: 'missing',
        paint: {
          'circle-color': '#86b4e0',
          'circle-opacity': 0,
          'circle-opacity-transition': { duration: 1800 },
          'circle-emissive-strength': 1,
          'circle-radius': ['interpolate', ['linear'], ['zoom'], 5, 0.9, 8, 1.8, 12, 4]
        }
      }, 'crash-points');
      showMissing();
    });
  });

  // A bad token or a bad style URL shows up here.
  map.on('error', (e) => {
    console.error(e.error);
    if (!map.isStyleLoaded()) {
      showMessage('The map did not load. Check the token and style URL in map.js.');
    }
  });
}
