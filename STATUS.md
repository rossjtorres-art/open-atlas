# Status — 2026-12-16 verification pass

**Pushed 2026-12-16 with owner approval.**

## Changed
- `scripts/build_calendar.py`: 19 theme overrides to even out counts (was 16–34 per theme, now 19–25: monsters 25, body 24, exile 24, machines 22, thresholds 22, maps 20, letters 19). Calendar rebuilt: 156 works, 2026-12-16 → 2027-05-20, weekday→theme mapping verified, no gaps.
- `scripts/02_make_posts.py`: long medium lines now wrap on typographic plates (was cut off/overflowing).
- `calendar.csv`: image/credit fields cleared for works 58, 61, 56, 62 (Openverse matched the wrong subject: a photo of Breton, a castle, a sculpture show, an unrelated "The Betrayal") and 40 (match had object-detection boxes drawn over it).
- `images/40.jpg` moved to `images/_rejected/` (renderer picks up any `images/<n>.jpg`).
- First 7 cards + captions re-rendered; site rebuilt; Instagram dry-run OK.

## Open
- Work 57 (Picasso): image dropped (in copyright, Flickr licence label invalid); now a typographic plate. Moved to images/_rejected/.
- Bilingual titles are run together ("Les Trois Danseuses The Three Dancers"); parser artefact, not fixed for all 156.
- Substack: created 2026-12-16 at openatlassurrealism.substack.com (owned by the Become Fluent Substack account; logo is still the default personal photo, language is Spanish, no posts yet).
- Image fetcher still accepts weak matches; needs a stricter check (subject, not just title overlap) before re-running.
- Nothing pushed; Pages/workflows untouched; IG secrets unset.
