#!/usr/bin/env python3
"""Static site builder for Open Atlas (index.html)."""
import csv, datetime, html, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'
cfg = json.load(open(ROOT / 'config.json'))
themes = json.load(open(ROOT / 'themes.json'))
rows = list(csv.DictReader(open(ROOT / 'calendar.csv', encoding='utf-8')))

start = cfg['start_date']
# Cards are rendered ahead of time, so list only the ones whose date has arrived.
today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
posts = [r for r in rows if r['date'] <= today and (SITE / 'posts' / f"{r['date']}.jpg").exists()][-14:][::-1]

theme_cards = ''.join(f'''
    <article class="theme-card" style="--bg:{t['color']};--ac:{t['accent']}">
      <div class="theme-day">{html.escape(t['day'])}</div>
      <h3>{html.escape(t['label'])}</h3>
      <p>{html.escape(t['blurb'])}</p>
    </article>''' for t in themes.values())

archive = ''.join(f'''
    <figure class="plate">
      <img src="posts/{r['date']}.jpg" alt="{html.escape(r['artist_short'])} — {html.escape(r['title'])}" loading="lazy">
      <figcaption><span>{r['date']}</span>{html.escape(r['artist_short'])} — <em>{html.escape(r['title'])}</em></figcaption>
    </figure>''' for r in posts)

page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Open Atlas — Surrealism without a passport</title>
<meta name="description" content="One work a day from the global surrealist century. A free weekly letter from Open Atlas.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Didot&family=DM+Mono:wght@400;500&family=Inter:wght@400;600;800&display=swap" rel="stylesheet">
<style>
:root {{ --ink:#0e0e12; --paper:#f2eee4; --dim:#9a958a; --rule:#2a2a31; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--ink); color:var(--paper); font-family:Inter,system-ui,sans-serif; line-height:1.5; }}
a {{ color:inherit; }}
.wrap {{ max-width:1120px; margin:0 auto; padding:0 28px; }}
nav {{ display:flex; justify-content:space-between; align-items:center; padding:22px 0; border-bottom:1px solid var(--rule); font-size:13px; letter-spacing:.14em; text-transform:uppercase; font-family:"DM Mono",monospace; }}
nav a {{ text-decoration:none; opacity:.8; margin-left:22px; }}
.brand {{ font-weight:700; letter-spacing:.28em; opacity:1; }}
.hero {{ padding:110px 0 80px; border-bottom:1px solid var(--rule); }}
.hero .kicker {{ font-family:"DM Mono",monospace; font-size:12px; letter-spacing:.22em; text-transform:uppercase; color:#e07a5f; }}
.hero h1 {{ font-family:"Didot",Georgia,serif; font-weight:400; font-size:clamp(52px,9vw,118px); line-height:.95; margin:18px 0 24px; letter-spacing:-.01em; }}
.hero h1 em {{ font-style:italic; }}
.hero p {{ max-width:640px; font-size:18px; color:#c9c4b8; }}
.cta {{ display:inline-flex; align-items:center; gap:12px; margin-top:32px; padding:16px 26px; background:var(--paper); color:var(--ink); text-decoration:none; font-weight:800; letter-spacing:.06em; text-transform:uppercase; font-size:13px; }}
.cta:hover {{ background:#e07a5f; }}
.cta-note {{ display:block; margin-top:12px; font-family:"DM Mono",monospace; font-size:12px; color:var(--dim); }}
section {{ padding:72px 0; border-bottom:1px solid var(--rule); }}
h2 {{ font-family:"DM Mono",monospace; font-size:13px; font-weight:500; letter-spacing:.22em; text-transform:uppercase; color:var(--dim); margin:0 0 30px; }}
.themes {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(230px,1fr)); gap:14px; }}
.theme-card {{ background:var(--bg); border-top:4px solid var(--ac); padding:22px 20px 24px; min-height:190px; display:flex; flex-direction:column; }}
.theme-day {{ font-family:"DM Mono",monospace; font-size:11px; letter-spacing:.18em; text-transform:uppercase; color:var(--ac); }}
.theme-card h3 {{ font-family:"Didot",Georgia,serif; font-weight:400; font-size:27px; line-height:1.05; margin:14px 0 10px; }}
.theme-card p {{ font-size:13.5px; color:#d8d3c7; margin:0; }}
.archive {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(250px,1fr)); gap:22px; }}
.plate {{ margin:0; }}
.plate img {{ width:100%; aspect-ratio:4/5; object-fit:cover; display:block; border:1px solid var(--rule); }}
.plate figcaption {{ font-size:12.5px; color:#b9b4a8; margin-top:9px; }}
.plate figcaption span {{ display:block; font-family:"DM Mono",monospace; font-size:11px; color:var(--dim); margin-bottom:2px; }}
.about {{ display:grid; grid-template-columns:1.2fr 1fr; gap:48px; }}
.about p {{ color:#c9c4b8; font-size:15px; }}
footer {{ padding:34px 0 48px; font-family:"DM Mono",monospace; font-size:11.5px; color:var(--dim); display:flex; justify-content:space-between; gap:20px; flex-wrap:wrap; }}
@media (max-width:760px) {{ .about {{ grid-template-columns:1fr; }} nav .links {{ display:none; }} }}
</style>
</head>
<body>
<div class="wrap">
  <nav>
    <span class="brand">OPEN ATLAS</span>
    <span class="links"><a href="#themes">Themes</a><a href="#archive">Archive</a><a href="#about">About</a><a href="{cfg['substack']}">Subscribe</a></span>
  </nav>

  <header class="hero">
    <div class="kicker">A daily atlas of international surrealism · 1926—1970s</div>
    <h1>Surrealism<br>without a <em>passport.</em></h1>
    <p>One work a day from the global surrealist century — Cairo to Mexico City, Osaka to Port-au-Prince, Prague to Chicago. Seven recurring themes, a new plate every morning, and a free weekly letter with the story behind the work.</p>
    <a class="cta" href="{cfg['substack']}">Get the weekly letter →</a>
    <span class="cta-note">Free · one email a week · unsubscribe anytime</span>
  </header>

  <section id="themes">
    <h2>The week's rhythm</h2>
    <div class="themes">{theme_cards}
    </div>
  </section>

  <section id="archive">
    <h2>Latest plates</h2>
    <div class="archive">{archive}
    </div>
  </section>

  <section id="about">
    <h2>About the atlas</h2>
    <div class="about">
      <div>
        <p>Open Atlas is an ongoing map of Surrealism as it actually travelled: not one Paris, but many — Belgrade and Bucharest, Lima and Lisbon, Seoul and Santiago, Manila and Mexico City.</p>
        <p>The works are drawn from the exhibition <em>Surrealism Beyond Borders</em> (The Metropolitan Museum of Art / Tate Modern, 2021–22) and from the wider surrealist world beyond it.</p>
      </div>
      <div>
        <p>All works are credited to their artists and estates. Images come from open-licence archives wherever possible. If you are a rights holder and would like a credit changed, write to us.</p>
        <p>Follow the daily plates on Instagram <strong>{cfg['handle']}</strong>.</p>
      </div>
    </div>
  </section>
</div>
<footer class="wrap">
  <span>OPEN ATLAS — {html.escape(cfg['tagline'])}</span>
  <span>{cfg['handle']} · no cookies, no tracking</span>
</footer>
</body>
</html>
'''
(SITE / 'index.html').write_text(page, encoding='utf-8')
print('site built:', SITE / 'index.html', len(page), 'bytes')
