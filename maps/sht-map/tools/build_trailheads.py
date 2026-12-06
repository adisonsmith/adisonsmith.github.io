"""Build ../trailheads.json for the map from trailheads.csv.

trailheads.csv is a CSV download of the "SHT trailheads" Sheet (File > Download > CSV),
which holds the SHTA trailhead info (superiorhiking.org trail-section pages) plus each
point's trail mile and coordinates. Edit the Sheet, download it over trailheads.csv, then run:

    python build_trailheads.py

Rows without coordinates are skipped (and listed), since the map can't place them.
"""
import csv, json, sys, datetime, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'trailheads.csv')
OUT = os.path.join(HERE, '..', 'trailheads.json')

# the Sheet's link cells download as their label only, so map labels back to the SHTA pages
PAGES = {
    'Southern Terminus–Martin Rd': 'https://superiorhiking.org/trail-section/mnwi-border-to-duluth/',
    'Martin Rd–Fors Rd': 'https://superiorhiking.org/?post_type=trail-section&p=211',
    'Fors Rd–Hwy 1': 'https://superiorhiking.org/?post_type=trail-section&p=212',
    'Hwy 1–Temperance River': 'https://superiorhiking.org/?post_type=trail-section&p=213',
    'Temperance River–Pincushion Mtn': 'https://superiorhiking.org/?post_type=trail-section&p=214',
    'Pincushion Mtn–Northern Terminus': 'https://superiorhiking.org/?post_type=trail-section&p=216',
}

def num(v):
    v = (v or '').strip().replace(',', '')
    try: return float(v)
    except ValueError: return None

def text(v):
    v = (v or '').strip()
    return v or None

out, skipped = [], []
with open(SRC, newline='', encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        name = text(r.get('Trailhead'))
        lon, lat = num(r.get('Longitude')), num(r.get('Latitude'))
        if not name: continue
        if lon is None or lat is None:
            skipped.append(name); continue
        page = text(r.get('SHTA source page'))
        url = page if page and page.startswith('http') else PAGES.get(page)
        camps = num(r.get('Campsites in section'))
        out.append({
            'name': name,
            'type': text(r.get('Type')) or 'Trailhead',
            'overnight': text(r.get('Overnight parking')),
            'mp': num(r.get('Hwy 61 milepost')),
            'sticker': (r.get('State park sticker') or '').strip().upper() == 'TRUE',
            'facilities': text(r.get('Facilities')),
            'section': text(r.get('Section north from here')),
            'section_mi': num(r.get('Section mi')),
            'thru_mi': num(r.get('Thru-hiker mi')),
            'camps': int(camps) if camps is not None else None,
            'notes': text(r.get('Notes')),
            'directions': text(r.get('Directions (condensed)')),
            'page': page if page and not page.startswith('http') else None,
            'url': url,
            'mile': num(r.get('Trail mile')),
            'c': [round(lon, 5), round(lat, 5)],
            'check': bool(text(r.get('Location note')) and 'confirm' in r.get('Location note', '')),
        })

data = {'meta': {'source': 'Superior Hiking Trail Association trail-section pages (superiorhiking.org), condensed; '
                           'locations from the map\'s trailhead layer', 'built': datetime.date.today().isoformat(),
                 'count': len(out)},
        'trailheads': out}
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
print(f'wrote {len(out)} trailheads to {os.path.relpath(OUT)}')
if skipped: print('skipped (no coordinates):', ', '.join(skipped))
