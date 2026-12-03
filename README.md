# awami-reporter-media

Public image hosting for Awami Reporter social posts (posted via Buffer).

- `make_card.py` — renders the branded 1080x1350 breaking-news card.
  `python3 make_card.py card.json cards/<YYYY-MM-DD>-<slug>.png`
- `cards/` — auto-generated news cards.
- `photos/` — Bilal's own field photos.

Public image URL pattern:
`https://raw.githubusercontent.com/bilalkashmir07-dot/awami-reporter-media/main/<path>`
