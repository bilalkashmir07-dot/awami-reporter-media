# awami-reporter-media

Public image hosting for Awami Reporter social posts (posted via Buffer).

- `make_card.py` — renders the branded 1080x1350 breaking-news card.
  `python3 make_card.py card.json cards/<YYYY-MM-DD>-<slug>.png`
- `cards/` — auto-generated news cards.
- `photos/` — Bilal's own field photos.

Public image URL pattern:
`https://raw.githubusercontent.com/bilalkashmir07-dot/awami-reporter-media/main/<path>`
- `make_reel.py` — renders a free 1080x1920 vertical news Reel (~15 s MP4, original synth audio) from the same card.json, plus optional `hook`, `question` and `photo` keys.
  `python3 make_reel.py card.json reels/<YYYY-MM-DD>-<HHMM>-<slug>.mp4`
- `reels/` — auto-generated Reels (and a `-cover.jpg` preview of each).
