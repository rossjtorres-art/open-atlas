#!/usr/bin/env python3
"""Publish today's (or the next) post to Instagram via the Meta Graph API.

Needs env vars: IG_USER_ID, IG_ACCESS_TOKEN (long-lived token for an IG Business
account linked to a Facebook Page). The card must be reachable at a public URL,
i.e. SITE_URL/posts/<date>.jpg (GitHub Pages). State of posted dates lives in
state/posted.json. Run with --dry-run to just print what would be posted.
"""
import argparse, csv, json, os, pathlib, sys, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
CAL = ROOT / 'calendar.csv'
STATE = ROOT / 'state' / 'posted.json'
STATE.parent.mkdir(exist_ok=True)
cfg = json.load(open(ROOT / 'config.json'))

def api(url, data=None):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data else None)
    return json.load(urllib.request.urlopen(req, timeout=60))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--date', default='')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    rows = list(csv.DictReader(open(CAL, encoding='utf-8')))
    posted = set(json.loads(STATE.read_text())) if STATE.exists() else set()
    row = None
    for r in rows:
        if args.date and r['date'] == args.date:
            row = r; break
        if not args.date and r['date'] not in posted:
            row = r; break
    if not row:
        print('nothing to post'); return

    img_path = ROOT / 'site' / 'posts' / f"{row['date']}.jpg"
    txt_path = img_path.with_suffix('.txt')
    if not img_path.exists():
        print('card missing:', img_path); return
    caption = txt_path.read_text(encoding='utf-8') if txt_path.exists() else row['caption']
    image_url = cfg['site_url'].rstrip('/') + f"/posts/{row['date']}.jpg"

    if args.dry_run:
        print('WOULD POST', row['date'], row['artist_short'], '—', row['title'])
        print('image:', image_url)
        print(caption[:400], '…')
        return

    token = os.environ.get('IG_ACCESS_TOKEN')
    user = os.environ.get('IG_USER_ID')
    if not token or not user:
        print('IG_ACCESS_TOKEN / IG_USER_ID not set — skipping Instagram publish')
        return

    base = 'https://graph.facebook.com/v26.0'
    creation = api(f'{base}/{user}/media', {'image_url': image_url, 'caption': caption, 'access_token': token})
    res = api(f'{base}/{user}/media_publish', {'creation_id': creation['id'], 'access_token': token})
    print('published:', res)
    posted.add(row['date'])
    STATE.write_text(json.dumps(sorted(posted), indent=1))

if __name__ == '__main__':
    main()
