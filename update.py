#!/usr/bin/env python3
"""Merge a fresh Zillow scrape (apartment-hunt-raw.json) into listings.json.

Usage: python3 update.py ~/Downloads/apartment-hunt-raw.json
Keeps firstSeen / price history per listing, drops listings no longer on Zillow,
estimates drive time to East Brunswick and Edison, and scores each listing.
"""
import json, math, sys, os, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, 'listings.json')
ANCHORS = {'East Brunswick': (40.4279, -74.4160), 'Edison': (40.5187, -74.4121)}
MAX_COMMUTE = 35  # minutes, to the farther anchor


def drive_minutes(lat, lng, a):
    # haversine km * 1.35 road factor at ~45 km/h + 4 min to get going
    R = 6371
    p1, p2 = math.radians(lat), math.radians(a[0])
    dp, dl = p2 - p1, math.radians(a[1] - lng)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    km = 2 * R * math.asin(math.sqrt(h))
    return round(4 + km * 1.35 / 45 * 60)


def main(raw_path):
    today = datetime.date.today().isoformat()
    raw = json.load(open(raw_path))
    old = {}
    if os.path.exists(DB):
        old = {l['id']: l for l in json.load(open(DB)).get('listings', [])}
    out = []
    for path, bname, addr, city, zip_, lat, lng, price, baths, sqft, img, isb in raw:
        if not lat:
            continue
        commute = {k: drive_minutes(lat, lng, v) for k, v in ANCHORS.items()}
        cmax = max(commute.values())
        if cmax > MAX_COMMUTE:
            continue
        if not city:  # building listings put city in the address
            parts = [p.strip() for p in addr.split(',')]
            city = parts[-2] if len(parts) >= 2 else ''
        prev = old.get(path, {})
        first = prev.get('firstSeen', today)
        history = prev.get('history', [])
        if not history or history[-1][1] != price:
            history = history + [[today, price]]
        peak = max(p for _, p in history)
        drop = peak - price if peak > price else 0
        is_new = (path not in old and bool(old)) or (prev.get('isNew', False) and first == today)
        # score: cheaper + shorter commute + bigger + fresh price drop
        score = (2300 - price) / 100 + (MAX_COMMUTE - cmax) / 5 + (min(sqft or 700, 1100) - 600) / 200 + (drop / 100) + (1 if is_new else 0)
        out.append({
            'id': path, 'url': 'https://www.zillow.com' + path,
            'name': bname or addr.split(',')[0], 'address': addr, 'city': city, 'zip': zip_,
            'lat': lat, 'lng': lng, 'price': price, 'baths': baths, 'sqft': sqft, 'building': bool(isb),
            'img': ('https://photos.zillowstatic.com/' + img) if img else '',
            'commute': commute, 'commuteMax': cmax, 'firstSeen': first, 'history': history,
            'priceDrop': drop, 'isNew': is_new, 'score': round(score, 1),
        })
    out.sort(key=lambda l: -l['score'])
    gone = len(set(old) - {l['id'] for l in out}) if old else 0
    json.dump({'updated': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'count': len(out),
               'newToday': sum(l['isNew'] for l in out), 'goneToday': gone, 'listings': out},
              open(DB, 'w'), indent=1)
    print(f'{len(out)} listings ({sum(l["isNew"] for l in out)} new, {gone} gone)')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/Downloads/apartment-hunt-raw.json'))
