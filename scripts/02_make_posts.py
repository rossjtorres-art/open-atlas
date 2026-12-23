#!/usr/bin/env python3
"""Render Instagram cards (1080x1350) from calendar.csv."""
import argparse, csv, json, pathlib, re, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[1]
CAL = ROOT / 'calendar.csv'
OUT = ROOT / 'site' / 'posts'; OUT.mkdir(parents=True, exist_ok=True)
IMG = ROOT / 'images'
cfg = json.load(open(ROOT / 'config.json'))
themes = json.load(open(ROOT / 'themes.json'))

F_DISPLAY = '/System/Library/Fonts/Supplemental/Didot.ttc'
F_SANS = '/System/Library/Fonts/Avenir Next Condensed.ttc'
F_SANS_REG = '/System/Library/Fonts/Avenir Next.ttc'
F_MONO = '/System/Library/Fonts/Menlo.ttc'
PAPER = (242, 238, 228)

def font(path, size, index=0):
    # No fallback: a default font makes an unreadable card, which must never be posted.
    return ImageFont.truetype(path, size, index=index)

def hexrgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def fit_font(draw, text, path, start, min_size, max_w):
    size = start
    while size > min_size:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 4
    return font(path, min_size)

def wrap(draw, text, f, max_w):
    words, lines, cur = text.split(), [], ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if draw.textlength(test, font=f) <= max_w:
            cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def spaced(s):
    return ' '.join(list(s))

def draw_header(d, w, th, row, accent, paper):
    d.text((64, 56), spaced(th['label'].upper()), font=font(F_SANS, 30), fill=accent)
    d.text((1016, 58), row['date'], font=font(F_MONO, 22), fill=paper, anchor='ra')

def draw_footer(d, row, th, accent, paper):
    y = 1076
    d.text((64, y), row['artist_short'].upper(), font=font(F_SANS, 40), fill=paper)
    title = row['title']
    f = font(F_DISPLAY, 34, index=1)  # italic
    lines = wrap(d, title, f, 950)[:2]
    y += 48
    for ln in lines:
        d.text((64, y), ln, font=f, fill=paper)
        y += 42
    meta = row['work_date'] + ((' · ' + row['medium']) if row['medium'] else '')
    if d.textlength(meta, font=font(F_SANS_REG, 22)) > 950:
        meta = row['work_date']
    d.text((64, y + 6), meta[:100], font=font(F_SANS_REG, 22), fill=accent)
    d.line([(64, 1286), (1016, 1286)], fill=accent, width=2)
    d.text((64, 1296), spaced('OPEN ATLAS'), font=font(F_SANS, 24), fill=paper)
    d.text((1016, 1298), cfg['handle'], font=font(F_SANS_REG, 20), fill=paper, anchor='ra')

def make_image_card(row, th, img_path):
    bg, accent = hexrgb(th['color']), hexrgb(th['accent'])
    im = Image.new('RGB', (1080, 1350), bg)
    d = ImageDraw.Draw(im)
    draw_header(d, im.width, th, row, accent, PAPER)
    art = Image.open(img_path).convert('RGB')
    box_w, box_h = 940, 880
    art.thumbnail((box_w, box_h), Image.LANCZOS)
    x = (1080 - art.width) // 2
    y = 132 + (box_h - art.height) // 2
    # soft shadow
    shadow = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle([x + 14, y + 16, x + art.width + 14, y + art.height + 16], fill=(0, 0, 0, 120))
    im.paste(Image.alpha_composite(im.convert('RGBA'), shadow.filter(ImageFilter.GaussianBlur(18))).convert('RGB'))
    im.paste(art, (x, y))
    d = ImageDraw.Draw(im)
    d.rectangle([x - 1, y - 1, x + art.width, y + art.height], outline=accent, width=2)
    draw_footer(d, row, th, accent, PAPER)
    return im

def make_text_card(row, th):
    bg, accent = hexrgb(th['color']), hexrgb(th['accent'])
    im = Image.new('RGB', (1080, 1350), bg)
    d = ImageDraw.Draw(im)
    draw_header(d, im.width, th, row, accent, PAPER)
    # huge year in background
    yr = re.search(r'\d{4}', row['work_date'])
    if yr:
        big = font(F_DISPLAY, 540)
        d.text((540, 560), yr.group(0), font=big, fill=tuple(min(255, c + 26) for c in bg), anchor='mm')
    # title
    f = fit_font(d, ' '.join(row['title'].split()[:4]), F_DISPLAY, 88, 54, 940)
    lines = wrap(d, row['title'], f, 940)
    if len(lines) > 5:
        size = 54
        f = font(F_DISPLAY, size); lines = wrap(d, row['title'], f, 940)
        while len(lines) > 5 and size > 30:  # shrink rather than cut the title off
            size -= 4
            f = font(F_DISPLAY, size); lines = wrap(d, row['title'], f, 940)
    line_h = int(f.size * 1.18)
    total = line_h * len(lines)
    y = 300 + (520 - total) // 2
    for ln in lines:
        d.text((64, y), ln, font=f, fill=PAPER)
        y += line_h
    # rule + artist
    y = max(y + 24, 860)
    d.line([(64, y), (1016, y)], fill=accent, width=3)
    d.text((64, y + 28), row['artist_short'].upper(), font=font(F_SANS, 44), fill=accent)
    meta = row['work_date'] + ((' · ' + row['medium']) if row['medium'] else '')
    my = y + 84
    for ln in wrap(d, meta, font(F_SANS_REG, 24), 950)[:3]:
        d.text((64, my), ln, font=font(F_SANS_REG, 24), fill=PAPER)
        my += 32
    blurb = wrap(d, th['blurb'], font(F_SANS_REG, 26), 900)[:2]
    by = 1130
    for ln in blurb:
        d.text((64, by), ln, font=font(F_SANS_REG, 26), fill=PAPER)
        by += 34
    d.line([(64, 1286), (1016, 1286)], fill=accent, width=2)
    d.text((64, 1296), spaced('OPEN ATLAS'), font=font(F_SANS, 24), fill=PAPER)
    d.text((1016, 1298), cfg['handle'], font=font(F_SANS_REG, 20), fill=PAPER, anchor='ra')
    return im

def caption_for(row, th):
    lines = row['caption'].split('\n')
    for i, l in enumerate(lines):
        if l.startswith('#'):
            tags = []
            for t in l.split():
                if t not in tags:
                    tags.append(t)
            lines[i] = ' '.join(tags)
    cap = '\n'.join(lines)
    if row.get('credit'):
        cap += f"\n\nImage: {row['credit']}"
    return cap

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--until', default='')
    ap.add_argument('--date', default='')
    ap.add_argument('--force', action='store_true')
    args = ap.parse_args()
    rows = list(csv.DictReader(open(CAL, encoding='utf-8')))
    n_made = 0
    for r in rows:
        if args.date and r['date'] != args.date: continue
        if args.until and r['date'] > args.until: continue
        out = OUT / f"{r['date']}.jpg"
        if out.exists() and not args.force:
            continue
        th = themes[r['theme']]
        img = IMG / f"{r['n']}.jpg"
        if img.exists():
            im = make_image_card(r, th, img)
        else:
            im = make_text_card(r, th)
        im.save(out, quality=90, optimize=True)
        (OUT / f"{r['date']}.txt").write_text(caption_for(r, th), encoding='utf-8')
        n_made += 1
        print('made', r['date'], r['artist_short'], '|', 'image' if img.exists() else 'text')
    print('total made:', n_made)

if __name__ == '__main__':
    main()
