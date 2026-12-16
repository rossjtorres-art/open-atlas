#!/usr/bin/env python3
"""Find and download a usable image for each scheduled work (Openverse API).

Writes atlas/images/<n>.jpg, records credit/license/source in calendar.csv.
Idempotent: skips works that already have an image unless --force.
"""
import argparse, csv, json, pathlib, re, time, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
IMG = ROOT / 'images'; IMG.mkdir(exist_ok=True)
CAL = ROOT / 'calendar.csv'
UA = {'User-Agent': 'OpenAtlasBot/1.0 (art history newsletter)'}
STOP = {'the', 'a', 'an', 'of', 'and', 'in', 'on', 'at', 'to', 'from', 'for', 'de', 'la', 'le', 'les', 'un', 'une', 'el', 'il', 'der', 'die', 'das', 'sur', 'avec', 'from', 'into', 'that', 'this'}
LIC_BONUS = {'cc0': 3, 'pdm': 3, 'by': 2, 'by-sa': 2, 'by-nc': 1, 'by-nc-sa': 1, 'by-nd': 0, 'by-nc-nd': 0}

def get_json(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            return json.load(urllib.request.urlopen(req, timeout=25))
        except Exception:
            if i == tries - 1:
                return None
            time.sleep(1.2)

def download(url, dest):
    try:
        req = urllib.request.Request(url, headers=UA)
        data = urllib.request.urlopen(req, timeout=40).read()
        if len(data) < 20000:
            return False
        dest.write_bytes(data)
        return True
    except Exception:
        return False

def tokens(s):
    return {w for w in re.findall(r"[a-zà-ž]+", s.lower()) if len(w) > 2 and w not in STOP}

def queries_for(row):
    artist = row['artist_short'].split(' ; ')[0]
    surname = artist.split()[-1] if artist else ''
    if surname.lower() in ('editors', 'director', 'catalogue', 'anonymous'):
        surname = ''
    title = re.sub(r'\(.*?\)|\[.*?\]', ' ', row['title'])
    title = title.split(' / ')[0]
    words = [w.strip("’'-,;:.") for w in title.split()]
    words = [w for w in words if w and w.lower() not in STOP]
    qs = []
    for i in range(len(words)):
        for k in (3, 2):
            chunk = words[i:i+k]
            if len(chunk) == k:
                qs.append((surname + ' ' + ' '.join(chunk)).strip())
    if surname:
        qs.append(surname + ' surrealism')
        qs.append(surname + ' painting')
        qs.append(surname)
    out, seen = [], set()
    for q in qs:
        ql = q.lower()
        if q not in seen and len(q) > 2:
            seen.add(q); out.append(q)
    return out

def find_image(row):
    artist = row['artist_short'].split(' ; ')[0]
    surname = artist.split()[-1] if artist else ''
    if surname.lower() in ('editors', 'director', 'catalogue', 'anonymous'):
        surname = ''
    ttoks = tokens(row['title'])
    best = None
    for q in queries_for(row)[:10]:
        url = 'https://api.openverse.org/v1/images/?' + urllib.parse.urlencode(
            {'q': q, 'page_size': 20, 'license_type': 'all'})
        data = get_json(url) or {}
        for r in data.get('results', []):
            if not r.get('url') or not r.get('title'):
                continue
            w = r.get('width') or 0
            if w and w < 700:
                continue
            rt = tokens(r['title'])
            overlap = len(rt & ttoks)
            s = overlap * 3
            name_hit = bool(surname) and surname.lower() in (r['title'] + ' ' + (r.get('creator') or '')).lower()
            if name_hit:
                s += 2
            s += LIC_BONUS.get((r.get('license') or '').lower(), 0)
            if w >= 1000:
                s += 1
            if s >= 5 and (best is None or (s, w) > (best[0], best[1])):
                best = (s, w, r)
        if best and best[0] >= 6:
            break
    return best[2] if best else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--until', type=str, default='')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--force', action='store_true')
    args = ap.parse_args()

    rows = list(csv.DictReader(open(CAL, encoding='utf-8')))
    todo = [r for r in rows if not args.until or r['date'] <= args.until]
    if args.limit:
        todo = todo[:args.limit]
    ok = miss = 0
    for r in todo:
        dest = IMG / f"{r['n']}.jpg"
        if dest.exists() and not args.force and r.get('image'):
            ok += 1
            continue
        if dest.exists() and not args.force:
            # image fetched previously but calendar was rebuilt: keep it, no credit yet
            pass
        res = find_image(r)
        if res and download(res['url'], dest):
            r['image'] = f"images/{r['n']}.jpg"
            r['credit'] = (res.get('attribution') or '').strip()[:250]
            r['license'] = res.get('license') or ''
            r['source_url'] = res.get('foreign_landing_url') or res.get('url') or ''
            ok += 1
            print(f"OK   {r['date']} {r['artist_short']} — {r['title'][:38]}  [{res.get('license')}] {res.get('title','')[:30]}")
        else:
            miss += 1
            print(f"MISS {r['date']} {r['artist_short']} — {r['title'][:38]}")
    with open(CAL, 'w', newline='', encoding='utf-8') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wr.writeheader(); wr.writerows(rows)
    print(f'done: {ok} ok, {miss} missing')

if __name__ == '__main__':
    main()
