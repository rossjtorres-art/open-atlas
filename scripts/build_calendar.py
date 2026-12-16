import json, re, csv, datetime, collections, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]           # atlas/
SRC  = ROOT.parent / 'artworks.json'                          # extraction output
cfg  = json.load(open(ROOT / 'config.json'))
themes = json.load(open(ROOT / 'themes.json'))
works = json.load(open(SRC))

# Editorial theme overrides (index by work number n) — hand-checked
OVERRIDES = {
 3:'thresholds', 4:'letters', 5:'letters', 6:'letters', 7:'thresholds',
 8:'thresholds', 9:'monsters', 10:'exile', 11:'monsters', 12:'body', 13:'monsters',
 14:'body', 15:'maps', 17:'monsters', 18:'machines', 19:'thresholds', 20:'machines',
 21:'letters', 22:'machines', 25:'letters', 26:'letters', 27:'exile', 28:'letters',
 29:'monsters', 32:'machines', 33:'monsters', 34:'machines', 35:'machines',
 40:'monsters', 42:'maps', 43:'thresholds', 44:'exile', 46:'thresholds', 47:'monsters',
 48:'exile', 49:'exile', 50:'exile', 51:'exile', 52:'letters', 53:'monsters',
 54:'exile', 55:'exile', 56:'thresholds', 57:'body', 59:'letters', 60:'letters',
 61:'letters', 62:'letters', 63:'maps', 64:'machines', 65:'maps', 66:'maps',
 67:'body', 68:'body', 69:'body', 70:'body', 71:'body', 72:'body', 73:'body',
 74:'exile', 75:'letters', 76:'letters', 77:'letters', 78:'letters', 79:'exile',
 80:'exile', 81:'monsters', 82:'monsters', 83:'monsters', 84:'monsters',
 85:'body', 86:'body', 87:'exile', 88:'body', 89:'maps', 90:'letters', 91:'maps',
 92:'exile', 93:'exile', 94:'letters', 95:'letters', 96:'machines', 97:'machines',
 98:'machines', 99:'thresholds', 100:'maps', 101:'machines', 102:'monsters',
 103:'monsters', 104:'body', 105:'thresholds', 106:'thresholds', 107:'body',
 108:'monsters', 109:'machines', 110:'machines', 111:'body', 112:'maps', 113:'thresholds',
 114:'body', 115:'exile', 116:'exile', 117:'exile', 118:'thresholds', 119:'monsters',
 120:'monsters', 121:'exile', 122:'exile', 123:'exile', 124:'exile', 125:'maps',
 126:'thresholds', 127:'maps', 128:'thresholds', 129:'exile', 130:'monsters',
 131:'exile', 132:'maps', 133:'maps', 134:'monsters', 135:'thresholds',
 136:'thresholds', 137:'body', 138:'body', 139:'monsters', 140:'monsters',
 141:'monsters', 142:'maps', 143:'maps', 144:'body', 145:'maps', 146:'maps',
 147:'monsters', 148:'body', 149:'monsters', 150:'maps', 151:'machines',
 152:'thresholds', 153:'body', 154:'maps', 155:'body', 156:'body',
}

def year(w):
    m = re.search(r'(\d{4})', w['date'])
    return int(m.group(1)) if m else 9999

for w in works:
    if w['n'] in OVERRIDES:
        w['theme'] = OVERRIDES[w['n']]

by_theme = collections.defaultdict(list)
for w in works:
    by_theme[w['theme']].append(w)
for t in by_theme:
    by_theme[t].sort(key=year)

def short_name(a):
    return re.split(r' \(', a)[0].strip()

def life(a):
    ys = re.findall(r'(?<!\d)(1[89]\d{2}|20\d{2})(?!\d)', a)
    if '(born' in a and ys:
        return f"b. {ys[0]}"
    if len(ys) >= 2:
        return f"{ys[0]}–{ys[-1]}"
    return ''

def clean_title(t):
    return re.sub(r'\s+', ' ', t).strip(' ,')

start = datetime.date.fromisoformat(cfg['start_date'])
queue = {t: list(v) for t, v in by_theme.items()}
rows = []
d = start
while any(queue.values()):
    wd = d.weekday()
    t = cfg['weekday_themes'][wd]
    if not queue.get(t):
        remaining = {k: len(v) for k, v in queue.items() if v}
        if not remaining:
            break
        t = max(remaining, key=remaining.get)
    w = queue[t].pop(0)
    th = themes[t]
    name = short_name(w['artist'])
    title = clean_title(w['title'])
    life_s = life(w['artist'])
    l = f" ({life_s})" if life_s else ''
    med = f" {w['medium'].rstrip('.')}." if w['medium'] else ''
    caption = (
        f"{name}{l}, {title}, {w['date']}.{med}\n\n"
        f"{th['label']} — {th['blurb']}\n\n"
        f"One work from our open atlas of international surrealism, posted in its own time and on its own terms. "
        f"Full story in this week's letter — link in bio.\n\n"
        f"{th['hashtags']} #arthistory #surrealism"
    )
    rows.append({
        'date': d.isoformat(), 'weekday': th['day'], 'theme': t, 'theme_label': th['label'],
        'n': w['n'], 'artist': w['artist'], 'artist_short': name, 'title': title,
        'work_date': w['date'], 'medium': w['medium'], 'caption': caption,
        'image': '', 'credit': '', 'license': '', 'source_url': '', 'status': 'queued',
    })
    d += datetime.timedelta(days=1)

out = ROOT / 'calendar.csv'
with open(out, 'w', newline='', encoding='utf-8') as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    wr.writeheader(); wr.writerows(rows)
print('calendar rows:', len(rows), '| first day:', rows[0]['date'], rows[0]['weekday'], rows[0]['theme_label'],
      '| last day:', rows[-1]['date'])
print(collections.Counter(r['theme_label'] for r in rows))
for r in rows[:8]:
    print(r['date'], r['weekday'][:3], '|', r['theme_label'], '|', r['artist_short'], '|', r['title'][:50])
