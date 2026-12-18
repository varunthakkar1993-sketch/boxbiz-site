# boxbiz.co

Static site for BoxBiz movie verdicts.

- Reviews live in `data/reviews.json`.
- `python3 build.py` builds the site into `docs/`, which GitHub Pages serves at boxbiz.co.

## Share images

After adding a review, run `python3 tools/images.py` and then `python3 build.py`. This makes the link preview (`static/og/<slug>.png`) and a 1080x1920 Story image (`stories/<slug>.png`, not committed).
