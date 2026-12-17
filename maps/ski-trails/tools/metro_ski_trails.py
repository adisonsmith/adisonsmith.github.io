#!/usr/bin/env python3
"""
Pull cross-country ski trail geometry for the Twin Cities 7-county metro
into one harmonized layer.

Sources (all verified live 2026-12-17):
  1. Three Rivers Park District  - Trail Centerlines (Winter_Type field)
     ~570 segments / ~143 km across 13 parks (Hennepin, Scott, Carver)
  2. Dakota County Parks         - County Parks Trails (Winter) (WINTER_USE field)
     ~117 segments: Lebanon Hills, Whitetail Woods, Spring Lake Park Reserve
  3. OpenStreetMap (Overpass)    - way["piste:type"="nordic"]
     ~960 ways / ~380 km in the 7 counties; the only source that covers
     MPRB/Loppet (Wirth), Ramsey County + Saint Paul, Anoka, Washington,
     Carver County parks, state parks, and city/golf-course trails.

Not available as public GIS (checked): Anoka County (no ski attribute in
OpenData_Parks_Trails), Ramsey County (ASSET_Trail has an XCntrySki field
but the public layer returns 0 features), MN DNR state park trails (no
ski-use field), MPRB/Loppet (PDF maps only).

Every segment is also tagged with the park it falls in (park_name,
park_agency, park_county) from the Met Council's Metro Collaborative
Parks polygons (city, county, regional, state and federal parks).

Usage:
    python metro_ski_trails.py                 # writes ./metro_ski_trails.geojson
    python metro_ski_trails.py --map --mapbox-token pk.XXXX
                                               # + self-contained Mapbox web map
    python metro_ski_trails.py --gpkg          # also writes a GeoPackage (needs geopandas)
    python metro_ski_trails.py --skip-osm      # agency data only
    python metro_ski_trails.py --skip-parks    # no park join

The token can also come from the MAPBOX_TOKEN environment variable.

Only the standard library is required. Output is EPSG:4326.
"""
import argparse
import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "metro-ski-trails/1.0 (personal GIS project)"}

OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]

# 7-county metro bounding box (S, W, N, E), Overpass order
BBOX = (44.47, -94.02, 45.42, -92.73)

COUNTIES_URL = ("https://tigerweb.geo.census.gov/arcgis/rest/services/"
                "TIGERweb/State_County/MapServer/1/query")

ARCGIS_SOURCES = [
    {
        "source": "TRPD",
        "agency": "Three Rivers Park District",
        "url": "https://gis.trpdmn.org/traditional/rest/services/"
               "TrailCenterlines_Public_Viewing/FeatureServer/0/query",
        "where": "Winter_Type LIKE '%Cross-country%'",
        "page": 1000,
    },
    {
        "source": "DAKOTA",
        "agency": "Dakota County Parks",
        "url": "https://gis2.co.dakota.mn.us/arcgis/rest/services/"
               "DCGIS_OL_ParksRecreation/MapServer/7/query",
        "where": "WINTER_USE IN ('Cross-Country Ski','Skate Skiing')",
        "page": 2000,
    },
]

PARKS_URL = ("https://arcgis.metc.state.mn.us/server/rest/services/GISLibrary/"
             "MetroCollaborativeParks/FeatureServer/0/query")
METRO_COUNTY_CODES = {"003": "Anoka", "019": "Carver", "037": "Dakota",
                      "053": "Hennepin", "123": "Ramsey", "139": "Scott",
                      "163": "Washington"}

SHARED_WORDS = ("Hike", "Snowshoe", "Dog", "Horse", "Bike", "Skijor")


# ----------------------------------------------------------------- helpers
def http_get(url, params=None, data=None, timeout=180, tries=3):
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    body = urllib.parse.urlencode(data).encode() if data else None
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=body, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # network hiccup, 429, 504 ...
            last = e
            time.sleep(3 * (i + 1))
    raise RuntimeError(f"GET failed after {tries} tries: {url[:120]}... ({last})")


def haversine_m(a, b):
    lon1, lat1, lon2, lat2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371008.8 * math.asin(math.sqrt(h))


def line_length_m(geom):
    if not geom:
        return 0.0
    parts = ([geom["coordinates"]] if geom["type"] == "LineString"
             else geom["coordinates"] if geom["type"] == "MultiLineString" else [])
    return sum(haversine_m(p[i], p[i + 1]) for p in parts for i in range(len(p) - 1))


def feature(geom, **props):
    props["length_m"] = round(line_length_m(geom), 1)
    return {"type": "Feature", "geometry": geom, "properties": props}


# ------------------------------------------------------- attribute mapping
def trpd_props(p):
    wt = p.get("Winter_Type") or ""
    if "Skate/Classic" in wt:
        tech = "classic+skate"
    elif "Classic" in wt:
        tech = "classic"
    elif "Skate" in wt:
        tech = "skate"
    else:
        tech = None
    return dict(
        park=p.get("Park"),
        trail_name=p.get("Name_OfficialWinter_Primary"),
        technique=tech,
        lit="Lit" in wt,
        snowmaking="Snowmaking" in wt,
        shared_use=any(w in wt for w in SHARED_WORDS),
        raw_use=wt,
    )


def dakota_props(p):
    wu = p.get("WINTER_USE") or ""
    return dict(
        park=p.get("TRLSYSNAME"),
        trail_name=p.get("TRAILNAME"),
        # Dakota's own legend labels 'Cross-Country Ski' as "Classic Ski"
        technique="skate" if wu == "Skate Skiing" else "classic",
        lit=None,
        snowmaking=None,
        shared_use=None,
        raw_use=wu,
    )


def osm_technique(g):
    if not g:
        return None
    g = g.lower().replace(";", "+")
    c, s = "classic" in g, ("skat" in g)
    return "classic+skate" if c and s else "classic" if c else "skate" if s else g


def osm_props(t):
    return dict(
        park=None,  # spatial-join to park polygons afterwards if needed
        trail_name=t.get("piste:name") or t.get("name"),
        technique=osm_technique(t.get("piste:grooming")),
        lit={"yes": True, "no": False}.get(t.get("lit")),
        snowmaking=None,
        shared_use=t.get("highway") not in (None, "") and t.get("highway") != "piste",
        raw_use=" | ".join(f"{k}={v}" for k, v in sorted(t.items()) if k.startswith("piste")),
        operator=t.get("operator"),
        difficulty=t.get("piste:difficulty"),
    )


PROP_MAP = {"TRPD": trpd_props, "DAKOTA": dakota_props}


# --------------------------------------------------------------- fetchers
def fetch_arcgis(src):
    feats, offset = [], 0
    while True:
        params = {
            "where": src["where"], "outFields": "*", "outSR": 4326,
            "returnGeometry": "true", "f": "geojson",
            "resultOffset": offset, "resultRecordCount": src["page"],
            "orderByFields": "OBJECTID" if src["source"] == "DAKOTA" else "ObjectID",
        }
        js = http_get(src["url"], params)
        if "error" in js:
            raise RuntimeError(f"{src['source']}: {js['error']}")
        batch = js.get("features", [])
        for f in batch:
            props = PROP_MAP[src["source"]](f.get("properties") or {})
            feats.append(feature(f.get("geometry"), source=src["source"],
                                 agency=src["agency"], **props))
        if len(batch) < src["page"] and not js.get("exceededTransferLimit"):
            break
        offset += len(batch)
    return feats


def fetch_counties():
    """7-county outlines from Census TIGERweb (simplified to ~50 m)."""
    codes = ",".join(f"'{c}'" for c in METRO_COUNTY_CODES)
    js = http_get(COUNTIES_URL, {
        "where": f"STATE='27' AND COUNTY IN ({codes})", "outFields": "COUNTY",
        "outSR": 4326, "maxAllowableOffset": 0.0005, "geometryPrecision": 5,
        "f": "geojson"})
    out = []
    for f in js.get("features", []):
        g = f["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        out.append((METRO_COUNTY_CODES[f["properties"]["COUNTY"]], polys))
    if len(out) != 7:
        raise RuntimeError(f"expected 7 counties, got {len(out)}")
    return out


def fetch_osm():
    # A plain bbox query is cheap enough for busy Overpass servers; the result
    # is clipped to the 7 county outlines below (the box also covers parts of
    # Wright, Sherburne, Isanti, Chisago, Rice, Le Sueur and Wisconsin).
    s, w, n, e = BBOX
    q = (f'[out:json][timeout:120];'
         f'way["piste:type"="nordic"]({s},{w},{n},{e});out tags geom;')
    last, js = None, None
    for rnd in range(2):  # two passes over the mirrors, with a pause between
        for ep in OVERPASS_ENDPOINTS:
            try:
                js = http_get(ep, data={"data": q}, timeout=150, tries=2)
                if "elements" not in js:
                    raise RuntimeError(js.get("remark", "no elements in response"))
                break
            except Exception as ex:
                last, js = ex, None
                print(f"  Overpass {ep} failed ({str(ex)[:80]}), trying next...",
                      file=sys.stderr)
        if js:
            break
        time.sleep(60)
    if not js:
        raise RuntimeError(f"All Overpass endpoints failed ({last})")
    counties = fetch_counties()
    feats, outside = [], 0
    for el in js.get("elements", []):
        if el.get("type") != "way" or "geometry" not in el:
            continue
        coords = [[pt["lon"], pt["lat"]] for pt in el["geometry"]]
        if len(coords) < 2:
            continue
        geom = {"type": "LineString", "coordinates": coords}
        x, y = _midpoint(geom)
        county = next((name for name, polys in counties if _in_polys(x, y, polys)), None)
        if not county:
            outside += 1
            continue
        feats.append(feature(geom, source="OSM", agency=el["tags"].get("operator"),
                             osm_id=f"way/{el['id']}", county=county,
                             **{k: v for k, v in osm_props(el["tags"]).items()
                                if k != "operator"}))
    print(f"  dropped {outside} ways outside the 7 counties")
    return feats


# -------------------------------------------------------------- park join
def fetch_parks():
    codes = ",".join(f"'{c}'" for c in METRO_COUNTY_CODES)
    parks, offset, page = [], 0, 2000
    while True:
        js = http_get(PARKS_URL, {
            "where": f"COUNTY IN ({codes})",
            "outFields": "PARKNAME,AGENCYNAME,COUNTY,PARK_ACRES",
            "outSR": 4326, "geometryPrecision": 6, "f": "geojson",
            "orderByFields": "OBJECTID", "resultOffset": offset,
            "resultRecordCount": page,
        })
        if "error" in js:
            raise RuntimeError(f"Parks: {js['error']}")
        batch = js.get("features", [])
        for f in batch:
            g = f.get("geometry")
            if not g or g["type"] not in ("Polygon", "MultiPolygon"):
                continue
            polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
            # a few Met Council records have empty or degenerate rings
            polys = [poly for poly in polys if poly and len(poly[0]) >= 4]
            if not polys:
                continue
            xs = [p[0] for poly in polys for p in poly[0]]
            ys = [p[1] for poly in polys for p in poly[0]]
            p = f["properties"]
            parks.append({
                "polys": polys, "bbox": (min(xs), min(ys), max(xs), max(ys)),
                "name": (p.get("PARKNAME") or "").strip() or None,
                "agency": (p.get("AGENCYNAME") or "").strip() or None,
                "county": METRO_COUNTY_CODES.get(p.get("COUNTY")),
                "acres": p.get("PARK_ACRES") or 0,
            })
        if len(batch) < page and not js.get("exceededTransferLimit"):
            break
        offset += len(batch)
    return parks


def _in_ring(x, y, ring):
    inside, j = False, len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def _in_polys(x, y, polys):
    return any(_in_ring(x, y, poly[0]) and not any(_in_ring(x, y, h) for h in poly[1:])
               for poly in polys)


def _midpoint(geom):
    """Point halfway along the line (by length), so loops don't land off-trail."""
    parts = ([geom["coordinates"]] if geom["type"] == "LineString"
             else geom["coordinates"])
    segs = [(p[i], p[i + 1]) for p in parts for i in range(len(p) - 1)]
    total = sum(haversine_m(a, b) for a, b in segs)
    run = 0.0
    for a, b in segs:
        d = haversine_m(a, b)
        if run + d >= total / 2 and d > 0:
            t = (total / 2 - run) / d
            return a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
        run += d
    return parts[0][0][0], parts[0][0][1]


def join_parks(feats, parks):
    hit = 0
    for f in feats:
        p = f["properties"]
        p.update(park_name=None, park_agency=None, park_county=None)
        if not f["geometry"]:
            continue
        x, y = _midpoint(f["geometry"])
        best = None
        for pk in parks:
            b = pk["bbox"]
            if b[0] <= x <= b[2] and b[1] <= y <= b[3] and _in_polys(x, y, pk["polys"]):
                # overlapping polygons (parkways, inholdings): keep the biggest park
                if best is None or pk["acres"] > best["acres"]:
                    best = pk
        if best:
            hit += 1
            p.update(park_name=best["name"], park_agency=best["agency"],
                     park_county=best["county"])
        # OSM lines inside parks whose agency data is already in this file
        # duplicate those lines; flag them so maps/totals can drop them.
        ag = (p["park_agency"] or "").lower()
        p["overlaps_agency_data"] = (p["source"] == "OSM" and
                                     ("three rivers" in ag or "dakota county" in ag))
    return hit


# -------------------------------------------------------------------- map
MAP_HTML = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Twin Cities cross-country ski trails</title>
<link href="https://api.mapbox.com/mapbox-gl-js/v3.9.4/mapbox-gl.css" rel="stylesheet">
<script src="https://api.mapbox.com/mapbox-gl-js/v3.9.4/mapbox-gl.js"></script>
<style>
body{margin:0;font:14px/1.4 system-ui,sans-serif}#map{position:absolute;inset:0}
.panel{position:absolute;top:10px;left:10px;background:#fff;padding:10px 12px;border-radius:6px;
box-shadow:0 1px 4px rgba(0,0,0,.3);max-width:230px}
.panel h1{font-size:15px;margin:0 0 6px}.sw{display:inline-block;width:18px;height:4px;
margin-right:6px;vertical-align:middle;border-radius:2px}
.panel label{display:block;margin:2px 0}.panel small{color:#555}
.mapboxgl-popup-content{font-size:13px}
</style></head><body>
<div id="map"></div>
<div class="panel"><h1>Cross-country ski trails</h1>
<div id="legend"></div><hr><b>Sources</b><div id="filters"></div>
<small>__STATS__</small></div>
<script>
mapboxgl.accessToken = "__TOKEN__";
const data = __DATA__;
const colors = {"classic":"#1f6fd1","skate":"#d1342f","classic+skate":"#7b3fbf","other":"#6b7280"};
const map = new mapboxgl.Map({container:"map", style:"mapbox://styles/mapbox/outdoors-v12",
  center:[-93.27,44.97], zoom:9});
map.addControl(new mapboxgl.NavigationControl());
document.getElementById("legend").innerHTML = Object.entries(colors).map(([k,c]) =>
  `<div><span class="sw" style="background:${c}"></span>${k === "other" ? "not specified" : k}</div>`).join("");
const sources = [...new Set(data.features.map(f => f.properties.source))];
const on = new Set(sources);
document.getElementById("filters").innerHTML = sources.map(s =>
  `<label><input type="checkbox" checked data-s="${s}"> ${s}</label>`).join("");
const esc = v => String(v ?? "").replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
map.on("load", () => {
  map.addSource("ski", {type:"geojson", data});
  map.addLayer({id:"ski", type:"line", source:"ski",
    layout:{"line-cap":"round","line-join":"round"},
    paint:{"line-width":["interpolate",["linear"],["zoom"],9,1.5,15,4],
      "line-color":["match",["coalesce",["get","technique"],"other"],
        "classic",colors.classic,"skate",colors.skate,"classic+skate",colors["classic+skate"],colors.other]}});
  const bounds = new mapboxgl.LngLatBounds();
  data.features.forEach(f => (f.geometry.type === "LineString" ? [f.geometry.coordinates]
    : f.geometry.coordinates).flat().forEach(c => bounds.extend(c)));
  if (!bounds.isEmpty()) map.fitBounds(bounds, {padding:40});
  document.querySelectorAll("#filters input").forEach(cb => cb.addEventListener("change", e => {
    e.target.checked ? on.add(e.target.dataset.s) : on.delete(e.target.dataset.s);
    map.setFilter("ski", ["in", ["get","source"], ["literal", [...on]]]);
  }));
  map.on("click", "ski", e => {
    const p = e.features[0].properties;
    const rows = [["Trail",p.trail_name],["Park",p.park_name || p.park],["Managed by",p.park_agency || p.agency],
      ["Technique",p.technique],["Lit",p.lit],["Snowmaking",p.snowmaking],["Shared use",p.shared_use],
      ["Segment",p.length_m ? (p.length_m/1000).toFixed(2)+" km" : ""],["Source",p.source]]
      .filter(r => r[1] !== null && r[1] !== undefined && r[1] !== "" && r[1] !== "null");
    new mapboxgl.Popup().setLngLat(e.lngLat)
      .setHTML(rows.map(r => `<b>${esc(r[0])}:</b> ${esc(r[1])}`).join("<br>")).addTo(map);
  });
  map.on("mouseenter","ski",() => map.getCanvas().style.cursor = "pointer");
  map.on("mouseleave","ski",() => map.getCanvas().style.cursor = "");
});
</script></body></html>"""


def write_map(feats, token, path):
    km = sum(f["properties"]["length_m"] for f in feats) / 1000
    # round coordinates to ~1 m to keep the page small
    slim = []
    for f in feats:
        g = f["geometry"]
        if not g:
            continue
        rnd = lambda line: [[round(c[0], 5), round(c[1], 5)] for c in line]
        coords = (rnd(g["coordinates"]) if g["type"] == "LineString"
                  else [rnd(l) for l in g["coordinates"]])
        slim.append({"type": "Feature", "geometry": {"type": g["type"], "coordinates": coords},
                     "properties": f["properties"]})
    html = (MAP_HTML.replace("__TOKEN__", token)
            .replace("__STATS__", f"{len(slim)} segments, {km:,.0f} km (sources overlap)")
            .replace("__DATA__", json.dumps({"type": "FeatureCollection", "features": slim})
                     .replace("</", "<\\/")))
    with open(path, "w") as fh:
        fh.write(html)


# ------------------------------------------------------------------- main
def summarize(feats):
    from collections import defaultdict
    agg = defaultdict(lambda: [0, 0.0])
    for f in feats:
        p = f["properties"]
        key = (p["source"], p.get("park_name") or p.get("park") or "(outside parks layer)")
        agg[key][0] += 1
        agg[key][1] += p["length_m"]
    print(f"\n{'source':8} {'park':34} {'segs':>5} {'km':>7}")
    for (src, park), (n, m) in sorted(agg.items()):
        print(f"{src:8} {park[:34]:34} {n:5d} {m / 1000:7.1f}")
    tot = sum(f["properties"]["length_m"] for f in feats) / 1000
    print(f"{'TOTAL':43} {len(feats):5d} {tot:7.1f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--out", default="metro_ski_trails.geojson")
    ap.add_argument("--gpkg", action="store_true", help="also write .gpkg (geopandas)")
    ap.add_argument("--skip-osm", action="store_true")
    ap.add_argument("--skip-parks", action="store_true", help="skip the park polygon join")
    ap.add_argument("--map", action="store_true", help="write a Mapbox GL web map")
    ap.add_argument("--mapbox-token", default=os.environ.get("MAPBOX_TOKEN"))
    ap.add_argument("--min-features", type=int, default=0,
                    help="exit with an error (and write nothing) if fewer segments were fetched")
    a = ap.parse_args()
    if a.map and not a.mapbox_token:
        ap.error("--map needs --mapbox-token or the MAPBOX_TOKEN environment variable")

    feats = []
    for src in ARCGIS_SOURCES:
        print(f"Fetching {src['agency']} ...")
        try:
            got = fetch_arcgis(src)
            print(f"  {len(got)} segments")
            feats += got
        except Exception as ex:
            print(f"  FAILED: {ex}", file=sys.stderr)
    if not a.skip_osm:
        print("Fetching OpenStreetMap (Overpass) ...")
        try:
            got = fetch_osm()
            print(f"  {len(got)} ways")
            feats += got
        except Exception as ex:
            print(f"  FAILED: {ex}", file=sys.stderr)

    if len(feats) < a.min_features:
        sys.exit(f"Only {len(feats)} segments fetched (< {a.min_features}); not writing output.")

    if not a.skip_parks and feats:
        print("Fetching Met Council park polygons ...")
        try:
            parks = fetch_parks()
            hit = join_parks(feats, parks)
            print(f"  {len(parks)} park polygons; {hit}/{len(feats)} segments fall inside a park")
        except Exception as ex:
            print(f"  FAILED (park fields left empty): {ex}", file=sys.stderr)

    fc = {"type": "FeatureCollection",
          "updated": time.strftime("%Y-%m-%d"), "features": feats}
    with open(a.out, "w") as fh:
        json.dump(fc, fh)
    print(f"\nWrote {a.out}")
    summarize(feats)

    if a.map:
        mp = a.out.rsplit(".", 1)[0] + "_map.html"
        write_map(feats, a.mapbox_token, mp)
        print(f"\nWrote {mp} (data embedded; open it directly or put it on GitHub Pages)")

    if a.gpkg:
        try:
            import geopandas as gpd
        except ImportError:
            print("geopandas not installed; skipped GeoPackage", file=sys.stderr)
            return
        gdf = gpd.GeoDataFrame.from_features(feats, crs=4326)
        gp = a.out.rsplit(".", 1)[0] + ".gpkg"
        for src, sub in gdf.groupby("source"):
            sub.dropna(axis=1, how="all").to_file(gp, layer=src.lower(), driver="GPKG")
        gdf.to_crs(26915).to_file(gp, layer="all_utm15n", driver="GPKG")
        print(f"Wrote {gp} (layers: trpd, dakota, osm, all_utm15n)")


if __name__ == "__main__":
    main()
