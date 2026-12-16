# Open Atlas

Daily international-surrealism account (Instagram + weekly newsletter). 156 works, 7 weekday themes, 156-day calendar.

## Layout

- `calendar.csv` — the whole calendar: date, weekday, theme, work, caption, image, credit, status
- `themes.json` / `config.json` — theme names, colours, handle, Substack URL, site URL
- `images/<n>.jpg` — artwork images (optional: without an image the card renders as a typographic plate)
- `site/` — static landing page + archive (GitHub Pages serves this folder)
- `site/posts/<date>.jpg` + `.txt` — ready-to-post card and caption per day
- `scripts/01_fetch_images.py` — tries Openverse for an image for each scheduled work
- `scripts/02_make_posts.py` — renders 1080×1350 cards from `calendar.csv`
- `scripts/03_build_site.py` — rebuilds `site/index.html` from the calendar
- `scripts/04_post_instagram.py` — posts via Meta Graph API (needs `IG_USER_ID` + `IG_ACCESS_TOKEN`)
- `.github/workflows/daily.yml` — daily 08:00 UTC: render today's card, rebuild site, commit, post to IG
- `.github/workflows/pages.yml` — deploys `site/` to GitHub Pages

## Run manually

```bash
python3 scripts/02_make_posts.py --until 2026-12-22   # render a range
python3 scripts/03_build_site.py                      # rebuild landing page
python3 scripts/04_post_instagram.py --dry-run        # show next post
python3 scripts/04_post_instagram.py                  # publish next post
```

## Going live checklist

1. Create the Instagram account (Business) and a Facebook Page; get a long-lived token with `instagram_content_publish`.
2. Put `IG_USER_ID` and `IG_ACCESS_TOKEN` in the repo's GitHub Secrets.
3. Update `config.json` once the Substack exists (`substack`, `handle`, `site_url`).
4. Add real artwork images to `images/<n>.jpg` where you have them (n = work number in `calendar.csv`).
